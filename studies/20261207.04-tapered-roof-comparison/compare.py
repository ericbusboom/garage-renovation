"""Compare two primary roof-cap systems and reroute their gravity reactions."""
from concurrent.futures import ProcessPoolExecutor
from contextlib import contextmanager
import json
from pathlib import Path
import sys
from unittest.mock import patch

import numpy as np
from scipy.integrate import simpson

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / '20261207.03-hip-roof-trusses'))

import concept
import analysis
import codecheck
import lean_to_rafters
import loadcases
import loads
import sections
import studies

STEEL_E = 29e6
STEEL_FY = 50  # ksi, screening assumption
STEEL_DENSITY = 490 / 1728  # lb/in³


def tapered_rafter(span, tributary_area, end_depth, peak_depth):
    """Simple span, piecewise linear depth and constant trial plate thicknesses."""
    x = np.linspace(0, span, 1001)
    depth = end_depth + (peak_depth-end_depth) * (1-abs(2*x/span-1))
    flange_width, flange_t, web_t = 2.5, .125, .075
    web = depth - 2*flange_t
    area = 2*flange_width*flange_t + web_t*web
    inertia = (flange_width * (depth**3-web**3) + web_t * web**3) / 12
    load_d = tributary_area * loads.DEAD['upper_roof'] / span
    load_l = tributary_area * loads.ROOF_LIVE / span
    factored = 1.2*load_d + 1.6*load_l
    moment = factored*x*(span-x)/2
    shear = factored*(span/2-x)
    curvature = (load_d+load_l)*x*(span-x)/(2*STEEL_E*inertia)
    midspan_deflection = simpson(curvature*np.minimum(x, span-x)/2, x=x)
    return dict(span_in=span, tributary_area_sf=tributary_area, depth_in=[end_depth, peak_depth],
                weight_lb=float(simpson(area, x=x)*STEEL_DENSITY),
                max_elastic_bending_ksi=float(max(moment * depth / (2*inertia)) / 1000),
                max_average_web_shear_ksi=float(max(abs(shear)/(web*web_t))/1000),
                midspan_service_deflection_in=float(midspan_deflection), l_over=float(span/midspan_deflection),
                reaction_lb=float(factored*span/2), profile=dict(flange_width=flange_width, flange_t=flange_t, web_t=web_t))


def cap_bearing_pairs(frame):
    lines = {name: sorted({n for m, i, j in frame.segments if m == name for n in (i, j)},
                          key=lambda n: frame.xyz(n)[0]) for name in ('CT.top', 'R-W4')}
    north = {round(frame.xyz(n)[0], 4): n for n in lines['R-W4']}
    return [(n, north[round(frame.xyz(n)[0], 4)]) for n in lines['CT.top']]


def rafter_layout(frame, gross_area):
    pairs = cap_bearing_pairs(frame)
    x = [frame.xyz(pair[0])[0] for pair in pairs]
    mids = [(a+b)/2 for a,b in zip(x,x[1:])]
    edges = [x[0], *mids, x[-1]]
    widths = np.diff(edges)
    shares = widths / widths.sum()
    span = frame.xyz(pairs[-1][1])[1] - frame.xyz(pairs[-1][0])[1]
    # Half tributary width at the two end rafters. Outer overhang load is apportioned to the cap bearings.
    sample = tapered_rafter(span, gross_area * max(shares), 4, 10)
    flat = tapered_rafter(span, gross_area * max(shares), 10, 10)
    weights = {node: float(share/2) for pair, share in zip(pairs, shares) for node in pair}
    return dict(typical=sample, equal_depth_reference=flat, beam_count=len(pairs),
                primary_lb=round(sample['weight_lb']*len(pairs), 1),
                flat_reference_primary_lb=round(flat['weight_lb']*len(pairs), 1)), weights


def hip_option(nodes, area, primary_size):
    bars = concept.roof_bars()
    common = sections.square(2, .125)
    primary = sections.square(primary_size, .125)
    # Hold all remaining members at the common trial section. Upgrade the hip chords and webs.
    roles = {frozenset((corner+top, ridge+end)) for corner, ridge in concept.HIP_PAIRS
             for top, end in [('+','+'), ('',''), ('','+')]}
    sizes = [primary if frozenset(bar) in roles else common for bar in bars]
    response = concept.solve(nodes, bars, area, lock_corners=False, member_areas=[s.A for s in sizes])
    checks = []
    for (a,b), section in zip(bars, sizes):
        length = np.linalg.norm(nodes[b]-nodes[a])
        axial = response['bar_axial_lb'][f'{a}–{b}']
        if axial < 0:
            capacity = min(codecheck.compression_capacity(section, STEEL_FY, length, axis)
                           for axis in ('strong','weak')) * 1000
        else:
            capacity = codecheck.PHI_T * STEEL_FY * section.A * 1000
        checks.append(dict(bar=f'{a}–{b}', section=section.name, axial_lb=axial,
                           utilisation=float(abs(axial)/capacity), weight_lb=float(section.weight*length/12)))
    return dict(primary_size=primary.name, primary_lb=round(sum(c['weight_lb'] for c in checks), 1),
                worst=sorted(checks,key=lambda c:-c['utilisation'])[:6],
                corner_reactions_lb=response['corner_reactions_lb'])


def routing_builder(weights):
    class RoutedCap(loadcases.LoadBuilder):
        @contextmanager
        def route_upper(self, case, psf, live=False):
            surface = self.surfaces.pop('upper_roof')
            try:
                yield
            finally:
                self.surfaces['upper_roof'] = surface
            area = sum(self._strip_true_area(strip,surface) for strip in self.trib['upper_roof'].strips)
            if live:
                area *= abs(surface.normal[2])
            for node, share in weights.items():
                self._point(node,'FY',-psf*area/144*share,case)
        def dead(self, case='D'):
            with self.route_upper(case, loads.DEAD['upper_roof']):
                super().dead(case)
        def roof_live(self, case='Lr'):
            with self.route_upper(case, loads.ROOF_LIVE, live=True):
                super().roof_live(case)
    return RoutedCap


def frame_trial(task):
    name, weights = task
    frame, spec, _ = lean_to_rafters.build()
    builder = routing_builder(weights) if weights else loadcases.LoadBuilder
    with patch.object(loadcases, 'LoadBuilder', builder):
        run = analysis.run(frame, spec['parameters'], 'L100', second_order=True)
    if not run.stable:
        raise ValueError(run.message)
    print(name, run.max_dcr, flush=True)
    return dict(case=name, cap_bearing_shares=weights, max_dcr=run.max_dcr,
                governing=max(run.members.values(), key=lambda m:m.dcr).member,
                drift=min(d['ratio'] for d in run.drift.values() if d['ratio']),
                passes=studies._passes(frame, run), equilibrium=run.equilibrium,
                tracked={m: run.members[m].dcr for m in ('W3','E.top','CT.top','R-W4','W2','E.clerestory','BWI')},
                deflection=analysis.deflection_violations(frame, run))


def study():
    frame, _, _ = lean_to_rafters.build()
    nodes, area, _ = concept.geometry()
    rafters, weights = rafter_layout(frame, area)
    hip = [hip_option(nodes,area,width) for width in (2, 2.5, 3)]
    selected = next((opt for opt in hip if opt['worst'][0]['utilisation']<=1), hip[-1])
    shares = {concept.CORNER_POSTS[corner]: force[2] for corner, force in selected['corner_reactions_lb'].items()}
    total = sum(shares.values())
    shares = {node: force/total for node, force in shares.items()}
    with ProcessPoolExecutor(max_workers=3) as pool:
        frames = list(pool.map(frame_trial,[('accepted',{}),('tapered-rafter-bearing-lines',weights),('hip-truss-corners',shares)]))
    for alternative in frames[1:]:
        assert all(abs(a['applied_lb'] - frames[0]['equilibrium'][case]['applied_lb']) < .2
                   for case,a in alternative['equilibrium'].items())
    return dict(tapered_rafters=rafters, hip_trusses=hip, frames=frames)


if __name__ == '__main__':
    (HERE/'comparison.json').write_text(json.dumps(study(),indent=2)+'\n')

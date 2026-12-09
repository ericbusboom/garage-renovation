"""Compare corner-frame variants on the accepted garage layout in PyNite."""
from __future__ import annotations

import argparse
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
import json
import math
from pathlib import Path
import shutil
import sys
import warnings

import numpy as np
from scipy.linalg import qr
from scipy.sparse import diags
from scipy.sparse.linalg import MatrixRankWarning, eigsh
from Pynite import Analysis

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'src/garage-openscad'))
import accepted_layout
import coupled_roof as roof
import north_doors

completion = roof.completion
SHED = {'S1', 'Shed hinge post', 'E-S2', 'E-S3'}
NW = {'W3', 'W4', 'N1'}
NE = {'E-N2', 'N2', 'E.W3'}
CUT_RAILS = {'BW', 'W.top', 'B-N', 'R-W4', 'B-SO', 'B-S', 'BE', 'E.top', 'BE.upper'}
BASE = dict(title='Revised geometry reference', idea='Inherited connections on the revised layout',
            shed='moment', northwest='moment', northeast='none', splice=False, deck=20, notes='')


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + '\n')


def steel_member(frame, name, start, end, section, width, depth, group):
    completion._add_member(frame, name, start, end, section, width, depth, group,
                           note='corner-frame trial section')


def add_diagonal(frame, name, start, end, *, size=3):
    ref = 'HSS3X3X3/16' if size == 3 else 'HSS2-1/2X2-1/2X1/8'
    steel_member(frame, name, start, end, ref, size, size, 'Bracing')


def accepted_frame(cap, layout):
    frame = cap.frame
    frame.version = 'corner-frame-study-20261209'
    doors = north_doors.align(frame, roof.bearing_axis)
    hinge_x = layout['door']['east_jamb'] + layout['shed']['wall_thickness'] / 2
    south = '@145.5,-63'
    for node in ('S1.base', 'S1.top', south):
        frame.nodes[node]['x'] = hinge_x
    north = completion._split(frame, 'B-S', (hinge_x, 2.5, 112.5), 'Shed hinge head')
    frame.nodes['Shed hinge base'] = dict(x=hinge_x, y=2.5, z=0., support=True,
                                         free_end=False, members=[])
    # Leave the B-S mesh station at the old jamb in place, and remove the post.
    # Replace both south diagonals with straight members to the relocated axis.
    rebuilt = {'DOOR-E', 'BR-S-1', 'BR-S-2'}
    frame.segments = [(m, i, j) for m, i, j in frame.segments if m not in rebuilt]
    for m in rebuilt:
        frame.members.pop(m)
        frame.section_of.pop(m)
        frame.unbraced_length_overrides.pop(m, None)
    frame.links = [(i, j, note) for i, j, note in frame.links if i != 'S1.top' and j != 'S1.top']
    steel_member(frame, 'Shed hinge post', 'Shed hinge base', north, 'HSS5X5X1/4', 5., 5., 'Columns')
    steel_member(frame, 'Shed west beam', south, north, 'W12X16', 3.99, 12., 'Beams')
    add_diagonal(frame, 'BR-S-1', 'S1.base', 'EF@-63', size=2.5)
    add_diagonal(frame, 'BR-S-2', 'EF@-63.base', south, size=2.5)
    incidence = defaultdict(set)
    for m, i, j in frame.segments:
        incidence[i].add(m)
        incidence[j].add(m)
    frame.nodes = {n: dict(frame.nodes[n], members=sorted(members)) for n, members in incidence.items()}
    frame.pinned_ends = [(m, n) for m, n in frame.pinned_ends if m in incidence.get(n, ())]
    frame.links = [(i, j, note) for i, j, note in frame.links if i in frame.nodes and j in frame.nodes]
    return doors


def make_frame(openscad, spec):
    cap = roof.Cap(openscad)
    layout = json.loads(accepted_layout.DATA.read_text())
    doors = accepted_frame(cap, layout)
    frame = cap.frame
    if spec['shed'] == 'braced':
        add_diagonal(frame, 'Shed east diagonal', 'EF@-6.base', 'EF@-63', size=2.5)
    if spec['northeast'] in {'braced', 'hybrid'}:
        add_diagonal(frame, 'NE lower north diagonal', 'EF@268.base', '@211.5,268')
        add_diagonal(frame, 'NE upper east diagonal', '@211.5,185', 'N2.top')
    if spec.get('extra') == 'collectors':
        for count, (a, b) in enumerate((('@-34,185', '@211.5,268'), ('@-34,268', '@211.5,185')), 1):
            add_diagonal(frame, f'Loft collector {count}', a, b)
    return cap, layout, doors


def panel_regions(frame, member, a, b):
    x, y = [(v + w) / 2 for v, w in zip(frame.xyz(a)[:2], frame.xyz(b)[:2])]
    if member in {'BW', 'W.top'} and y > 185 or member in {'B-N', 'R-W4'} and x < 40.35:
        return 'NW'
    if (member in {'B-S', 'B-SO'} and x > 154 or member == 'BE' and y < 2.5
            or member == 'Shed west beam'):
        return 'SE'
    if (member == 'B-N' and x > 211.5
            or member in {'E.top', 'BE.upper'} and y > 185):
        return 'NE'
    return 'field'


def rigid_joint(spec, region, member, attached_posts):
    if region == 'NW':
        return spec['northwest'] == 'moment' and bool(NW & attached_posts)
    if region == 'SE':
        # The north open portal is the third restraint line in the braced shed.
        return (spec['shed'] == 'moment' or member == 'B-S') and bool(SHED & attached_posts)
    if region == 'NE':
        return spec['northeast'] in {'moment', 'hybrid'} and bool(NE & attached_posts)
    return False


def configure(builder, cap, spec, reference=False):
    frame, model = cap.frame, builder.model
    releases = []
    locked = []
    for name, elements in builder.index.items():
        members = [model.members[e] for e in elements]
        group = frame.group(name)
        if reference or group == 'Columns' or name == 'E.W3':
            continue
        regions = [panel_regions(frame, name, m.i_node.name, m.j_node.name) for m in members]
        for index, member in enumerate(members):
            region = regions[index]
            other_i = regions[index - 1] if index else None
            other_j = regions[index + 1] if index + 1 < len(regions) else None
            for end, node, other in (('i', member.i_node, other_i), ('j', member.j_node, other_j)):
                n = node.name
                attached = set(frame.nodes[n]['members'])
                rigid = rigid_joint(spec, region, name, attached)
                terminal = other is None
                splice = spec['splice'] and name in CUT_RAILS and other is not None and other != region
                if (terminal or splice) and rigid:
                    # This overrides the inherited BE.upper explicit release for the chosen moment portal.
                    for axis in (4, 5):
                        member.Releases[(0 if end == 'i' else 6) + axis] = False
                    locked.append((member.name, n))
                elif terminal or splice:
                    for axis in (4, 5):
                        member.Releases[(0 if end == 'i' else 6) + axis] = True
                    releases.append((member.name, n, 'field splice' if splice else 'simple end'))
    if spec.get('extra') == 'fixed-shed-bases':
        for name in ('S1.base', 'Shed hinge base', 'EF@-63.base', 'EF@-6.base'):
            model.def_support(name, True, True, True, True, True, True)
    if spec.get('extra') == 'pinned-cap-seats':
        for i, (_, node, _, _) in enumerate(cap.connections.values()):
            name = f'Cap offset {i}'
            assert model.members[name].i_node.name == node
            model.def_releases(name, Rxj=True, Ryj=True, Rzj=True)
            releases.append((name, model.members[name].j_node.name, 'roof seat pin'))
    return dict(**stiffness_audit(model), released_ends=releases, selected_terminal_moment_ends=locked)


def stiffness_audit(model):
    model.add_load_combo('Stiffness audit', {})
    Analysis._prepare_model(model)
    k = model.Ke('Stiffness audit', check_stability=False).tocsr()
    dofs = ('support_DX', 'support_DY', 'support_DZ', 'support_RX', 'support_RY', 'support_RZ')
    free = []
    inactive = []
    for node in model.nodes.values():
        for axis, key in enumerate(dofs):
            d = node.ID * 6 + axis
            if axis >= 3 and abs(k[d, d]) < 1e-9:
                setattr(node, key, True)
                inactive.append((node.name, key[8:]))
            if not getattr(node, key):
                free.append(d)
    model.load_combos.pop('Stiffness audit')
    index_nodes = {n.ID: n for n in model.nodes.values()}
    gauge = []
    for _ in range(4):
        eig, vectors, scale = low_modes(k, free)
        null = np.abs(eig) < 1e-12
        if not np.any(null):
            break
        modes = scale @ vectors[:, null]
        axial_twist = np.array([d % 6 == 4 for d in free])
        # A free uniform spin of a vertical column is a coordinate gauge when
        # every attachment releases that action. Leave modes with translations
        # or other rotation components available for the mechanism check.
        if np.linalg.norm(modes[~axial_twist]) > 1e-5 * np.linalg.norm(modes):
            break
        active = np.flatnonzero(axial_twist)
        _, _, pivots = qr(modes[axial_twist].T, pivoting=True, mode='economic')
        removed = {free[active[i]] for i in pivots[:np.count_nonzero(null)]}
        for dof in sorted(removed):
            node = index_nodes[dof // 6]
            node.support_RY = True
            gauge.append((node.name, 'RY'))
        free = [d for d in free if d not in removed]
    eig, vectors, scale = low_modes(k, free)
    dominant = []
    if eig[0] < 1e-10:
        mode = scale @ vectors[:, 0]
        magnitudes = [abs(v) * (100 if dof % 6 >= 3 else 1) for v, dof in zip(mode, free)]
        for i in sorted(range(len(free)), key=magnitudes.__getitem__, reverse=True)[:8]:
            node, axis = divmod(free[i], 6)
            dominant.append((index_nodes[node].name, dofs[axis][8:], round(magnitudes[i] / max(magnitudes), 3)))
    return dict(scaled_low_mode=float(eig[0]), scaled_low_modes=eig.tolist(),
                dominant_near_zero_mode=dominant, inactive_rotations=inactive, free_spin_gauges=gauge)


def low_modes(k, free):
    stiffness = k[free, :][:, free]
    diagonal = stiffness.diagonal()
    if np.any(diagonal <= 0):
        raise ValueError('A free physical DOF has no tangent stiffness')
    scale = diags(1 / np.sqrt(diagonal))
    try:
        eig, modes = eigsh(scale @ stiffness @ scale, k=6, sigma=-1e-9, which='LM')
    except (RuntimeError, ValueError) as exc:
        raise ValueError(f'Stiffness audit failed: {exc}') from exc
    return eig, modes, scale


def metrics(data, model):
    members = data['members']
    roof_names = [n for n, m in members.items() if m['group'] == 'Decked cap']
    other_names = set(members) - set(roof_names)
    governing = lambda names: max((members[n] for n in sorted(names)), key=lambda row: row['dcr'])
    r = governing(roof_names)
    g = governing(other_names)
    drift = max(data['drift'].values(), key=lambda row: row['drift_in'])
    uplift_node, uplift = max(data['reactions'].items(), key=lambda pair: pair[1]['max_uplift'])
    floor_nodes = [n for n in model.nodes.values() if abs(n.Y - 112.5) < 0.01]
    service = [c for c in model.load_combos if c.startswith('S5')]
    floor_drift = max(math.hypot(n.DX[c], n.DZ[c]) for n in floor_nodes for c in service)
    pairs = [('W3.top', '@-34,185'), ('W4.top', '@-34,268'), ('N2.top', '@211.5,268'),
             ('@211.5,185,228.75', '@211.5,185')]
    upper_drift = max(math.hypot(model.nodes[a].DX[c] - model.nodes[b].DX[c],
                                 model.nodes[a].DZ[c] - model.nodes[b].DZ[c])
                      for a, b in pairs for c in service)
    return dict(solved=True, roof_ratio=r['dcr'], roof_member=r['member'], roof_case=r['combo'],
                retained_ratio=g['dcr'], retained_member=g['member'], retained_case=g['combo'],
                roof_drift_in=drift['drift_in'], loft_drift_in=round(floor_drift, 4),
                upper_interstory_in=round(upper_drift, 4), uplift_lb=uplift['max_uplift'],
                uplift_node=uplift_node, deflection_violations=data['deflection_violations'],
                gravity_equilibrium=data['equilibrium'], members_over_1=int(sum(m['dcr'] > 1 for m in members.values())))


def interface_actions(model):
    results = {}
    strengths = [c for c in model.load_combos if c.startswith('C')]
    for part in ('BW#3', 'BW#4'):
        m = model.members[part]
        at_end = m.j_node.name == '@-34,185'
        assert at_end or m.i_node.name == '@-34,185'
        x = m.L() if at_end else 0.
        results[part] = dict(peak_bending_kip_ft=max(math.hypot(m.moment('My',x,c),m.moment('Mz',x,c))
                                                   for c in strengths)/12000,
                             peak_axial_kip=max(abs(m.axial(x,c)) for c in strengths)/1000,
                             peak_vertical_shear_kip=max(abs(m.shear('Fy',x,c)) for c in strengths)/1000)
    return results


def force_balance(data, model):
    worst = {}
    for load_axis, reaction_axis, sign in (('fx','RxnFX',1),('fy','RxnFY',1),('fz','RxnFZ',-1)):
        balances = []
        for name, combo in model.load_combos.items():
            terms = [data['applied'].get(case, {}).get(load_axis, 0.) * factor
                     for case, factor in combo.factors.items()]
            reaction = sum(getattr(n,reaction_axis).get(name,0.) for n in model.nodes.values())
            error = abs(sign * sum(terms) + reaction)
            balances.append((error, name))
        error, combo = max(balances)
        worst[load_axis] = dict(residual_lb=round(error,4), combo=combo)
    return worst


def analyze(job):
    name, spec, openscad, output, second = job
    cap, _, _ = make_frame(openscad, spec)
    audit = {}

    def apply(builder):
        audit.update(configure(builder, cap, spec, reference=name == '00-reference'))
        if audit['scaled_low_mode'] < 1e-10:
            raise ValueError('Near-zero mode in scaled first-order stiffness')
        apply.model = builder.model

    try:
        with warnings.catch_warnings():
            warnings.simplefilter('error', MatrixRankWarning)
            data = roof.run(cap, spec['deck'] * 1000, second_order=second, configure=apply,
                            exposure=roof.ACCEPTED_WIND_EXPOSURE)
        results = metrics(data, apply.model)
        results['w3_interface'] = interface_actions(apply.model)
        results['force_balance'] = force_balance(data, apply.model)
        gauge_reaction = max((abs(apply.model.nodes[n].RxnMY[c])
                              for n, _ in audit['free_spin_gauges'] for c in apply.model.load_combos), default=0.)
        audit['max_gauge_reaction_lb_in'] = gauge_reaction
        if gauge_reaction > .01:
            raise ValueError(f'Free-spin gauge picked up {gauge_reaction:.3g} lb-in reaction')
        suffix = 'pdelta' if second else 'linear'
        write_json(output / f'{name}-{suffix}.json', data)
    except (ValueError, np.linalg.LinAlgError, MatrixRankWarning) as exc:
        results = dict(solved=False, message=str(exc))
    results['stiffness_audit'] = audit
    suffix = 'pdelta' if second else 'linear'
    write_json(output / f'{name}-{suffix}-summary.json', results)
    print(name, suffix, {k: v for k, v in results.items() if k not in
                          {'stiffness_audit', 'deflection_violations', 'gravity_equilibrium', 'w3_interface', 'force_balance'}}, flush=True)


def specs():
    return {'00-reference': BASE, **{p.stem: json.loads(p.read_text()) for p in sorted((HERE / 'variants').glob('*.json'))}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    parser.add_argument('--case', action='append', default=[])
    parser.add_argument('--openscad', default=shutil.which('openscad') or '/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD')
    parser.add_argument('--jobs', type=int, default=3)
    parser.add_argument('--pdelta', action='store_true')
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    cases = specs()
    jobs = [(name, cases[name], args.openscad, args.output, args.pdelta) for name in args.case or cases]
    if args.jobs == 1:
        for job in jobs:
            analyze(job)
    else:
        with ProcessPoolExecutor(max_workers=args.jobs) as pool:
            list(pool.map(analyze, jobs))


if __name__ == '__main__':
    main()

"""Join the decked hip roof to the retained garage in one PyNite model."""
from dataclasses import asdict
import json
import math
import sys

import numpy as np

import build as cad

STUDY = cad.SOURCE.parents[1] / 'studies' / '20261207.05-angle-iron-hip-roof'
sys.path.insert(0, str(STUDY))

import analysis
import completion
import frame
import loadcases
import loads
from check_deck import CHANNEL4, CHANNEL6, DECK_DEAD_PSF, SUBDIVISIONS
from check_roof import (Bar, E, G, SKIN_DEAD_PSF, STEEL_WEIGHT, angle_profile, area_xy,
                        eave_post_stations, layout, point, read_layout, split_members, tube_profile)
import lean_to_rafters

VERSION = 'accepted-decked-cap-20261207'
ACCEPTED_WIND_EXPOSURE = 'B'
DECK_STIFFNESSES = (5_000, 20_000)
SECTIONS = {
    'top': ('L2×2×3/16', angle_profile(2), ('angle', 2, 2, .1875)),
    'bottom': ('L2×2×3/16', angle_profile(2), ('angle', 2, 2, .1875)),
    'web': ('L2×2×3/16', angle_profile(2), ('angle', 2, 2, .1875)),
    'ridge': ('L3×3×3/16', angle_profile(3), ('angle', 3, 3, .1875)),
    'ridge_tie': ('L2×2×3/16', angle_profile(2), ('angle', 2, 2, .1875)),
    'purlin': ('400S162-54', CHANNEL4, ('channel', 1.625, 4, .0566)),
    'end_rafter': ('600S162-54', CHANNEL6, ('channel', 1.625, 6, .0566)),
    'seat': ('HSS2×2×1/8 trial', tube_profile(2, 2, .125), ('HSS', 2, 2, .125)),
    'bearing': ('HSS2½×2½×1/8 trial', tube_profile(2.5, 2.5, .125), ('HSS', 2.5, 2.5, .125)),
}
ROLE_LABEL = dict(top='top chord', bottom='bottom chord', web='web', purlin='channel',
                  ridge='ridge', ridge_tie='lower ridge tie', end_rafter='rafter', seat='seat', bearing='bearing')
PINNED = {'web', 'purlin', 'ridge_tie'}


def bearing_edge(label):
    if label.startswith('Clerestory'):
        return 'CT.top'
    if label.startswith('North beam'):
        return 'R-W4'
    return 'W.top' if label.startswith('West') or label in ('Corner SW', 'Corner NW') else 'E.top'


def bearing_axis(retained, edge, p):
    q = np.asarray(p[:2])
    for member, i, j in retained.segments:
        if member != edge:
            continue
        a, b = map(np.asarray, (retained.xyz(i), retained.xyz(j)))
        ab = (b - a)[:2]
        t = np.dot(q - a[:2], ab) / np.dot(ab, ab)
        if -1e-7 <= t <= 1 + 1e-7 and np.linalg.norm(a[:2] + t * ab - q) < 0.01:
            return tuple(a + t * (b-a))
    raise ValueError(f'Bearing {p} is off {edge}')


class Cap:
    pinned_roles = PINNED

    def __init__(self, openscad, *, row_fractions=None, center_end_rafters=False):
        raw, retained = read_layout(openscad)
        _, spec, info = lean_to_rafters.build()
        self.frame, self.params, self.cuts = retained, spec['parameters'], info['cuts']
        self.frame.version = VERSION
        self.removed = {m for m in retained.members if m.startswith('RF @')} | {'R-W3'}
        self.cells = []
        stations = eave_post_stations(retained)
        if center_end_rafters:
            ridge_y = raw[1][0][0][2][1]
            stations = {side: ridge_y for side in stations}
        bars, self.strips, _, supports = layout(raw, stations,
                                              subdivisions=SUBDIVISIONS, deck_cells=self.cells,
                                              ridge_tie=True, row_fractions=row_fractions)
        self.outline = raw[0]
        self.area = area_xy(raw[0][:4])
        if not math.isclose(sum(self.strips.values()), self.area, abs_tol=0.1):
            raise ValueError('The hip cap strip areas do not balance')
        self.connections = {}
        for label, p in supports.items():
            edge = bearing_edge(label)
            axis = bearing_axis(retained, edge, p)
            node = completion._split(retained, edge, axis, f'Cap support {label}')
            flange = point((p[0], p[1], axis[2] + retained.section_of[edge].d / 2))
            bars.append(Bar(label, 'bearing', flange, p))
            self.connections[label] = (edge, node, flange, p)

        ridge = next(bar for bar in bars if bar.role == 'ridge')
        spans = {tuple(sorted((a,b))) for _, a, b in self.strips if a != b}
        spans.discard(tuple(sorted((ridge.start, ridge.end))))
        bars.extend(Bar('Cap deck', 'purlin', *span) for span in sorted(spans))
        self.set_bars(bars)

    def set_bars(self, bars, extra_points=()):
        counters = {}
        self.bars = {}
        self.segment_groups = {}
        points = {p for bar in bars for p in (bar.start, bar.end)} | set(extra_points)
        self.names = {p: f'Cap node {i}' for i, p in enumerate(sorted(points))}
        for bar in bars:
            prefix = f'{bar.group} {self.role_label(bar.role)}'
            counters[prefix] = counters.get(prefix, 0) + 1
            name = f'{prefix} {counters[prefix]:02d}'
            self.bars[name] = bar
            self.segment_groups[name] = list(split_members([bar], points))

    def section(self, member):
        return SECTIONS[self.bars[member].role]

    def role_label(self, role):
        return ROLE_LABEL[role]

    def unbraced_length(self, member, segment, parent_length):
        return parent_length if self.bars[member].role == 'bottom' else math.dist(segment.start, segment.end)

    def add_to(self, model, deck_shear):
        model.add_material('Cap steel', E, G, .30, STEEL_WEIGHT)
        sections = {self.section(member)[0]: self.section(member)[1] for member in self.bars}
        for name, s in sections.items():
            model.add_section(f'Cap {name}', s.area, s.iy, s.iz, s.j)
        for p, name in self.names.items():
            model.add_node(name, *frame.to_fe(p))
        for i, (_, node, flange, _) in enumerate(self.connections.values()):
            model.add_member(f'Cap offset {i}', node, self.names[flange], 'link', 'link')
        strips = {}
        for member, grouped in self.segment_groups.items():
            section_name, _, _ = self.section(member)
            for k, (bar, _) in enumerate(grouped):
                name = f'{member}#{k}'
                model.add_member(name, self.names[bar.start], self.names[bar.end], 'Cap steel', f'Cap {section_name}')
                if bar.role in self.pinned_roles:
                    model.def_releases(name, Ryi=True, Rzi=True, Rxj=True, Ryj=True, Rzj=True)
                if bar.role in {'purlin', 'ridge'}:
                    strips[tuple(sorted((bar.start, bar.end)))] = name
        thickness = .03
        g = deck_shear / thickness
        model.add_material('Cap deck membrane', 2.6*g, g, .30, 0)
        for i, cell in enumerate(self.cells):
            model.add_quad(f'Cap deck {i}', *(self.names[p] for p in cell), thickness, 'Cap deck membrane')
        return strips

    def outcomes(self, model, combos):
        results = {}
        for member, bar in self.bars.items():
            section_name, profile, _ = self.section(member)
            length = math.dist(bar.start, bar.end)
            best = None
            for k, (segment, parent_length) in enumerate(self.segment_groups[member]):
                el = model.members[f'{member}#{k}']
                span = self.unbraced_length(member, segment, parent_length)
                axial_limit = profile.compression(span)
                for case in combos:
                    for x in np.linspace(0, el.L(), analysis.STATIONS):
                        p = el.axial(x, case)
                        my, mz = (el.moment(direction, x, case) for direction in ('My', 'Mz'))
                        bend = math.hypot(my/profile.sy, mz/profile.sz) / (.9*profile.fy)
                        axial = p / axial_limit if p >= 0 else -p / (.9*profile.fy*profile.area)
                        ratio = axial + bend
                        if best is None or ratio > best['dcr']:
                            best = dict(member=member, group='Decked cap', section=section_name, material='steel',
                                        dcr=ratio, combo=case, P=-p, Mz=mz, My=my,
                                        mode='axial plus biaxial bending', length=length,
                                        weight=length*profile.area*STEEL_WEIGHT, Lb=span,
                                        basis='Elastic and flexural-buckling screen', flags=[])
            results[member] = best
        return results


class CoupledLoads(loadcases.LoadBuilder):
    def __init__(self, retained, model, index, params, exposure, *, cap, deck_shear):
        super().__init__(retained, model, index, params, exposure, omit_surfaces=('upper_roof',))
        self.cap = cap
        self.panel_members = cap.add_to(model, deck_shear)

    def _cap_force(self, start, end, force, case):
        if start == end:
            for direction, value in zip(('FX', 'FY', 'FZ'), force):
                self._point(self.cap.names[start], direction, value, case)
        else:
            member = self.panel_members[tuple(sorted((start, end)))]
            length = self.model.members[member].L()
            for direction, value in zip(('FX', 'FY', 'FZ'), force):
                self._dist(member, direction, value / length, case)

    def _cap_gravity(self, pressure, case):
        for (_, start, end), area in self.cap.strips.items():
            self._cap_force(start, end, (0, -pressure * area, 0), case)
        self.applied[case].detail['hip_cap_plan_area_ft2'] = round(self.cap.area, 2)
        self.applied[case].detail['hip_cap_vertical_lb'] = round(-pressure*self.cap.area, 1)

    def dead(self, case='D'):
        super().dead(case)
        self._cap_gravity(SKIN_DEAD_PSF + DECK_DEAD_PSF, case)

    def roof_live(self, case='Lr'):
        super().roof_live(case)
        self._cap_gravity(loads.ROOF_LIVE, case)

    def _mean_roof_height(self):
        return max(self.cap.outline[-1][2], super()._mean_roof_height())

    def wind(self, direction, tag, gcpi_sign):
        super().wind(direction, tag, gcpi_sign)
        case = f'{tag}.{"pi" if gcpi_sign > 0 else "ni"}'
        height_ft = self._mean_roof_height()/12
        qh = loads.qz(height_ft, self.exposure)
        along_ft = self._plan_dims(direction)[1]
        h_over_l = height_ft/along_ft
        cap = self.cap.outline
        slope = (cap[4][2] - cap[0][2]) / ((cap[3][1] - cap[0][1])/2)
        if math.degrees(math.atan(slope)) >= 10:
            raise ValueError('This roof wind screen applies only to the shallow cap')
        normals = dict(west=(-slope,0,1), east=(slope,0,1),
                       south=(0,-slope,1), north=(0,slope,1))
        axis = 0 if direction[0] else 1
        sign = direction[axis]
        param = ('west_x', 'south_y') if sign > 0 else ('outer_east_x', 'north_y')
        edge = loadcases.param(self.params, param[axis])
        cap_force = np.zeros(3)
        for (face, start, end), area in self.cap.strips.items():
            distance = max(0, sign*((start[axis]+end[axis])/2-edge))/12
            cp = loads.cp_roof_parallel(distance, height_ft, h_over_l)
            pressure = qh * (loads.WIND['G']*cp - gcpi_sign*loads.WIND['GCpi'])
            vector = -pressure * area * np.asarray(normals[face])
            self._cap_force(start, end, frame.to_fe(vector), case)
            cap_force += vector
        self.applied[case].detail['hip_cap_vertical_lb'] = round(float(cap_force[2]), 1)


def run(cap, deck_shear, *, second_order, configure=None, exposure=None):
    def factory(*args):
        factory.builder = CoupledLoads(*args, cap=cap, deck_shear=deck_shear)
        if configure is not None:
            configure(factory.builder)
        return factory.builder

    summary = analysis.run(cap.frame, cap.params, loads.DESIGN_LIVE_CASE, omit=cap.removed,
                           exposure=exposure, second_order=second_order, load_builder=factory)
    if not summary.stable or not all(v['relative'] < 1e-5 for v in summary.equilibrium.values()):
        raise ValueError(f'Full-frame solve did not verify for {deck_shear}: {summary.message or summary.equilibrium}')
    model = factory.builder.model
    combos = loads.strength_combos(loads.DESIGN_LIVE_CASE)
    output = asdict(summary)
    roof = cap.outcomes(model, combos)
    output['members'].update(roof)
    roof_points = [model.nodes[n] for n in cap.names.values()]
    output.update(
        basic_wind_speed_mph=loads.WIND['V'],
        deck_shear_kip_per_in=deck_shear/1000, second_order=second_order,
        peak_cap_service_vertical_in=round(max(abs(n.DY['S3 D+Lr']) for n in roof_points), 4),
        roof_frame_max_ratio=max(v['dcr'] for v in roof.values()),
        deflection_violations=analysis.deflection_violations(cap.frame, summary),
        strength_combo_count=len(combos), service_combo_count=len(loads.service_combos(loads.DESIGN_LIVE_CASE)),
        removed_flat_members=sorted(cap.removed),
        bearings={label: dict(receiving_member=edge, frame_node=node, flange=flange, roof_node=p)
                  for label, (edge, node, flange, p) in cap.connections.items()},
    )
    return output


def display_frame(cap):
    rows, added = [], {}
    colors = {'Cross W': '#235b85', 'Cross E': '#235b85',
              'Center ridge': '#67439a', 'Lower ridge tie': '#67439a'}
    for name, bar in cap.bars.items():
        section_name, _, (family, width, depth, thickness) = cap.section(name)
        rows.append([name, bar.start, bar.end, family, width, depth, thickness, .5, []])
        color = (colors.get(bar.group, '#8a522a') if family == 'angle'
                 else '#4f5d65' if bar.role in {'bearing','seat'} else '#3c7371')
        added[name] = dict(section=section_name, color=color,
                           classification='simple' if bar.role in cap.pinned_roles else 'unassigned')
    return rows, added


def write_release(cap, output, analyses, openscad):
    """Build the accepted assembly and write results keyed to its named members."""
    primary = analyses[20_000, False]
    second_order = analyses[20_000, True]
    rows, added = display_frame(cap)
    model = output / 'garage.scad'
    cad.write_scad(model, cap.frame, cap.cuts, added_frame=rows, hidden_frame=cap.removed)
    wind_summary = f"{primary['basic_wind_speed_mph']:g} mph wind · Exposure {primary['exposure']}"
    cad.export_models(openscad, model, output, cap.frame, cap.cuts, results=primary['members'],
                      added_info=added, hidden_frame=cap.removed,
                      view_details={'sub': f'Accepted decked roof · {wind_summary} · preliminary analysis'})

    def write_json(name, data):
        (output / name).write_text(json.dumps(data, indent=2, allow_nan=False) + '\n')

    nodes = {n: v for n, v in cap.frame.nodes.items()}
    nodes.update({n: dict(zip(('x','y','z'), p)) for p, n in cap.names.items()})
    segments = [(m, i, j) for m, i, j in cap.frame.segments if m not in cap.removed]
    segments.extend((m, cap.names[s.start], cap.names[s.end])
                    for m, group in cap.segment_groups.items() for s, _ in group)
    links = [*cap.frame.links, *((n, cap.names[flange], 'Roof seat eccentric offset')
                                 for _, n, flange, _ in cap.connections.values())]
    geometry = dict(frame_version=VERSION, units='in', nodes=nodes, segments=segments, links=links,
                    sections={**{m: s.name for m, s in cap.frame.section_of.items() if m not in cap.removed},
                              **{m: d['section'] for m, d in added.items()}},
                    pinned_ends=[(m,n) for m,n in cap.frame.pinned_ends if m not in cap.removed]
                                + [(m,cap.names[p]) for m,b in cap.bars.items() if b.role in cap.pinned_roles
                                   for p in (b.start,b.end)],
                    deck_cells=[[cap.names[p] for p in cell] for cell in cap.cells], cuts=cap.cuts)
    primary['comparison'] = [
        dict(deck_shear_kip_per_in=stiffness/1000, second_order=pdelta,
             worst_roof_members=sorted((m for name, m in a['members'].items() if name in cap.bars),
                                       key=lambda m: -m['dcr'])[:10],
             retained_frame_max_ratio=max(m['dcr'] for name, m in a['members'].items() if name not in cap.bars),
             wind_drift=a['drift'], equilibrium=a['equilibrium'])
        for (stiffness, pdelta), a in analyses.items()
    ]
    write_json('geometry.json', geometry)
    write_json('analysis.json', primary)
    write_json('analysis-second-order.json', second_order)


def build_accepted(openscad, output):
    cap = Cap(openscad)
    analyses = {}
    for stiffness in reversed(DECK_STIFFNESSES):
        for second_order in (False, True):
            print(f'Running the full garage at G′={stiffness/1000:g} kip/in (P-Delta={second_order})', flush=True)
            analyses[stiffness, second_order] = run(
                cap, stiffness, second_order=second_order, exposure=ACCEPTED_WIND_EXPOSURE)
    write_release(cap, output, analyses, openscad)

"""Test a level wide-flange fascia ring and two full-span transverse girders."""
import argparse
from collections import defaultdict
from dataclasses import asdict, replace
import json
import math
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'studies' / '20261209.04-roof-chord-stability'))
from check_chords import BRACE, OPENSCAD, TrialCap, add_analysis_nodes, stability_factors
import coupled_roof as roof
import sections

TOP = 238.25
FASCIA = ('W.top', 'E.top', 'CT.top', 'R-W4')
GIRDERS = {'Cross W bottom chord 01': 'Cross W girder',
           'Cross E bottom chord 01': 'Cross E girder'}
FASCIA_COLOR = '#333f46'
GIRDER_COLOR = '#285e72'
EAVE_CASE = 'Roof cap only'


def add_node(frame, name, point):
    frame.nodes[name] = dict(zip(('x', 'y', 'z'), point), support=False, free_end=False, members=[])


class FasciaCap(TrialCap):
    def __init__(self, openscad, fascia_section, girder_section, *, heels_on_girders,
                 crossbar_station, prepare_frame=None, level_end_rafters=False):
        super().__init__(openscad, tubes=True, seat_ridge=True,
                         closed_sections=True, light_closed=True,
                         row_fractions=(0, crossbar_station, 1), center_end_rafters=level_end_rafters)
        self.frame.version = 'w-beam-roof-fascia-20261209'
        if prepare_frame is not None:
            prepare_frame(self.frame)
        self.fascia_section, self.girder_section = map(sections.get, (fascia_section, girder_section))
        self.heels_on_girders = heels_on_girders
        self.crossbar_station = crossbar_station
        self.level_end_rafters = level_end_rafters
        self.x0, self.y0, bottom = self.bars['Hip SW bottom chord 01'].start
        self.x1, self.y1, _ = self.bars['Hip NE bottom chord 01'].start
        shift = TOP - bottom

        def lower(p):
            return roof.point((p[0], p[1], p[2] + shift))

        self.strips = {(side, lower(a), lower(b)): area for (side, a, b), area in self.strips.items()}
        self.cells = [tuple(map(lower, cell)) for cell in self.cells]
        deck_points = {p for cell in self.cells for p in cell}
        deck_points.update(p for _, a, b in self.strips for p in (a, b))
        self.outline = [lower(p) for p in self.outline]
        self.edge_strips = {self.key(a, b): edge for _, a, b in self.strips
                            if a != b and (edge := self.edge(a, b))}
        cross = {name: replace(self.bars[name], start=lower(self.bars[name].start),
                               end=lower(self.bars[name].end)) for name in GIRDERS}
        inset = 2 + self.fascia_section.b / 2
        top_chord = self.bars['Cross W top chord 01']
        pitch = (top_chord.end[2]-top_chord.start[2]) / (top_chord.end[1]-top_chord.start[1])
        heel_points = defaultdict(list)
        self.end_rafter_offsets = []
        bars = []
        for name, bar in self.bars.items():
            new = replace(bar, start=lower(bar.start), end=lower(bar.end))
            if (name not in GIRDERS and bar.role not in {'seat', 'bearing'}
                    and (bar.role != 'purlin' or self.key(new.start, new.end) not in self.edge_strips)):
                if heels_on_girders and bar.group in {'Cross W', 'Cross E'}:
                    points = [new.start, new.end]
                    for i, (x, y, z) in enumerate(points):
                        if y in (self.y0, self.y1):
                            rise = 0 if z == TOP else inset*pitch
                            points[i] = roof.point((x, y + (inset if y == self.y0 else -inset), z + rise))
                            heel_points[x, y].append(points[i])
                    new = replace(new, start=points[0], end=points[1])
                if level_end_rafters and bar.role == 'end_rafter':
                    # Keep the girder above the fascia and under the roof skin.
                    # A short upright transfers the existing deck row to it.
                    depth = self.section(name)[2][2]
                    z = TOP + depth/2
                    target = tuple(a + crossbar_station*(b-a) for a, b in zip(new.start, new.end))
                    deck_joint = min(deck_points, key=lambda p: math.dist(p, target))
                    if math.dist(deck_joint, target) > .03:
                        raise ValueError(f'{bar.group} deck post misses the existing crossbar row')
                    crossbar_depth = max(self.section(n)[2][2] for n, crossbar in self.bars.items()
                                         if crossbar.role == 'purlin'
                                         and deck_joint in (lower(crossbar.start), lower(crossbar.end)))
                    axis = (*deck_joint[:2], z)
                    post_base = (*deck_joint[:2], z+depth/2)
                    post_head = (*deck_joint[:2], deck_joint[2]-crossbar_depth/2)
                    bars.append(roof.Bar(bar.group, 'end_deck_post', post_base, post_head))
                    self.end_rafter_offsets.extend(((axis, post_base), (post_head, deck_joint)))
                    new = replace(new, start=(*new.start[:2], z), end=(*new.end[:2], z))
                bars.append(new)
        self.removed_channels = len(self.edge_strips)
        self.connections = {}
        self.set_bars(bars, extra_points=(p for link in self.end_rafter_offsets for p in link))

        for point in sorted(deck_points - self.names.keys()):
            self.names[point] = f'Cap node {len(self.names)}'
        self.level_fascia()
        self.contacts = defaultdict(list)
        for p in self.names:
            edge = self.edge(p, p)
            if edge:
                self.contacts[self.split_fascia(edge, p)].append(p)
        self.tie_nodes = []
        for old_name, member in GIRDERS.items():
            beam = cross[old_name]
            a, b = beam.start, beam.end
            center = roof.point(tuple((u+v)/2 for u, v in zip(a, b)))
            self.tie_nodes.append(center)
            depth = self.girder_section.d
            middle = f'{member} center'
            add_node(self.frame, middle, (*center[:2], TOP-depth/2))
            ends = []
            for suffix, edge, point in (('south', 'CT.top', a), ('north', 'R-W4', b)):
                rim = self.split_fascia(edge, point)
                if depth == self.fascia_section.d:
                    ends.append(rim)
                else:
                    node = f'{member} {suffix}'
                    add_node(self.frame, node, (*point[:2], TOP-depth/2))
                    self.frame.links.append((node, rim, 'Flush girder end offset'))
                    ends.append(node)
            start, end = ends
            roof.completion._add_member(self.frame, member, start, end,
                                        self.girder_section.name, self.girder_section.b, depth, 'Beams')
            self.frame.segments.remove((member, start, end))
            self.frame.segments.extend(((member, start, middle), (member, middle, end)))
            if heels_on_girders:
                for suffix, point, inward in (('south', a, 1), ('north', b, -1)):
                    seat = (point[0], point[1] + inward*inset, TOP-depth/2)
                    node = roof.completion._split(self.frame, member, seat, f'{member} {suffix} heel seat')
                    self.contacts[node].extend(sorted(set(heel_points[point[:2]])))
            self.contacts[middle].append(center)
            self.frame.unbraced_length_overrides[member] = math.dist(a, b)
        self.update_incidence()

    @staticmethod
    def key(a, b):
        return tuple(sorted((a, b)))

    def edge(self, a, b):
        for axis, line, name in ((0, self.x0, 'W.top'), (0, self.x1, 'E.top'),
                                 (1, self.y0, 'CT.top'), (1, self.y1, 'R-W4')):
            if abs(a[axis]-line) < .01 and abs(b[axis]-line) < .01:
                return name
        return None

    def level_fascia(self):
        f = self.frame
        level = TOP - self.fascia_section.d/2
        old = {n for m, a, b in f.segments if m in FASCIA for n in (a, b)}
        station_nodes = {}
        remap = {}
        for name in sorted(old):
            x, y, _ = f.xyz(name)
            key = (x, y)
            if key not in station_nodes:
                node = f'Fascia at {x:g},{y:g}'
                station_nodes[key] = node
                add_node(f, node, (x, y, level))
            remap[name] = station_nodes[key]

        self.fascia_supports = sorted({m for m, a, b in f.segments if m not in FASCIA
                                       and m not in self.removed and (a in old or b in old)})
        self.fascia_soffit = TOP - self.fascia_section.d
        bearing_nodes = {}
        for m, a, b in f.segments:
            if m not in self.fascia_supports:
                continue
            for name in (a, b):
                if name not in remap or remap[name] in bearing_nodes:
                    continue
                beam = remap[name]
                x, y, _ = f.xyz(beam)
                bearing = f'{beam} underside'
                add_node(f, bearing, (x, y, self.fascia_soffit))
                bearing_nodes[beam] = bearing

        def remap_node(name, member=None):
            beam = remap.get(name, name)
            return beam if member in FASCIA else bearing_nodes.get(beam, beam)

        mapped = [(m, remap_node(a, m), remap_node(b, m)) for m, a, b in f.segments]
        f.segments = [(m, a, b) for m, a, b in mapped if a != b]
        for member, data in f.members.items():
            data['nodes'] = list(dict.fromkeys(remap_node(n, member) for n in data['nodes']))
            if member in FASCIA:
                section = self.fascia_section
                f.section_of[member] = section
                data.update(width=section.b, depth=section.d, section_reference=section.name)
                f.unbraced_length_overrides[member] = f.member_length(member)
        f.links = [(remap_node(a), remap_node(b), reason) for a, b, reason in f.links
                   if remap_node(a) != remap_node(b)]
        f.links.extend((bearing, beam, 'Fascia bottom-flange bearing offset')
                       for beam, bearing in bearing_nodes.items())
        f.pinned_ends = list(dict.fromkeys((m, remap_node(n, m)) for m, n in f.pinned_ends))
        for name in old:
            del f.nodes[name]
        self.update_incidence()

    def update_incidence(self):
        incidence = defaultdict(set)
        for member, a, b in self.frame.segments:
            incidence[a].add(member)
            incidence[b].add(member)
        for name, data in self.frame.nodes.items():
            data['members'] = sorted(incidence[name])

    def split_fascia(self, edge, p):
        f = self.frame
        # At a corner either side resolves to the same node.
        ordinate = 1 if edge in {'W.top', 'E.top'} else 0
        axis = (*p[:2], TOP-self.fascia_section.d/2)
        return roof.completion._split(f, edge, axis, f'{edge} roof bearing {p[ordinate]:g}')

    def role_label(self, role):
        if role == 'purlin':
            return 'crossbar'
        if role == 'end_deck_post':
            return 'deck post'
        return super().role_label(role)

    def section(self, member):
        if self.bars[member].role == 'end_deck_post':
            return BRACE
        return super().section(member)

    def add_to(self, model, deck_shear):
        result = super().add_to(model, deck_shear)
        for parent, name, _ in self.contact_links():
            model.add_member(f'Fascia contact {name}', parent, name, 'link', 'link')
        return result

    def contact_links(self):
        for parent, points in self.contacts.items():
            for p in sorted(points, key=lambda xyz: xyz[2]):
                name = self.names[p]
                yield parent, name, 'Upper roof bearing offset'
                parent = name
        for a, b in self.end_rafter_offsets:
            yield self.names[a], self.names[b], 'End rafter deck post bearing offset'


class FasciaLoads(roof.CoupledLoads):
    def __init__(self, *args, cap, deck_shear):
        super().__init__(*args, cap=cap, deck_shear=deck_shear)
        self.edge_members = {}
        for (a, b), edge in cap.edge_strips.items():
            axis = 1 if edge in {'W.top', 'E.top'} else 0
            low, high = sorted((a[axis], b[axis]))
            coord = lambda node: cap.frame.xyz(node.name)[axis]
            pieces = [self.model.members[m] for m in self.index[edge]]
            selected = [m for m in pieces if all(low-.01 <= coord(n) <= high+.01
                                                for n in (m.i_node, m.j_node))]
            length = sum(m.L() for m in selected)
            if not math.isclose(length, high-low, abs_tol=.02):
                raise ValueError(f'Incomplete fascia tributary strip on {edge}: {length} vs. {high-low}')
            self.edge_members[cap.key(a, b)] = (selected, length)

    def _cap_force(self, start, end, force, case):
        edge = self.edge_members.get(self.cap.key(start, end))
        if edge is None:
            super()._cap_force(start, end, force, case)
            return
        pieces, length = edge
        offset = start[2] - (TOP - self.cap.fascia_section.d/2)
        for member in pieces:
            for direction, component in zip(('FX', 'FY', 'FZ'), force):
                self._dist(member.name, direction, component/length, case)
            # Preserve the moment of the wind force at the eave above the web axis.
            half_share = member.L() / (2*length)
            for node in (member.i_node, member.j_node):
                self._point(node.name, 'MX', offset*force[2]*half_share, case)
                self._point(node.name, 'MZ', -offset*force[0]*half_share, case)


def solve(cap, *, second_order, deck_shear, mesh, load_builder=FasciaLoads, roof_live_share=True):
    combos = roof.loads.strength_combos(roof.loads.DESIGN_LIVE_CASE)
    service = roof.loads.service_combos(roof.loads.DESIGN_LIVE_CASE)

    def factory(*args):
        builder = load_builder(*args, cap=cap, deck_shear=deck_shear)
        add_analysis_nodes(builder.model, cap, mesh)
        factory.builder = builder
        return builder

    result = roof.analysis.run(cap.frame, cap.params, roof.loads.DESIGN_LIVE_CASE,
                               exposure=roof.ACCEPTED_WIND_EXPOSURE, omit=cap.removed,
                               second_order=second_order, load_builder=factory)
    if not result.stable or not all(v['relative'] < 1e-5 for v in result.equilibrium.values()):
        raise ValueError(result.message or result.equilibrium)
    builder = factory.builder
    model = builder.model
    output = asdict(result)
    output['members'].update(cap.outcomes(model, combos))
    balances = {}
    for case in (*combos, *service):
        applied = (model.P(case) - model.FER(case)).reshape(-1, 6)[:, :3].sum(axis=0)
        reactions = [sum(getattr(node, f'RxnF{axis}').get(case, 0.) for node in model.nodes.values())
                     for axis in 'XYZ']
        balances[case] = [float(load + reaction) for load, reaction in zip(applied, reactions)]
    output['force_balance_residual_lb_pynite_xyz'] = balances
    output['deflection_violations'] = roof.analysis.deflection_violations(cap.frame, result)
    output['cap_service_vertical_in'] = max(abs(model.nodes[n].DY['S3 D+Lr']) for n in cap.names.values())
    output.update(wind_mph=roof.loads.WIND['V'], second_order=second_order, deck_shear=deck_shear,
                  max_cap_element_length_in=mesh, strength_combinations=len(combos),
                  service_combinations=len(service), removed_eave_crossbars=cap.removed_channels,
                  heels_on_girders=cap.heels_on_girders, crossbar_station=cap.crossbar_station,
                  level_end_rafters=cap.level_end_rafters)
    if not second_order:
        output['elastic_buckling_factors'] = stability_factors(model)
    if not second_order and roof_live_share:
        builder._cap_gravity(roof.loads.ROOF_LIVE, EAVE_CASE)
        model.add_load_combo(EAVE_CASE, {EAVE_CASE: 1}, combo_tags=[EAVE_CASE])
        model.analyze_linear(combo_tags=[EAVE_CASE], check_stability=True)
        # Take vertical forces at the outside ends of the girders only.
        shares = {}
        for name in GIRDERS.values():
            ends = [m for p in builder.index[name] for m in model.members[p].sub_members.values()]
            shares[name] = float(ends[0].F(EAVE_CASE)[1, 0] + ends[-1].F(EAVE_CASE)[7, 0])
        output['isolated_cap_roof_live_lb'] = round(roof.loads.ROOF_LIVE * cap.area, 1)
        output['transverse_girder_cap_roof_live_lb'] = shares
    return output


def write_view(openscad, output, cap, result, *, layout=None, north_door=None, view_details=None,
               frame_rows=()):
    rows, parts = roof.display_frame(cap)
    if cap.level_end_rafters:
        for row in rows:
            if cap.bars[row[0]].role == 'end_rafter':
                x, y, z = row[2]
                # The work point sits on the cross-truss kingpost centerline.
                offset = math.copysign(BRACE[2][1]/2, row[1][0] - x)
                row[2] = (x+offset, y, z)
    rows.extend(frame_rows)
    for name in (*FASCIA, *GIRDERS.values()):
        color = FASCIA_COLOR if name in FASCIA else GIRDER_COLOR
        parts[name] = dict(section=cap.frame.section_of[name].name, color=color, classification='unassigned')
    model = output / 'garage.scad'
    roof.cad.write_scad(model, cap.frame, cap.cuts, added_frame=rows, hidden_frame=cap.removed,
                        southeast=layout, north_door=north_door,
                        steel_fascia=(TOP, cap.outline[0][2], cap.fascia_supports, list(GIRDERS.values())))
    details = dict(sub='Level W-beam fascia and transverse girders · trial',
                   models=[], initialPreset='frame') if view_details is None else view_details
    roof.cad.export_models(openscad, model, output, cap.frame, cap.cuts, results=result['members'],
                           added_info=parts, hidden_frame=cap.removed, steel_fascia=True,
                           south_entry=layout['door'] if layout else None, view_details=details)
    dims = dict(fascia_top_in=TOP, fascia_bearing_in=cap.fascia_soffit,
                fascia_supports=cap.fascia_supports, hip_eave_in=cap.outline[0][2], fascia=list(FASCIA),
                transverse_girders=list(GIRDERS.values()), lower_tie_in=math.dist(*cap.tie_nodes),
                steel=[row[:8] for row in roof.cad.display_rows(cap.frame, cap.cuts, rows)
                       if row[0] in parts])
    return dims


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    parser.add_argument('--openscad', default=OPENSCAD)
    parser.add_argument('--fascia', default='W8X24')
    parser.add_argument('--girder', default='W8X24')
    parser.add_argument('--deck-shear', type=int, default=20_000)
    parser.add_argument('--mesh', type=float, default=24)
    parser.add_argument('--second-order', action='store_true')
    parser.add_argument('--heels-on-girders', action='store_true')
    parser.add_argument('--crossbar-station', type=float, default=.5, help='Station from eave to ridge')
    parser.add_argument('--view', action='store_true')
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    if not 0 < args.crossbar_station < 1:
        parser.error('--crossbar-station must be strictly between 0 and 1')
    cap = FasciaCap(args.openscad, args.fascia, args.girder, heels_on_girders=args.heels_on_girders,
                    crossbar_station=args.crossbar_station)
    result = solve(cap, second_order=args.second_order, deck_shear=args.deck_shear, mesh=args.mesh)
    file = 'analysis-second-order.json' if args.second_order else 'analysis.json'
    (args.output / file).write_text(json.dumps(result, indent=2, allow_nan=False) + '\n')
    if args.view:
        dims = write_view(args.openscad, args.output, cap, result)
        (args.output / 'geometry.json').write_text(json.dumps(dims, indent=2, allow_nan=False) + '\n')


if __name__ == '__main__':
    main()

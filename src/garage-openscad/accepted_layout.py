"""Analyze and export the selected garage roof, north doors, and southeast frame."""

from collections import defaultdict
from functools import partial
import json
import math
import sys

import build as cad
import coupled_roof as roof
import north_doors

ROOT = cad.SOURCE.parents[1]
DATA = ROOT / 'data/model/accepted-southeast-layout.json'
VERSION = 'accepted-w8-roof-southeast-20261209'


def shed_frame(frame, layout, *, flange_bearings=False):
    """Build the relocated S1 and shed opening on the analytical frame."""
    hinge_x = layout['door']['east_jamb'] + layout['shed']['wall_thickness'] / 2
    south, north_beam = '@145.5,-63', 'B-S'
    south_y = frame.xyz(south)[1]
    north_y = frame.xyz(frame.members[north_beam]['nodes'][0])[1]
    head = roof.bearing_axis(frame, north_beam, (hinge_x, north_y))
    north = roof.completion._split(frame, north_beam, head, 'Shed hinge head')
    for node in ('S1.base', 'S1.top', south):
        frame.nodes[node]['x'] = hinge_x
    frame.nodes['Shed hinge base'] = dict(x=hinge_x, y=north_y, z=0., support=True,
                                         free_end=False, members=[])
    rebuilt = {'DOOR-E', 'BR-S-1', 'BR-S-2'}
    frame.segments = [(m, i, j) for m, i, j in frame.segments if m not in rebuilt]
    for member in rebuilt:
        frame.members.pop(member)
        frame.section_of.pop(member)
        frame.unbraced_length_overrides.pop(member, None)
    frame.links = [(i, j, note) for i, j, note in frame.links if 'S1.top' not in (i, j)]

    def add(name, start, end, section, width, depth, group):
        roof.completion._add_member(frame, name, start, end, section, width, depth, group,
                                    note='southeast framing screening section')

    hinge_top = north
    south_brace_head = south
    if flange_bearings:
        # Put the posts at the actual bearing surfaces. Keep the line of the
        # beams and their offset load transfer in the solver.
        frame.nodes['Shed hinge bearing'] = dict(x=hinge_x, y=north_y,
            z=head[2]-frame.section_of[north_beam].d/2, support=False, free_end=False, members=[])
        hinge_top = 'Shed hinge bearing'
        frame.nodes['S1.top']['z'] = frame.xyz(south)[2]-frame.section_of['B-SO'].d/2
        frame.segments = [(m, i, j) for m, i, j in frame.segments if m != 'S1']
        frame.segments.append(('S1', 'S1.base', 'S1.top'))
        frame.members['S1']['nodes'] = ['S1.base', 'S1.top']
        frame.links.extend(((hinge_top, north, 'Shed hinge post bottom-flange bearing'),
                            ('S1.top', south, 'S1 bottom-flange bearing')))
        south_brace_head = 'S1.top'

    section = frame.section_of[north_beam]
    add('Shed hinge post', 'Shed hinge base', hinge_top, 'HSS5X5X1/4', 5., 5., 'Columns')
    add('Shed west beam', south, north, section.name, section.b, section.d, 'Beams')
    add('BR-S-1', 'S1.base', 'EF@-63', 'HSS2-1/2X2-1/2X1/8', 2.5, 2.5, 'Bracing')
    add('BR-S-2', 'EF@-63.base', south_brace_head, 'HSS2-1/2X2-1/2X1/8', 2.5, 2.5, 'Bracing')

    incidence = defaultdict(set)
    for member, i, j in frame.segments:
        incidence[i].add(member)
        incidence[j].add(member)
    frame.nodes = {n: dict(frame.nodes[n], members=sorted(members)) for n, members in incidence.items()}
    frame.pinned_ends = [(m, n) for m, n in frame.pinned_ends if m in incidence.get(n, ())]
    frame.links = [(i, j, note) for i, j, note in frame.links if i in frame.nodes and j in frame.nodes]
    return dict(s1_axis_in=hinge_x, south_y_in=south_y, north_y_in=north_y,
                bearing_in=head[2]-section.d/2, hinge_post_section=frame.section_of['Shed hinge post'].name,
                west_beam_section=section.name)


def accepted_analysis_model(openscad, *, level_end_rafters=True, upper_north_brace=False):
    """Build the selected frame and its accepted load builder without exporting CAD."""
    sys.path.insert(0, str(ROOT / 'studies/20261209.08-w-beam-roof-fascia'))
    from roof_fascia import FasciaCap, FasciaLoads

    class AcceptedLoads(FasciaLoads):
        def __init__(self, *args, brace_mesh=None, **kwargs):
            super().__init__(*args, **kwargs)
            if brace_mesh is not None:
                # Refine PyNite's internal results along the tension diagonal.
                # The geometry and the physical brace buckling length stay intact.
                for element in self.index['BR-NU-1']:
                    member = self.model.members[element]
                    a, b = member.i_node, member.j_node
                    divisions = math.ceil(member.L()/brace_mesh)
                    for index in range(1, divisions):
                        fraction = index / divisions
                        point = [getattr(a, axis) + fraction*(getattr(b, axis)-getattr(a, axis))
                                 for axis in 'XYZ']
                        self.model.add_node(f'{element} check {index}', *point)
            surf = roof.loadcases.surf
            x, south, north = (shed[k] for k in ('s1_axis_in', 'south_y_in', 'north_y_in'))
            height = shed['bearing_in']
            outside_x = roof.loadcases.param(self.params, 'outer_east_x')
            wall_end = roof.loadcases.param(self.params, 'east_x')
            for name, origin, axis, normal, length in (
                ('shed_west_wall', (x, south, 0), (0, 1, 0), (-1, 0, 0), north-south),
                ('shed_south_extension', (wall_end, south, 0), (1, 0, 0), (0, -1, 0),
                 outside_x-wall_end),
            ):
                wall = surf.Surface(name, 'wall', origin, axis, (0, 0, 1), normal,
                                    surf.Polygon([(0, 0), (length, 0), (length, height), (0, height)]),
                                    tolerance=4.0, label=name.replace('_', ' '))
                self.surfaces[name] = wall
                self.trib[name] = surf.tributary(self.frame, wall, self.index,
                                                 exclude_members=self._canopy_set)
                if abs(self.trib[name].closure - 1) > 1e-6:
                    raise ValueError(f'Unassigned shed wall tributary area at {name}')

    layout = json.loads(DATA.read_text())
    doors, shed = {}, {}
    version = VERSION if not level_end_rafters else 'level-end-rafters-20261209'
    if upper_north_brace:
        version = 'upper-north-brace-20261209'

    def prepare(frame):
        doors.update(north_doors.align(frame, roof.bearing_axis))
        shed.update(shed_frame(frame, layout, flange_bearings=True))
        if upper_north_brace:
            north_doors.raise_northwest_brace(frame)
        frame.version = version

    cap = FasciaCap(openscad, 'W8X24', 'W8X24', heels_on_girders=True, crossbar_station=.5,
                    prepare_frame=prepare, level_end_rafters=level_end_rafters)
    doors['roof_axis_in'] = cap.fascia_soffit + cap.fascia_section.d/2
    doors['roof_bearing_in'] = cap.fascia_soffit

    return cap, AcceptedLoads, layout, doors, shed, version


def build_accepted_layout(openscad, output, *, level_end_rafters=True, upper_north_brace=False):
    cap, AcceptedLoads, layout, doors, shed, version = accepted_analysis_model(
        openscad, level_end_rafters=level_end_rafters, upper_north_brace=upper_north_brace)
    from roof_fascia import solve, write_view

    def analyze(filename, *, second_order, deck_shear, mesh):
        print(f'Accepted garage: deck {deck_shear/1000:g} kip/in, second order {second_order}', flush=True)
        brace_mesh = mesh if second_order else None
        result = solve(cap, second_order=second_order, deck_shear=deck_shear,
                       mesh=mesh, load_builder=partial(AcceptedLoads, brace_mesh=brace_mesh))
        result['max_north_door_brace_element_length_in'] = brace_mesh
        result['southeast'] = shed
        (output / filename).write_text(json.dumps(result, indent=2, allow_nan=False) + '\n')
        return result

    first = analyze('analysis.json', second_order=False, deck_shear=20_000, mesh=24)
    analyze('analysis-second-order.json', second_order=True, deck_shear=20_000, mesh=12)
    analyze('analysis-soft-deck.json', second_order=True, deck_shear=5_000, mesh=12)
    details = {'sub': 'Previous W8×24 roof with sloped end rafters · 96 mph Exposure B',
               'initialColor': 'utilisation', 'models': []}
    if level_end_rafters:
        soft = analyze('analysis-soft-deck-linear.json', second_order=False, deck_shear=5_000, mesh=24)
        factor = min(soft['elastic_buckling_factors'].values())
        description = ('Accepted W8×24 roof · BR-N-2 at the second floor' if upper_north_brace
                       else 'W8×24 roof with level end rafters · Ground-floor BR-N-2')
        details = {'sub': f'{description} · 96 mph Exposure B', 'initialColor': 'utilisation'}
        if factor < 1:
            details['sub'] += f' · Softer-deck buckling flag ({factor:.2f}×)'

    # Shorten the visible beam to the receiving flange faces. Its solver
    # centerline reaches the B-S and B-SO web work points.
    west = next(row for row in cad.frame_data(cap.frame, cap.cuts) if row[0] == 'Shed west beam')
    for index, receiving, sign in ((1, 'B-SO', 1), (2, 'B-S', -1)):
        x, y, z = west[index]
        west[index] = (x, y+sign*cap.frame.section_of[receiving].b/2, z)
    geometry = write_view(
        openscad, output, cap, first, layout=layout, north_door=north_doors.wall_dimensions(doors),
        view_details=details, frame_rows=[west])
    display = {row[0]: row for row in [*cad.frame_data(cap.frame, cap.cuts), *geometry['steel'], west]
               if row[0] not in cap.removed}
    geometry.update(units='in', frame_version=version,
                    status=('accepted geometry, preliminary analysis' if upper_north_brace
                            else 'previous geometry, preliminary analysis'),
                    southeast=layout, north_doors=doors, shed_framing=shed,
                    members={name: dict(start=row[1], end=row[2], family=row[3],
                                        width=row[4], depth=row[5]) for name, row in display.items()},
                    nodes={**cap.frame.nodes, **{n: dict(zip(('x','y','z'), p))
                                                for p, n in cap.names.items()}},
                    segments=[(m, i, j) for m, i, j in cap.frame.segments if m not in cap.removed]
                             + [(m, cap.names[bar.start], cap.names[bar.end])
                                for m, pieces in cap.segment_groups.items() for bar, _ in pieces],
                    links=[*cap.frame.links, *cap.contact_links()],
                    sections={name: member['section'] for name, member in first['members'].items()})
    (output / 'geometry.json').write_text(json.dumps(geometry, indent=2, allow_nan=False) + '\n')

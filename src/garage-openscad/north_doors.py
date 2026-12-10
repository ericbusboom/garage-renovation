"""North door geometry shared by the accepted assembly and the perimeter trial."""
from collections import defaultdict

import completion


LOWER_DOOR_HALF_SEAM = 0.0625
REMOVED_POST = 'N-M2'


def align(frame, bearing_axis):
    """Match the loft leaf to the west ground leaf and clear both openings."""
    west_x, y, _ = frame.xyz('N1.base')
    east_x = frame.xyz('N2.base')[0]
    lower = bearing_axis(frame, 'B-N', (west_x, y))
    upper = bearing_axis(frame, 'R-W4', (west_x, y))
    west_foot = completion._split(frame, 'B-N', lower, 'N1.floor')
    west_head = completion._split(frame, 'R-W4', upper, 'N1.roof')
    upper_right = (west_x + east_x) / 2 - LOWER_DOOR_HALF_SEAM
    upper_jamb = upper_right + frame.section_of['N-M'].b / 2
    east_foot = completion._split(frame, 'B-N', (upper_jamb, y, lower[2]), 'N-M.door.foot')
    east_head = completion._split(frame, 'R-W4', (upper_jamb, y, upper[2]), 'N-M.door.head')
    brace_head = max((node for member, *ends in frame.segments if member == 'BR-NU-1' for node in ends),
                     key=lambda node: frame.xyz(node)[2])

    replaced = {'N1', REMOVED_POST, 'N-M', 'BR-NU-1'}
    frame.segments = [(m, i, j) for m, i, j in frame.segments if m not in replaced]
    frame.members.pop(REMOVED_POST)
    frame.section_of.pop(REMOVED_POST)
    for member, nodes in (
        ('N1', ['N1.base', west_foot, west_head]),
        ('N-M', [east_foot, east_head]),
        ('BR-NU-1', [east_foot, brace_head]),
    ):
        frame.members[member]['nodes'] = nodes
        frame.segments.extend((member, start, end) for start, end in zip(nodes, nodes[1:]))
    for member in replaced:
        frame.unbraced_length_overrides.pop(member, None)
    frame.unbraced_length_overrides['N1'] = max(lower[2], upper[2] - lower[2])

    incidence = defaultdict(set)
    for member, start, end in frame.segments:
        incidence[start].add(member)
        incidence[end].add(member)
    frame.nodes = {node: dict(frame.nodes[node], members=sorted(members))
                   for node, members in incidence.items()}
    frame.links = [(start, end, reason) for start, end, reason in frame.links
                   if start in frame.nodes and end in frame.nodes]
    frame.pinned_ends = [(member, node) for member, node in frame.pinned_ends
                         if member in incidence.get(node, ())]

    lower_left = west_x + frame.section_of['N1'].b / 2
    lower_right = east_x - frame.section_of['N2'].b / 2
    return dict(lower_left_in=lower_left, lower_right_in=lower_right,
                lower_half_seam_in=LOWER_DOOR_HALF_SEAM,
                n1_axis_in=west_x, upper_left_in=lower_left, upper_right_in=upper_right,
                upper_jamb_axis_in=upper_jamb, roof_axis_in=upper[2], lower_head_axis_in=lower[2])


def wall_dimensions(doors):
    return [doors[key] for key in ('lower_left_in', 'lower_right_in', 'lower_half_seam_in')]


def raise_northwest_brace(frame):
    """Translate BR-N-2 one story and connect it to the existing upper posts."""
    member = 'BR-N-2'
    east_base, west_loft = frame.members[member]['nodes']
    east_loft = frame.members['N1']['nodes'][1]
    rise = frame.xyz(east_loft)[2] - frame.xyz(east_base)[2]
    x, y, z = frame.xyz(west_loft)
    west_upper = completion._split(frame, 'W4', (x, y, z + rise), 'BR-N-2 upper W4 joint')

    # Retain the old crossing station as a mesh node on BR-N-1 and remove
    # the relocated brace's former release at that station.
    frame.segments = [(m, a, b) for m, a, b in frame.segments if m != member]
    frame.segments.append((member, east_loft, west_upper))
    frame.members[member].update(nodes=[east_loft, west_upper],
                                 note='Upper northwest bay, falling east; translated one story')
    frame.pinned_ends = [(m, node) for m, node in frame.pinned_ends if m != member]

"""One gravity post in the retained west wall. Project coordinates in inches."""
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BASE = ROOT / 'viz/20261210.05-accepted-utility-layout'
sys.path[:0] = [str(ROOT / 'src/garage-openscad'), str(HERE.parent / '20261211.01-joint-review')]
from solve_review import accepted_crane, roof_fascia
import sections
import existing

NAME = 'West wall post'
BASE_NODE, HEAD, JOINT = 'West post.base', 'West post.bearing', '@3.75,128'
NOMINAL = .25
SECTION = sections.hss_square(4, NOMINAL)  # trial envelope, no section selected for construction
SOURCE = json.loads((BASE / 'geometry.json').read_text())
BWI, CROSS = (SOURCE['members'][name] for name in ('BWI', 'B-1A'))
X, Y, Z = (SOURCE['nodes'][JOINT][axis] for axis in 'xyz')
BEARING = Z - BWI['depth']/2
WINDOWS = existing.openings('west')
assert BWI['start'][0] == X == existing.THICK['west']/2 == BWI['end'][0]
assert CROSS['start'][1] == Y == CROSS['end'][1]
assert BEARING == CROSS['start'][2]-CROSS['depth']/2 == 106.5
assert WINDOWS[0][1] < Y-SECTION.d/2 < Y+SECTION.d/2 < WINDOWS[1][0]
assert 0 < X-SECTION.b/2 < X+SECTION.b/2 < existing.THICK['west']
LINK = (HEAD, JOINT, 'West post bearing to loft beam axes')
SEGMENT = (NAME, BASE_NODE, HEAD)


def nodes():
    return {n: dict(x=X, y=Y, z=z, support=n == BASE_NODE, free_end=False, members=[NAME])
            for n, z in [(BASE_NODE, 0.), (HEAD, BEARING)]}


def add_to_frame(frame):
    """Stop the analytical column at the underside and link to the axis once."""
    assert frame.xyz(JOINT) == (X, Y, Z) and NAME not in frame.members
    assert not set(nodes()).intersection(frame.nodes)
    frame.nodes.update(nodes())
    frame.segments.append(SEGMENT)
    frame.links.append(LINK)
    frame.members[NAME] = dict(nodes=[BASE_NODE, HEAD], group='Columns', material='steel')
    frame.section_of[NAME] = SECTION
    frame.pinned_ends.append((NAME, HEAD))
    frame.version += '-west-post'

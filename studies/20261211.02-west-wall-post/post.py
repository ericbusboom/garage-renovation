"""Single gravity post on BWI. Project coordinates in inches."""
from dataclasses import dataclass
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
BASE_NODE, HEAD = 'West post.base', 'West post.bearing'
NOMINAL = .25
SECTION = sections.hss_square(4, NOMINAL)  # trial envelope, no section selected for construction
SOURCE = json.loads((BASE / 'geometry.json').read_text())
BWI = SOURCE['members']['BWI']
X, _, Z = BWI['start']
BEARING = Z - BWI['depth']/2
WINDOWS = existing.openings('west')
WALL_END = SOURCE['members']['W3']['start'][1]
SEGMENT = (NAME, BASE_NODE, HEAD)
assert X == existing.THICK['west']/2 == BWI['end'][0]
assert 0 < X-SECTION.b/2 < X+SECTION.b/2 < existing.THICK['west']


@dataclass(frozen=True)
class Site:
    station: str
    beam: str
    joint: str
    study: Path
    suffix: str

    @property
    def y(self):
        return SOURCE['nodes'][self.joint]['y']

    @property
    def link(self):
        return (HEAD, self.joint, 'West post bearing to loft beam axes')

    def nodes(self):
        return {n: dict(x=X, y=self.y, z=z, support=n == BASE_NODE, free_end=False, members=[NAME])
                for n, z in [(BASE_NODE, 0.), (HEAD, BEARING)]}

    def __post_init__(self):
        cross = SOURCE['members'][self.beam]
        n = SOURCE['nodes'][self.joint]
        assert (n['x'], n['z']) == (X, Z) and set(n['members']) == {self.beam, 'BWI'}
        assert cross['start'][1] == self.y == cross['end'][1]
        assert BEARING == cross['start'][2]-cross['depth']/2 == 106.5
        for a, b, *_ in WINDOWS:
            assert self.y-SECTION.d/2 > b or self.y+SECTION.d/2 < a


B1A = Site('J078', 'B-1A', '@3.75,128', HERE, '-west-post')
B2 = Site('J097', 'B-2', '@3.75,185', HERE.parent/'20261211.03-b2-post', '-b2-post')
assert WALL_END == B2.y and B2.y - B1A.y == 57


def add_to_frame(frame, site=B1A):
    """Stop the analytical column at the underside and link to the axis once."""
    assert frame.xyz(site.joint) == (X, site.y, Z) and NAME not in frame.members
    assert not set(site.nodes()).intersection(frame.nodes)
    frame.nodes.update(site.nodes())
    frame.segments.append(SEGMENT)
    frame.links.append(site.link)
    frame.members[NAME] = dict(nodes=[BASE_NODE, HEAD], group='Columns', material='steel')
    frame.section_of[NAME] = SECTION
    frame.pinned_ends.append((NAME, HEAD))
    frame.version += site.suffix

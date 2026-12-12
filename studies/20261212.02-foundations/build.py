"""Reduce matched frame-support reaction vectors to a foundation planning exhibit."""
import csv
import json
import math
import re
import subprocess
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
VIZ = HERE.parents[1] / 'viz'
SOURCE = VIZ / '20261211.12-buildability'
OUT = VIZ / '20261212.01-accepted-w12'
CASES = {
    'primary': {f'{state}-{deck}-review' for state in ('deployed', 'stowed') for deck in (5, 20)},
    'sensitivity': {'deployed-20-reduced'},
}
NOTES = {
    'W4': 'Two braces meet here. Study shared resistance along both walls with W3 and N1. Verify uplift, sliding and overturning together, especially near the property lines.',
    'W3': 'Check the west brace return and room next to J097. Compare a combined foundation with separate bases at this wall end.',
    'J097': 'New B-2 support at the end of the retained wall. Verify the old footing, window and temporary support. Compare engineered embedment with an accessible plate. No depth has been chosen.',
    'N1': 'Check the north return from W4. Survey the wall edge, old concrete and door clearances before choosing the footprint.',
    'N2': 'Continuous post to grade. Coordinate bearing and differential settlement with E-N2 just to the east. S3 starts at the loft, so it has no separate footing here.',
    'E-N2': 'Check the edge offset and whether this base and N2 should share concrete. Verify the door opening and adjacent excavation limits.',
    'E-S2': 'South brace end. Check paired action with S1, uplift anchorage and shear transfer at the outside corner.',
    'E-S3': 'Shed diagonal lands here. Check high bearing demand, diagonal force, wall edge and utilities. This is a different post from S3 over the loft.',
    'S1': 'South brace end. Evaluate a tie to E-S2 and clearances to the shed hinge, threshold and services.',
    'SW0': 'Survey both boundary offsets and retained concrete. Check bearing eccentricity and access at this corner.',
    'DOOR-W': 'Keep the opening, threshold and door travel clear. Check nearby hinge base, anchor edges and floor transitions.',
    'Hinge': 'Check the hinge sweep, door threshold and equipment routes. Coordinate excavation with DOOR-W and S1.',
}


def vector(row):
    # Source vectors act on the steel. Reverse all three for loads on concrete.
    east, north, up = (-float(row[k]) for k in ('east', 'north', 'up'))
    assert all(math.isfinite(x) for x in (east, north, up))
    return dict(run=row['run'], combo=row['combo'], east_lb=east, north_lb=north,
                up_lb=up, horizontal_lb=round(math.hypot(east, north), 3))


def screen(rows):
    gravity = [v for v in rows if v['combo'].split()[0] in ('S1', 'S2', 'S3', 'S4')]
    strength = [v for v in rows if v['combo'].startswith('C')]
    assert len(gravity)*17 == len(rows) and len(strength)*68 == 59*len(rows)
    return {
        'gravity': min(gravity, key=lambda v: v['up_lb']),
        'compression': min(strength, key=lambda v: v['up_lb']),
        'uplift': max(strength, key=lambda v: v['up_lb']),
        'horizontal': max(strength, key=lambda v: v['horizontal_lb'])
    }


def magnitude(metric, v):
    if metric == 'horizontal':
        return v['horizontal_lb']
    return max(0, v['up_lb'] if metric == 'uplift' else -v['up_lb'])


def build():
    g = json.loads((OUT / 'geometry.json').read_text())
    assert g['selection']['source'] == SOURCE.name and g['selection']['option'] == 'clearance'
    assert g['west_post']['embedment_in'] is None
    stations = g['support_locations']
    assert set(stations) == NOTES.keys() and len(set(stations.values())) == 12
    events = defaultdict(dict)
    with (SOURCE / 'clearance-supports.csv').open() as f:
        for row in csv.DictReader(f):
            event = events[row['run'], row['combo']]
            assert row['node'] not in event
            event[row['node']] = vector(row)
    assert {r for r, c in events} == set.union(*CASES.values())
    assert len({c for r, c in events}) == 68 and len(events) == 340
    assert all(set(e) == set(stations.values()) for e in events.values())

    def xy(station):
        node = g['nodes'][stations[station]]
        assert node['support'] and node['z'] == 0
        return [node['x'], node['y']]

    posts = {}
    for label, name in stations.items():
        members = g['nodes'][name]['members']
        post, = [m for m in members if not m.startswith(('BR-', 'East shed'))]
        near = min((math.dist(xy(label), xy(i)), i) for i in stations if i != label)
        posts[label] = dict(node=name, post=post, section=g['sections'][post], xy=xy(label),
                            near=near[1], distance=round(near[0], 2), note=NOTES[label],
                            members=members)
    export = []
    for basis, runs in CASES.items():
        for label, name in stations.items():
            peaks = screen([e[name] for (r, c), e in events.items() if r in runs])
            posts[label][basis] = peaks
            for metric, v in peaks.items():
                export.append(dict(basis=basis, station=label, node=name, x_in=xy(label)[0],
                                   y_in=xy(label)[1], metric=metric,
                                   demand_lb=magnitude(metric, v), **v))
        worst = posts['W4'][basis]['uplift']
        for label, name in stations.items():
            posts[label][basis]['event'] = events[worst['run'], worst['combo']][name]
        assert max(p[basis]['uplift']['up_lb'] for p in posts.values()) == worst['up_lb']
        print(basis, 'W4 uplift case', worst, 'maximum horizontal', posts['W4'][basis]['horizontal'])
    ref = json.loads((SOURCE / 'results.json').read_text())['comparison']['clearance']
    assert posts['W4']['primary']['uplift']['up_lb'] == ref['W4']
    assert posts['W4']['sensitivity']['uplift']['up_lb'] == 35458.779
    assert posts['J097']['primary']['gravity']['up_lb'] == -19416.259
    assert posts['W3']['primary']['event']['up_lb'] == -14901.169
    assert posts['J097']['distance'] == 37.75 and posts['N2']['distance'] == 36
    assert len(export) == 96
    with (OUT / 'foundation-loads.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(export[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(export)
    page = (HERE / 'plan.html').read_text()
    assert page.count('__POSTS__') == page.count('__SECTIONS__') == 1
    sections = (HERE / 'post-sections.html').read_text()
    assert sections.count('<svg ') == 2
    page = page.replace('__SECTIONS__', sections)
    page = page.replace('__POSTS__', json.dumps(posts, ensure_ascii=False, allow_nan=False))
    subprocess.run(['node', '--check'], text=True, input=re.search('<script>(.*?)</script>', page, re.S)[1], check=True)
    (OUT / 'footings.html').write_text(page)
    print('Validated 4,080 reaction rows, 340 concurrent cases, 96 controlling vectors.')


if __name__ == '__main__':
    build()

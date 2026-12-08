"""Roof-only axial load-path sketch for four hip trusses and a short ridge."""
from io import StringIO
import json
from pathlib import Path
import re
import sys

import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'src' / 'structural-analysis-v6'))

import lean_to_rafters
import loads

CORNER_POSTS = {'SW': 'W2.top', 'SE': '@211.5,71,228.75', 'NE': 'N2.top', 'NW': 'W4.top'}
HIP_PAIRS = [('SW', 'RW'), ('NW', 'RW'), ('SE', 'RE'), ('NE', 'RE')]
ROOF_FACES = [('SW', 'SE', 'RE'), ('SW', 'RE', 'RW'), ('SE', 'NE', 'RE'),
              ('NE', 'NW', 'RW'), ('NE', 'RW', 'RE'), ('NW', 'SW', 'RW')]


def scad_dimensions(filename, names):
    source = (ROOT / 'src' / 'garage-openscad' / filename).read_text()
    return [float(re.search(rf'^{name}\s*=\s*([\d.]+);', source, re.MULTILINE)[1]) for name in names]


def geometry():
    frame, _, _ = lean_to_rafters.build()
    corners = {key: np.array(frame.xyz(node)) for key, node in CORNER_POSTS.items()}
    sw, ne = corners['SW'], corners['NE']
    width, length = (ne - sw)[:2]
    rise, fascia, eave, skin = scad_dimensions('roofs.scad', ('hip_rise', 'fascia_depth', 'soffit_overhang', 'fascia_thickness'))
    post_half, = scad_dimensions('walls.scad', ('post_half',))
    bearing_z = sw[2]
    overhang = eave + skin + post_half
    # The accepted cap is wider east–west. Its equal-pitch hips leave a short E–W ridge.
    assert width > length
    roof_seat = max(roof_beam_top(frame, name) for name in ('R-W3', 'R-W4', 'E.top', 'W.top'))
    ridge_z = roof_seat + fascia + rise
    corner_top_z = roof_seat + fascia + rise * overhang / (length / 2 + overhang)
    nodes = corners | {tag: np.array([x, (sw[1] + ne[1]) / 2, bearing_z])
                       for tag, x in [('RW', sw[0] + length / 2), ('RE', ne[0] - length / 2)]}
    nodes |= {tag + '+': np.array([p[0], p[1], ridge_z if tag.startswith('R') else corner_top_z])
              for tag, p in nodes.items()}
    roof_area = (width + 2 * overhang) * (length + 2 * overhang) / 144
    return nodes, roof_area, rise


def roof_beam_top(frame, name):
    segment = next((i, j) for m, i, j in frame.segments if m == name)
    return frame.xyz(segment[0])[2] + frame.section_of[name].d / 2


def roof_bars():
    face_edges = {tuple(sorted([a + '+', b + '+'])) for face in ROOF_FACES
                  for a, b in zip(face, (*face[1:], face[0]))}
    corners = tuple(CORNER_POSTS)
    around = list(zip(corners, (*corners[1:], corners[0])))
    return sorted(face_edges) + HIP_PAIRS + around + [('RW', 'RE'), ('RW', 'RE+'),
                                                       ('SW', 'NE'), ('SE', 'NW')] + [
        (name, name + '+') for name in (*CORNER_POSTS, 'RW', 'RE')
    ] + [(corner, ridge + '+') for corner, ridge in HIP_PAIRS]


def solve(nodes, bars, area, lock_corners, member_areas=None):
    ids = {name: i for i, name in enumerate(nodes)}
    stiffness = np.zeros((len(nodes) * 3, len(nodes) * 3))
    loads_nodal = np.zeros(len(nodes) * 3)
    vectors = []
    # Common illustrative EA avoids assigning buildable sections to the unverified bars.
    modulus = 29_000_000  # psi
    for index, (a, b) in enumerate(bars):
        ea = modulus * (member_areas[index] if member_areas is not None else 1)
        delta = nodes[b] - nodes[a]
        length = np.linalg.norm(delta)
        direction = delta / length
        dofs = np.r_[3 * ids[a]:3 * ids[a]+3, 3 * ids[b]:3 * ids[b]+3]
        action = np.r_[-direction, direction]
        stiffness[np.ix_(dofs, dofs)] += ea / length * np.outer(action, action)
        vectors.append((ea / length, action, dofs))
    areas = []
    for face in ROOF_FACES:
        a, b, c = (nodes[name + '+'] for name in face)
        areas.append(abs(np.cross(b-a, c-a)[2]) / 2)
    pressure = 1.2 * loads.DEAD['upper_roof'] + 1.6 * loads.ROOF_LIVE
    for face, triangle_area in zip(ROOF_FACES, areas):
        for name in face:
            loads_nodal[3 * ids[name + '+']+2] -= pressure * area * triangle_area / sum(areas) / 3
    pinned = [3 * ids[name]+2 for name in CORNER_POSTS]
    if lock_corners:
        pinned += [3 * ids[name]+k for name in CORNER_POSTS for k in (0, 1)]
    else:
        # Keep the tied roof from translating and rotating as a rigid body while
        # allowing the corners to spread and load the perimeter ties in tension.
        pinned += [3 * ids['SW'], 3 * ids['SW']+1, 3 * ids['SE']+1]
    free = sorted(set(range(len(loads_nodal))) - set(pinned))
    reduced = stiffness[np.ix_(free, free)]
    if np.linalg.matrix_rank(reduced) != len(free):
        raise ValueError('The roof concept has a mechanism with the specified ties and bearing restraints')
    d = np.zeros(len(loads_nodal))
    d[free] = np.linalg.solve(reduced, loads_nodal[free])
    reactions = (stiffness @ d - loads_nodal).reshape(-1, 3)
    assert np.allclose(reactions.sum(axis=0), [0, 0, pressure * area])
    return dict(projected_area_sf=round(area, 1), dead_psf=loads.DEAD['upper_roof'], live_psf=loads.ROOF_LIVE,
                gravity_lb=round(pressure * area), corner_reactions_lb={n: np.round(reactions[i], 1).tolist()
                    for n, i in ids.items() if n in CORNER_POSTS},
                bar_axial_lb={f'{a}–{b}': round(float(k * (v @ d[i])), 1)
                              for (a,b), (k,v,i) in zip(bars,vectors)})


def draw(nodes, result, rise):
    plt.rcParams['svg.fonttype'] = 'none'
    plt.rcParams['svg.hashsalt'] = 'garage-hip-roof-concept'
    fig, (plan, section) = plt.subplots(1, 2, figsize=(11, 4), layout='constrained')
    fig.suptitle('Hip-cap framing concept · four corner bearings', fontsize=15, fontweight='bold')
    corners = [nodes[n] / 12 for n in (*CORNER_POSTS, 'SW')]
    plan.plot(*np.array(corners).T[:2], color='#718096', linewidth=1.3)
    for edges, label, color, line, width in (
        (HIP_PAIRS + [('RW', 'RE')], 'Hips and ridge', '#256783', '-', 2.5),
        ([('SW', 'RE'), ('NE', 'RW')], 'Roof-plane braces', '#718096', '--', 1),
        ([('SW', 'NE'), ('SE', 'NW')], 'Lower diagonals', '#a96c39', ':', 1),
    ):
        for index, (a, b) in enumerate(edges):
            plan.plot(*np.array([nodes[a]/12, nodes[b]/12]).T[:2], color=color,
                      linewidth=width, linestyle=line, label=label if index == 0 else None)
    for tag, name in zip(CORNER_POSTS, ('W2', 'E.clerestory', 'N2', 'W4')):
        p = nodes[tag] / 12
        vertical = result['corner_reactions_lb'][tag][2]/1000
        plan.scatter(*p[:2], color='#98382b', zorder=4)
        plan.annotate(f'{name}\n{vertical:.1f} kip', p[:2], xytext=(0, 7 if tag.startswith('N') else -8),
                      textcoords='offset points', ha='center', va='bottom' if tag.startswith('N') else 'top')
    plan.text(*(nodes['RW'][:2]/12 + [.45, .65]), 'Short ridge', color='#256783')
    plan.set(title='Plan · hips and lateral ties', xlabel='East (ft)', ylabel='North (ft)',
             xlim=(-5.5, 21), ylim=(1.5, 26), aspect='equal')
    corner, ridge = nodes['SW'], nodes['RW']
    run = np.linalg.norm(ridge[:2]-corner[:2])/12
    z0, z1 = nodes['SW+'][2]-corner[2], nodes['RW+'][2]-corner[2]
    section.plot([0, run], [z0, z1], color='#256783', linewidth=2.5)
    section.plot([0, run], [0, 0], color='#256783', linewidth=2.5)
    section.plot([0, 0, run, run], [z0, 0, z1, 0], color='#718096', linewidth=1.2)
    section.text(run*.5, z1*.9, 'Top chord follows hip', color='#256783', ha='center')
    section.text(run*.55, -2, 'Bottom chord at bearing level', color='#256783', ha='center', va='top')
    section.set(title=f'One hip · {run:.1f} ft run, {rise:g} in. cap rise', xlabel='Along hip (ft)',
                ylabel='Above bearing (in.)', xlim=(-.6, run+.7), ylim=(-7, z1+5))
    plan.legend(loc='upper center', bbox_to_anchor=(.5, -.16), frameon=False, fontsize=7, ncols=3)
    for ax in (plan, section):
        ax.spines[['top', 'right']].set_visible(False)
    svg = StringIO()
    fig.savefig(svg, format='svg', metadata={'Date': None})
    (HERE / 'hip-roof-concept.svg').write_text('\n'.join(line.rstrip() for line in svg.getvalue().splitlines()) + '\n')
    return fig


if __name__ == '__main__':
    nodes, area, rise = geometry()
    bars = roof_bars()
    locked = solve(nodes, bars, area, lock_corners=True)
    tied = solve(nodes, bars, area, lock_corners=False)
    data = dict(horizontal_bearings_restrained=locked, tied_roof=tied)
    (HERE / 'gravity-reactions.json').write_text(json.dumps(data, indent=2) + '\n')
    draw(nodes, tied, rise)
    print('Tied roof reactions:', tied['corner_reactions_lb'])

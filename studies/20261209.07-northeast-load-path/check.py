"""Refine the northeast return of corner-frame variant 04."""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
import json
import math
from pathlib import Path
import sys
import warnings

from scipy.sparse.linalg import MatrixRankWarning

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.with_name('20261209.06-corner-frame-variants')
sys.path.insert(0, str(PREVIOUS))
import run as corners

roof = corners.roof
OPENSCAD = '/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD'
COLLECTOR = 'NE loft collector'
LOCAL = ('BE.upper', 'E.W3', 'N2', 'E-N2', 'E.top', 'B-2', 'B-N', 'BE', COLLECTOR)
# Atlas ASTM A500 rectangular HSS, inches and pounds. Strong-axis data first.
ATLAS = {
    '5/16': (.3125, 5.26, 24.8, 13.2, 10.3, 7.75, 8.27, 6.60, 2.17, 1.58, 28.4, 19.08),
    '3/8': (.375, 6.18, 28.3, 14.9, 11.9, 8.94, 9.43, 7.45, 2.14, 1.55, 32.8, 22.37),
    '1/2': (.5, 7.88, 34., 17.8, 14.6, 11., 11.3, 8.90, 2.08, 1.50, 40.3, 28.43),
}
CASES = {'04': (None, False), 'tube-only': ('3/8', False), 'thin-tube-and-collector': ('5/16', True),
         'tube-and-collector': ('3/8', True), 'heavy-tube-and-collector': ('1/2', True)}


def rail_section(wall):
    t, A, Iz, Iy, Zz, Zy, Sz, Sy, rz, ry, J, weight = ATLAS[wall]
    section = roof.frame.sections.hss_rect(4, 6, t, f'HSS6X4X{wall}')
    return replace(section, A=A, Iz=Iz, Iy=Iy, Zz=Zz, Zy=Zy, Sz=Sz, Sy=Sy, rz=rz, ry=ry, J=J, weight=weight)


def fit_lean_to(cap, section):
    f = cap.frame
    old = f.section_of['BE.upper']
    f.section_of['BE.upper'] = section
    f.members['BE.upper'].update(section_reference=section.name, width=section.b, depth=section.d)
    # The 12 bevel-cut rafter tops were fit to the top outside corner of the old beam.
    # Keep top elevations and the low beam corner, allowing the 0.03 in. width shift.
    high_nodes = {n for m, i, j in f.segments if m == 'BE.upper' for n in (i, j)}
    for n in high_nodes:
        f.nodes[n]['z'] -= (section.d - old.d) / 2
    for index in range(1, 13):
        name = f'LT.R{index:02d}'
        cut = cap.cuts[name]
        high, low, *_ = cut['polygon']
        hx, ht = high[0] + (section.b - old.b) / 2, high[1]
        lx, lt = low
        run = lx - hx
        rise = ht - lt
        slope = rise / run
        depth = 2 * math.sqrt(1 + slope**2)
        new_ends = ((hx, ht-depth/2), (lx-depth/(2*slope), lt))
        hn, ln = (f'LT.rafter.{index}.{side}' for side in ('high','low'))
        old_high, old_low = f.xyz(hn), f.xyz(ln)
        nodes = {n for m, i, j in f.segments if m == name for n in (i,j)}
        for n in nodes:
            x, _, _ = f.xyz(n)
            t = (x-old_high[0]) / (old_low[0]-old_high[0])
            f.nodes[n]['x'], f.nodes[n]['z'] = (a + t*(b-a) for a,b in zip(*new_ends))
        length = math.hypot(run, rise)
        cut.update(polygon=[(hx,ht),(lx,lt),(lx-depth/slope,lt),(hx,ht-depth)],
                   top_length=length, angle_deg=math.degrees(math.atan(slope)), top_run=run)
        f.members[name]['canopy_area_factor'] = length / f.member_length(name)
        f.unbraced_length_overrides[name] = length


def make(openscad, name):
    spec = corners.specs()['04-ne-moment']
    cap, layout, doors = corners.make_frame(openscad,spec)
    section, collector = CASES[name]
    if section:
        fit_lean_to(cap,rail_section(section))
    if collector:
        corners.steel_member(cap.frame,COLLECTOR,'@211.5,185','@211.5,268','HSS4X4X1/4',4,4,'Bracing')
    return cap, layout, doors, spec


def short_results(data):
    return {n: {k: data['members'][n][k] for k in ('section','dcr','mode','combo','length','P','My','Mz','V')}
            for n in LOCAL if n in data['members']}


def end_actions(model, index):
    ends = {'BE.small@185.0','BE.small@268.0','@211.5,185','@211.5,268','EF@268'}
    combos = [c for c in model.load_combos if c.startswith('C')]
    actions = {}
    for m in LOCAL:
        for e in index.get(m, []):
            part = model.members[e]
            for node, x in ((part.i_node,0.), (part.j_node,part.L())):
                if node.name not in ends:
                    continue
                key = f'{e} at {node.name}'
                actions[key] = dict(axial_kip=max(abs(part.axial(x,c)) for c in combos)/1000,
                                    shear_kip=max(math.hypot(part.shear('Fy',x,c),part.shear('Fz',x,c)) for c in combos)/1000,
                                    moment_kip_ft=max(math.hypot(part.moment('My',x,c),part.moment('Mz',x,c)) for c in combos)/12000,
                                    torsion_kip_ft=max(abs(part.torque(x,c)) for c in combos)/12000)
    return actions


def solve(job):
    name, second, openscad, out = job
    cap, _, _, spec = make(openscad,name)
    audit = {}

    def apply(builder):
        audit.update(corners.configure(builder,cap,spec))
        if audit['scaled_low_mode'] < 1e-10:
            raise ValueError('Near-zero fundamental stiffness mode')
        apply.builder = builder

    suffix = 'pdelta' if second else 'linear'
    path = out / f'{name}-{suffix}'
    try:
        with warnings.catch_warnings():
            warnings.simplefilter('error',MatrixRankWarning)
            data=roof.run(cap,20_000,second_order=second,configure=apply,exposure=roof.ACCEPTED_WIND_EXPOSURE)
        b=apply.builder
        result = corners.metrics(data,b.model)
        balance = corners.force_balance(data,b.model)
        pin = corners.interface_actions(b.model)
        assert ['BW#3','@-34,185','field splice'] in [list(row) for row in audit['released_ends']]
        assert ['BW#4','@-34,185'] in [list(row) for row in audit['selected_terminal_moment_ends']]
        result.update(force_balance=balance, verified=bool(max(v['residual_lb'] for v in balance.values()) <= 2.),
                      member_screen=short_results(data), actions=end_actions(b.model,b.index), w3=pin,
                      ne_bases={n:data['reactions'][n] for n in ('N2.base','EF@268.base')},
                      stiffness_mode=audit['scaled_low_mode'])
        corners.write_json(path.with_suffix('.analysis.json'),data)
    except (ValueError, MatrixRankWarning) as error:
        result=dict(solved=False,verified=False,message=str(error))
    corners.write_json(path.with_suffix('.json'),result)
    print(name,suffix,result.get('message',''),[(n,round(row['dcr'],3)) for n,row in result.get('member_screen',{}).items()],
          result.get('retained_member'),result.get('retained_ratio'),result.get('roof_ratio'),flush=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path)
    parser.add_argument('--case',choices=list(CASES),action='append')
    parser.add_argument('--openscad',default=OPENSCAD)
    args=parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    cases=args.case or CASES
    with ProcessPoolExecutor(max_workers=4) as pool:
        list(pool.map(solve, [(case, order, args.openscad,args.output) for case in cases for order in (False,True)]))


if __name__=='__main__':
    main()

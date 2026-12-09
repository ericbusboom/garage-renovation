"""Compare two- and three-frame perimeter trials with the accepted decked garage."""
import argparse
from collections import defaultdict
import json
from pathlib import Path
import shutil
import sys
import warnings

import numpy as np
from scipy.sparse.linalg import MatrixRankWarning

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'src' / 'garage-openscad'))
import coupled_roof as roof
from coupled_roof import completion, frame
from Pynite import Analysis

NORTHWEST = {'N1', 'W4', 'W3'}
SOUTHEAST = {'E-S3', 'E-S2', 'S1'}
NORTHEAST = {'E-N2', 'N2', 'E.W3'}
TWO_FRAME_RAILS = {'BW', 'W.top', 'B-N', 'R-W4', 'BE', 'B-SO'}
THIRD_RAILS = {'B-N', 'R-W4', 'E.top', 'BE', 'BE.upper', 'B-2'}
REMOVED = {'N-M2'}
VERSION = 'perimeter-moment-frames-20261209'
LOWER_DOOR_HALF_SEAM = 0.0625


def rebuild_north(cap, third):
    f = cap.frame
    f.version = VERSION
    old_x, y, _ = f.xyz('N1.base')
    east_x = f.xyz('N2.base')[0]
    lower = roof.bearing_axis(f, 'B-N', (old_x, y))
    upper = roof.bearing_axis(f, 'R-W4', (old_x, y))
    low = completion._split(f, 'B-N', lower, 'N1.floor')
    high = completion._split(f, 'R-W4', upper, 'N1.roof')
    f.segments = [(m,i,j) for m,i,j in f.segments if m != 'N1']
    f.segments.extend([('N1','N1.base',low), ('N1',low,high)])
    f.members['N1']['nodes'] = ['N1.base', low, high]
    f.unbraced_length_overrides['N1'] = max(lower[2], upper[2]-lower[2])
    for m in REMOVED:
        f.members.pop(m)
        f.section_of.pop(m)
    upper_right = (old_x + east_x)/2 - LOWER_DOOR_HALF_SEAM
    upper_jamb = upper_right + f.section_of['N-M'].b/2
    jamb_foot = completion._split(f, 'B-N', (upper_jamb, y, lower[2]), 'N-M.door.foot')
    jamb_head = completion._split(f, 'R-W4', (upper_jamb, y, upper[2]), 'N-M.door.head')
    brace_head = max((n for m, i, j in f.segments if m == 'BR-NU-1' for n in (i, j)),
                     key=lambda n: f.xyz(n)[2])
    reworked = REMOVED | {'N-M', 'BR-NU-1'}
    f.segments = [(m, i, j) for m, i, j in f.segments if m not in reworked]
    for member, start, end in (
        ('N-M', jamb_foot, jamb_head),
        ('BR-NU-1', jamb_foot, brace_head),
    ):
        f.segments.append((member, start, end))
        f.members[member]['nodes'] = [start, end]
        f.unbraced_length_overrides.pop(member, None)
    if third:
        # East return and narrow outboard north bay. Both stay clear of the door.
        for name, a, b in (
            ('NE east brace', '@211.5,185', 'N2.top'),
            ('NE outboard north brace', 'EF@268.base', '@211.5,268'),
        ):
            completion._add_member(f, name, a, b, 'HSS3X3X3/16', 3, 3, 'Bracing')
    used = {n for _,i,j in f.segments for n in (i,j)}
    incidence = defaultdict(set)
    for m,i,j in f.segments:
        incidence[i].add(m)
        incidence[j].add(m)
    f.nodes = {n: dict(f.nodes[n], members=sorted(incidence[n])) for n in used}
    f.links = [(i,j,reason) for i,j,reason in f.links if i in used and j in used]
    f.pinned_ends = [(m,n) for m,n in f.pinned_ends if m in f.members and n in used]
    lower_left = old_x + f.section_of['N1'].b/2
    lower_right = east_x - f.section_of['N2'].b/2
    return dict(lower_left_in=lower_left, lower_right_in=lower_right,
                lower_half_seam_in=LOWER_DOOR_HALF_SEAM,
                n1_axis_in=old_x, upper_left_in=lower_left, upper_right_in=upper_right,
                upper_jamb_axis_in=upper_jamb,
                roof_axis_in=upper[2], lower_head_axis_in=lower[2])


def endpoints(model, elements):
    return model.members[elements[0]].i_node.name, model.members[elements[-1]].j_node.name


def pin_terminals(model, elements, pin):
    start, end = pin
    if not (start or end):
        for e in {elements[0],elements[-1]}:
            model.def_releases(e)
        return
    first, last = elements[0], elements[-1]
    # One torsion release at most. A through-member retains its own bending continuity.
    if first == last:
        model.def_releases(first, Ryi=start, Rzi=start, Ryj=end, Rzj=end, Rxj=end)
    else:
        model.def_releases(first, Ryi=start, Rzi=start)
        model.def_releases(last, Ryj=end, Rzj=end, Rxj=end)


def configure(builder, cap, third, *, release_cap):
    f, model = cap.frame, builder.model
    posts = NORTHWEST | SOUTHEAST | (NORTHEAST if third else set())
    rails = TWO_FRAME_RAILS | (THIRD_RAILS if third else set())
    # Moment continuity is selected at rail/column joints on the perimeter.
    # Exterior splices and other framing ends remain simple.
    incidence = {n: set(v['members']) for n,v in f.nodes.items()}
    releases = []
    retained = []
    for m, elements in builder.index.items():
        ends = endpoints(model, elements)
        pin = tuple(not ((m in posts and incidence[n] & rails) or
                         (m in rails and incidence[n] & posts)) for n in ends)
        pin_terminals(model, elements, pin)
        releases.extend((m,n) for n,p in zip(ends,pin) if p)
        retained.extend((m,n) for n,p in zip(ends,pin) if not p)
    if release_cap:
        for m, bars in cap.segment_groups.items():
            elements = [f'{m}#{k}' for k in range(len(bars))]
            ends = endpoints(model, elements)
            pin_terminals(model, elements, (True,True))
            releases.extend((m,n) for n in ends)

    # An unused nodal rotation has no stiffness after every attached element
    # releases it. Remove only those algebraic DOFs, never physical translations.
    model.add_load_combo('Connection stiffness check', {})
    Analysis._prepare_model(model)
    k = model.Ke('Connection stiffness check', check_stability=False).tocsr()
    unused = []
    for n in model.nodes.values():
        for axis, attr in enumerate(('support_RX','support_RY','support_RZ'),3):
            if abs(k[n.ID*6+axis,n.ID*6+axis]) < 1e-9:
                setattr(n,attr,True)
                unused.append((n.name,attr[8:]))
    model.load_combos.pop('Connection stiffness check')
    return dict(released_ends=sorted(releases), frame_ends_with_moment=sorted(retained),
                inactive_rotations=unused, moment_posts=sorted(posts), moment_rails=sorted(rails),
                cap_ends_released=release_cap)


def summary(data):
    def limit(members):
        return max(members,key=lambda m:m['dcr'])
    members = list(data['members'].values())
    worst=limit(members)
    return dict(worst_member=worst['member'], max_ratio=worst['dcr'], load_case=worst['combo'],
                roof_ratio=limit([m for m in members if m['group']=='Decked cap'])['dcr'],
                retained_ratio=limit([m for m in members if m['group']!='Decked cap'])['dcr'],
                members_over_1=sum(bool(m['dcr']>1) for m in members),
                max_wind_drift_in=max(d['drift_in'] for d in data['drift'].values()),
                roof_service_in=data['peak_cap_service_vertical_in'],
                deflection_violations=data['deflection_violations'])


def write_json(path,data):
    path.write_text(json.dumps(data,indent=2,allow_nan=False)+'\n')


def write_view(openscad, output, cap, door, results, connections):
    output.mkdir(parents=True,exist_ok=True)
    rows, added = roof.display_frame(cap)
    frame_classes = {name: 'simple' for name in cap.frame.members}
    frame_classes.update({name: 'moment' for name in
                          connections['moment_posts'] + connections['moment_rails']})
    frame_classes.update({name: 'braced' for name in cap.frame.members
                          if name.startswith(('BR-', 'NE '))})
    model=output/'garage.scad'
    roof.cad.write_scad(model,cap.frame,cap.cuts,added_frame=rows,hidden_frame=cap.removed,
                        north_door=[door[k] for k in ('lower_left_in','lower_right_in','lower_half_seam_in')])
    roof.cad.export_models(openscad,model,output,cap.frame,cap.cuts,results=results['members'],
                           view_details=dict(sub='North door layout trial · clear upper opening',
                                             models=[],initialPreset='assembly',initialColor='connection',
                                             initialCamera='north'),
                           added_info=added,hidden_frame=cap.removed,classes=frame_classes)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path)
    parser.add_argument('--view',type=Path,help='Export the three-frame sensitivity viewer')
    parser.add_argument('--openscad',default=shutil.which('openscad') or '/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD')
    args=parser.parse_args()
    output=args.output.resolve()
    output.mkdir(parents=True,exist_ok=True)
    accepted=ROOT/'viz/20261207.09-accepted-decked-garage'
    baseline={order: summary(json.loads((accepted/name).read_text())) for order,name in
              (('linear','analysis.json'),('second_order','analysis-second-order.json'))}
    comparison={'accepted':baseline,'deck_stiffness_kip_per_in':20,'trials':{}}
    for third, release_cap in ((False,True),(True,True),(False,False),(True,False)):
        label=('three-frames' if third else 'two-frames') + ('-all-simple' if release_cap else '-cap-continuous')
        cap=roof.Cap(args.openscad)
        door=rebuild_north(cap,third)
        meta={}
        def apply(builder):
            meta.update(configure(builder,cap,third,release_cap=release_cap))
        for order,second_order in (('linear',False),('second_order',True)):
            print(label,order,flush=True)
            try:
                with warnings.catch_warnings():
                    warnings.simplefilter('error',MatrixRankWarning)
                    data=roof.run(cap,20_000,second_order=second_order,configure=apply)
                stats=summary(data)
            except (ValueError, np.linalg.LinAlgError) as exc:
                stats={'solved':False,'message':str(exc)}
            else:
                stats['solved']=True
                write_json(output/f'{label}-{order}.json',data)
            comparison['trials'].setdefault(label,{})[order]=stats
            print(stats,flush=True)
        comparison['trials'][label].update(door=door, connections=meta, removed=sorted(REMOVED))
        write_json(output/'comparison.json',comparison)
        if third and not release_cap and args.view and comparison['trials'][label]['linear']['solved']:
            linear = json.loads((output/f'{label}-linear.json').read_text())
            write_view(args.openscad,args.view,cap,door,linear,meta)


if __name__=='__main__':
    main()

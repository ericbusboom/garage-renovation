"""Document the selected 04 refinement and export only its 3D model."""
import argparse
import json
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import shutil
from types import SimpleNamespace

import check
import erection

corners = check.corners
roof = check.roof
SELECTED = 'tube-and-collector'
RELEASE = corners.ROOT / 'viz' / check.HERE.name
view_spec = spec_from_file_location('corner_frame_view', check.PREVIOUS / 'publish.py')
corner_view = module_from_spec(view_spec)
view_spec.loader.exec_module(corner_view)


def probe(openscad, case):
    cap, _, _, spec = check.make(openscad, case)
    f = cap.frame
    model, index = roof.frame.build(f, omit=cap.removed)
    cap.add_to(model, 20_000)
    corners.configure(SimpleNamespace(model=model, index=index), cap, spec)
    top_name = '@211.5,185,228.75'
    result = {}
    for label, axis, force in (('east', 'FX', 1000), ('north', 'FZ', -1000)):
        model.add_node_load(top_name, axis, force, case=label)
        model.add_load_combo(label, {label: 1.})
    model.analyze_linear(check_stability=True, check_statics=False)
    for label, disp, reaction, reaction_sign in (('east','DX','RxnFX',-1), ('north','DZ','RxnFZ',1)):
        reactions = {n: reaction_sign * getattr(model.nodes[n],reaction)[label]/1000 for n in f.supports}
        assert abs(sum(reactions.values())-1) < 0.001
        northeast = {n:reactions[n] for n in ('N2.base','EF@268.base')}
        result[label] = dict(displacement_in=abs(getattr(model.nodes[top_name],disp)[label]),
                             ne_base_reaction_kip=northeast,
                             all_base_reaction_kip=reactions)
        if check.COLLECTOR in index:
            p = model.members[index[check.COLLECTOR][0]]
            result[label]['collector_axial_kip'] = abs(p.axial(0,label))/1000
    if check.COLLECTOR in index:
        # Use the same isolated northeast scope as the previous study, plus the new collector.
        erection.BRACES['NE'].add(check.COLLECTOR)
        try:
            isolated = erection.isolated(model,index,f,'NE')
        finally:
            erection.BRACES['NE'].discard(check.COLLECTOR)
        audit = corners.stiffness_audit(isolated)
        result['isolated_stage'] = dict(scaled_low_mode=audit['scaled_low_mode'],
                                        dominant_mode=audit['dominant_near_zero_mode'])
    return result


def render(openscad, tmp, release, reference, updated, summary):
    cap, layout, door, spec = check.make(openscad,SELECTED)
    f = cap.frame
    cad = roof.cad
    rows, parts = roof.display_frame(cap)
    results = updated['members']
    classes = corner_view.part_roles(f,spec,False)
    splits, split_parts, replaced, split_results = corner_view.split_rail_meshes(f,cap.cuts,spec,results)
    hidden = cap.removed | replaced
    model = tmp / 'garage.scad'
    cad.write_scad(model,f,cap.cuts,added_frame=rows+splits,hidden_frame=hidden,
                   north_door=corners.north_doors.wall_dimensions(door),southeast=layout)
    collector_midpoint = tuple((a+b)/2 for a,b in zip(f.xyz('@211.5,185'),f.xyz('@211.5,268')))
    joint_rows = (
        ('BE.upper', f.xyz('LT.beam.10.high'), 'HSS 6 × 4 × ⅜ · 12 rafter seats refit'),
        ('Loft collector', collector_midpoint, 'HSS 4 × 4 × ¼ · E.W3 to N2'),
        ('N2 and B-N', f.xyz('@211.5,268'), 'Ties the upper return into the grounded north frame'),
        ('W3 / BW pin', f.xyz('@-34,185'), 'South infill bending releases retained'),
    )
    joints = [dict(label=label,point=[x*25.4 for x in xyz],release=description,
                   direction=[1., .6, .4]) for label,xyz,description in joint_rows]
    compare = [dict(member=n,before=reference['members'][n]['dcr'],after=results[n]['dcr'])
               for n in ('BE.upper','E.W3','N2','B-2')]
    local_ok = all(x['verified'] and max(m['dcr'] for m in x['member_screen'].values()) <= 1.
                   for x in (summary['linear'],summary['pdelta']))
    assert local_ok
    cad.export_models(openscad,model,tmp,f,cap.cuts,results={**results,**split_results},
                      added_info={**parts,**split_parts},classes=classes,hidden_frame=hidden,
                      south_entry=layout['door'],
                      view_details=dict(sub='Variant 04 · Northeast member screen passes · Roof screen fails',
                                        models=[],initialPreset='frame',initialColor='connection',
                                        initialCamera='iso',joints=joints,comparison=compare))
    page = tmp / 'garage-3d.html'
    html = page.read_text().replace('<th scope="col">Accepted</th>', '<th scope="col">Original 04</th>', 1)
    (release / page.name).write_text(html)
    geometry = dict(units='in',member_sections={n:f.section_of[n].name for n in check.LOCAL},
                    members={n: [[f.xyz(i), f.xyz(j)] for m,i,j in f.segments if m == n] for n in check.LOCAL},
                    north_doors=door,south_door=layout['door'],
                    rail_lean_to_cuts={n:cut for n,cut in cap.cuts.items() if n.startswith('LT.R')})
    corners.write_json(release / 'geometry.json',geometry)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('solves',type=Path)
    p.add_argument('work',type=Path)
    p.add_argument('--openscad',default=check.OPENSCAD)
    args=p.parse_args()
    args.work.mkdir(parents=True,exist_ok=True)
    RELEASE.mkdir(parents=True,exist_ok=True)
    results={n:{order:json.loads((args.solves/f'{n}-{order}.json').read_text())
                for order in ('linear','pdelta')} for n in check.CASES}
    results['load_path_probe'] = {n:probe(args.openscad,n) for n in ('04','tube-only',SELECTED)}
    original,selected=[json.loads((args.solves/f'{n}-linear.analysis.json').read_text()) for n in ('04',SELECTED)]
    corners.write_json(check.HERE/'comparison.json',results)
    render(args.openscad,args.work,RELEASE,original,selected,results[SELECTED])
    shutil.copyfile(args.solves/f'{SELECTED}-linear.analysis.json',RELEASE/'analysis.json')
    shutil.copyfile(args.solves/f'{SELECTED}-pdelta.analysis.json',RELEASE/'analysis-second-order.json')


if __name__=='__main__':
    main()

"""Check the physical-element results and extract simultaneous signed actions."""
import csv
from pathlib import Path
import json
import numpy as np

HERE=Path(__file__).resolve().parent
OUT=HERE.parents[1]/'viz'/HERE.name
MAIN=sorted((HERE/'cases').glob('*-review.npz'))
RUNS={p.stem:json.loads(p.read_text()) for p in sorted((HERE/'cases').glob('*.json'))}
PRIMARY={p.stem:RUNS[p.stem] for p in MAIN}
SUPPORT={'EF@-6.base':'E-S3','EF@-63.base':'E-S2','EF@268.base':'E-N2','West post.base':'B-2 post',
         'Shed hinge base':'Shed hinge'}


def name(n):
    return SUPPORT.get(n,n.removesuffix('.base'))


def csvfile(file,headers,rows):
    with file.open('w',newline='') as out:
        w=csv.writer(out,lineterminator='\n')
        w.writerow(headers.split())
        w.writerows(rows)


def maximum(d,i):
    return max((abs(v[j]),n,c) for n,loads in d['level_response'].items()
               for c,v in loads.items() if c.startswith(('C6','C7')) for j in (i,i+1))


def action_table():
    OUT.mkdir(exist_ok=True)
    assert len(PRIMARY)==4
    arrays=[]
    for path in MAIN:
        row=PRIMARY[path.stem]
        a=np.load(path)
        info=json.loads(str(a['info']))
        if arrays:
            for k in ['cases','nodes','ends','quads']:
                assert info[k]==ref[k],k
        else:
            ref=info
        arrays.append(a['actions'])
        assert len(info['bases'])==12 and len(info['cases'])==59 and len(row['audit'])==68
        assert len(row['springs'])==20
        assert row['stable'] and not row['gaps'] and not row['deflection_violations']
        assert max(v['dcr'] for v in row['members'].values())<1
        assert max(v['max_eq_residual'] for v in row['audit'].values())<.001
        assert min(v['elastic_factor'] for v in row['audit'].values() if v['elastic_factor'])>1
        assert max(v['moment_lbin'] for v in row['resultant_checks'].values())<20
        assert abs(row['applied']['D']['fy']+.25*row['applied']['L100']['fy']+row['seismic']['seismic_weight_lb'])<.3
        for collection in ('span','live_span'):
            assert all(max(v['sag_in'],v['rise_in'])<v['limit_in'] for v in row[collection].values())
        for n,rows in info['bases'].items():
            assert np.allclose(rows,[row['support_cases'][n][c] for c in ref['cases']],atol=.001)
    actions=np.stack(arrays,axis=1)
    assert np.isfinite(actions).all()
    end_rows=[]
    for e,loads in zip(info['ends'],actions):
        flags=e['released']
        if any(flags):
            assert np.max(abs(loads[:,:,flags]))<.05,(e,np.max(abs(loads[:,:,flags])))
        seen=set()
        for j in range(6):
            index=np.unravel_index(abs(loads[:,:,j]).argmax(),loads.shape[:2])
            if index in seen: continue
            seen.add(index)
            state,lc=index
            end_rows.append([e['element'],e['member'],e['side'],e['node'],
                ''.join('1' if t else '0' for t in flags),list(PRIMARY)[state],ref['cases'][lc],
                *np.round(loads[index],3)])
    csvfile(OUT/'joint-actions.csv','element member end work_point released_local_6 run case Fx_lb Fy_lb Fz_lb Mx_lbin My_lbin Mz_lbin',end_rows)
    rows=[]
    base_records={}
    for n in ref['bases']:
        forces=[(run,c,*v,float(np.hypot(*v[:2]))) for run,r in PRIMARY.items()
              for c,v in r['support_cases'][n].items()]
        strength=[r for r in forces if r[1].startswith('C')]
        critical=[min(strength,key=lambda v:v[4]),max(strength,key=lambda v:v[4]),max(strength,key=lambda v:v[5])]
        base_records[n]=dict(label=name(n),position=ref['nodes'][n],up=max(0,-critical[0][4]),down=critical[1][4],
                             shear=critical[2][5],at_min_up=critical[0],at_max_down=critical[1],at_max_shear=critical[2])
        for run,c,x,y,z,s in forces:
            rows.append([name(n),n,run,c,x,y,z,round(s,3)])
    csvfile(OUT/'base-actions.csv','location node run case east_lb north_lb up_lb net_horizontal_lb',rows)
    (OUT/'bearings.json').write_text(json.dumps(base_records,indent=2)+'\n')
    csvfile(OUT/'panel-actions.csv','run group member_start member_end k_lb_in peak_abs_lb case',
            [[run,k,v['start'],v['end'],round(v['k_lb_in'],3),round(v['envelope_lb'][0],2),v['envelope_lb'][1]]
             for run,r in PRIMARY.items() for k,v in r['springs'].items()])
    member_rows=[]
    for m in row['members']:
        dcr,run=max((r['members'][m]['dcr'],k) for k,r in PRIMARY.items())
        v=PRIMARY[run]['members'][m]
        member_rows.append([m,v['section'],v['basis'],run,v['combo'],v['mode'],round(dcr,5),round(v['weight'],2),
                             ' / '.join(sorted({s for r in PRIMARY.values() for s in r['members'][m]['flags']}))])
    csvfile(OUT/'members.csv','member section basis run case mode ratio gross_lb warnings',member_rows)
    print(len(info['ends']),'ends,',len(end_rows),'critical vectors,',len(rows),'support vectors',len(member_rows),'members')
    return ref,base_records


if __name__=='__main__':
    action_table()

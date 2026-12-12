"""Build the dated comparison from local solution files. No solver dumps in viz."""
from shop_check import *
from shop_details import details
import csv
from collections import defaultdict

FULL=('repeat','equal','light','reference','flex','strong','clearance')
EXTRA=('deployed-20-lift','deployed-20-low','deployed-20-bare','stowed-5-coastal','deployed-20-fine','deployed-20-high')
SHORT=('pair','one','pair-light','one-light','pair-soft','one-soft','pair-all','one-all',
       'pair-rim','one-rim','pair-15','one-15','build','keep','lean','same','walls','single','spring',
       'shop','uniform','give','rigid','economy','thin','stock','unseat','softRoof','noPost','noWarp',
       'open','minimum','weak','pinned','classic','square','squareFlex','squareLight','squareEqual')
if W=='W12X22':
    FULL=('clearance','repeat','flex','flexFull')
    SHORT=()
    EXTRA=('deployed-20-low','deployed-20-bare','deployed-20-lift')
RUNS={k:CASES if k in FULL else (PRIMARY[0],R2) for k in FULL+SHORT}
RUNS['repeat']+=EXTRA

def write(path,obj):
    (OUT/path).write_text(json.dumps(obj,default=lambda x:x.item(),allow_nan=False,indent=1)+'\n')

def csvfile(path,rows):
    with (OUT/(path+'.csv')).open('w',newline='') as f:
        w=csv.DictWriter(f,list(dict.fromkeys(k for row in rows for k in row)),lineterminator='\n')
        w.writeheader()
        for row in rows:w.writerow({k:round(float(v),8) if isinstance(v,(float,np.floating)) else v for k,v in row.items()})

def takeoff(i):
    # Nominal line weights on common gross spans. No credit for moving
    # the beam end work points inboard to their web bolt lines.
    old=json.loads((t.ACCEPTED/'geometry.json').read_text())
    weight=lambda size:float(size.split('X')[1]) if size.startswith('W') else SHAPES[size].weight
    rows=[]
    for mark in (U,RW,'B-2',*RIM,*POSTS):
        v=old['members'][mark]
        L=np.linalg.norm(np.subtract(v['start'],v['end']))
        m=i['members'].get(mark)
        L2=(L if mark in (U,RW) else m['length']) if m else 0
        before=t.SCHEDULE[mark]
        after=m['section'] if m else 'omitted'
        lb=L*weight(before)/12
        lb2=L2*weight(after)/12 if m else 0.
        rows.append(dict(member=mark,before=before,after=after,old_in=L,new_in=L2,old_lb=lb,new_lb=lb2,saving=lb-lb2))
    return rows

def joint_data(i):
    # End vectors are simultaneous. Local forces are the spring force K delta
    # at the child, with positive longitudinal force for tension at a seat.
    table=[]
    local=details(i)
    for child,d in i['connections'].items():
        for j,combo in enumerate(i['combos']):
            cols={k:v[j] for k,v in local.get(child,{}).items()}
            table.append(dict(point=child,combo=combo,**dict(zip('Fx Fy Fz Mx My Mz'.split(),d['actions'][j])),
                   **dict(zip('dx dy dz rx ry rz'.split(),d['delta'][j])),**cols))
    return table

def generate(folder):
    OUT.mkdir(exist_ok=True,parents=True)
    data=defaultdict(list)
    comparison={}
    settings={}
    for key,tags in RUNS.items():
        print(key,flush=True)
        rows=[]
        for tag in tags:
            i,g=analyze(folder,key,tag,True)
            assert i['option']==key and i['tag']==tag
            assert all(k.startswith('C') for k in i['combos'][:59]) and all(k.startswith('S') for k in i['combos'][59:])
            settings[key]=asdict(TRIALS[key])
            for p,v in i['inputs'].items():
                if p in ('weakraf','unload'):
                    assert not v and not settings[key]['raf']
                    continue
                assert json.loads(json.dumps(settings[key][p]))==v,(key,p)
            a,b=[g[k]['check'] for k in (U,RW)]
            assert max(a['mesh'],b['mesh'])<.003
            assert min(a['elastic'],b['elastic'])>0
            m=i['members']
            assert len(m)==191-int(i['inputs']['omit'])
            assert all(m[k]['section']==W for k in (U,RW,'B-2'))
            assert all(m['Cross '+h+' girder']['section']=='W8X24' for h in 'WE')
            meta=dict(option=key,run=tag)
            for mark in (U,RW):
                data['girders'].append(dict(**meta,member=mark,**g[mark]['check']))
            if key in FULL:
                for k,v in m.items():
                    ratio=v['dcr']
                    combo,mode=v['combo'],v['mode']
                    if k in (U,RW):
                        field='uniform' if W=='W12X22' else 'adjusted'
                        col=g[k]['cols'][field][:59]
                        ratio=max(col)
                        combo=i['combos'][int(np.argmax(col))]
                        mode='Axial and flexure, full length with Cb'+(' = 1' if field=='uniform' else '')
                    data['members'].append(dict(**meta,member=k,section=v['section'],basis=v['basis'],mode=mode,
                               ratio=ratio,combo=combo,prior_ratio=v['dcr'],warnings=' / '.join(v['flags'])))
            if key in ('repeat','clearance'):
                prefix='' if key=='repeat' else key+'-'
                for k in (U,RW):
                    for j,combo in enumerate(i['combos']):
                        data[prefix+'combinations'].append(dict(**meta,member=k,combo=combo,**{field:values[j] for field,values in g[k]['cols'].items()}))
                for node,cases in i['bases'].items():
                    for combo,xyz in cases.items():
                        if combo in i['combos']:
                            data[prefix+'supports'].append(dict(run=tag,node=node,combo=combo,east=xyz[0],north=xyz[1],up=xyz[2]))
                for mark,site,child,kind in i['seat']:
                    if tag==PRIMARY[0]:
                        data[prefix+'stiffness'].append(dict(member=mark,site=site,point=child,kind=kind,
                            **dict(zip('kx ky kz krx kry krz'.split(),i['connections'][child]['diag']))))
                for q in joint_data(i):data[prefix+'actions'].append(dict(run=tag,**q))
            elif key in ('flex','strong','shop','minimum'):
                for q in joint_data(i):
                    if '.tab.' in q['point'] or q['point'].endswith('.seat'):
                        data['bounds'].append(dict(**meta,**q))
            strength=[z for y in details(i).values() for z in [y] if 'bolt_sum' in z]
            cap,limit=max((v['dcr'],k) for k,v in m.items() if k not in (U,RW))
            drift=np.array([v for sets in i['drift'].values() for v in sets.values()])
            lo,upper,top=abs(drift).reshape(-1,3,2).max(axis=(0,2))
            row=dict(**meta,upper=a['adjusted'],rw=b['adjusted'],u_uniform=a['uniform'],rw_uniform=b['uniform'],
                service=a['service'],rw_service=b['service'],point=a['point'],path=a['projected'],p=a['compression'],
                peak_moment=a['peak_lbin'],reverse=a['reverse'],normal=max(a['normal'],b['normal']),shear=max(a['shear'],b['shear']),
                max_other=cap,governing=limit,roof=max(m[k]['dcr'] for k in RIM),B2_live=i['spans']['B-2']['live']['sag_in'],
                B2_total=i['spans']['B-2']['total']['sag_in'],B1A_live=i['spans']['B-1A']['live']['sag_in'],
                max_wall=max(max(q['tube_strip_ksi'][:59]) for q in strength),
                max_bolt=max(max(q['bolt_sum'][:59]) for q in strength),flags=len(i['flags']),
                W4=i['r']['W4.base']['max_uplift'],base_shear=i['seismic']['base_shear_lb'],loft=lo,upper_delta=upper,top=top,**i['audit'])
            data['runs'].append(row)
            if tag in PRIMARY:rows.append(row)
            if tag==PRIMARY[0]:
                take=takeoff(i)
                for item in take:data['weight'].append(dict(option=key,**item))
        val={k:max(x[k] for x in rows) for k in rows[0] if k not in ('option','run','governing','path','factor')}
        val['factor']=min(x['factor'] for x in rows)
        val['path']=min((x['path'] for x in rows if x['path'] is not None),default=None)
        val['target']=(10*val['peak_moment']/(s.d-s.t)+8*val['p'])/(.75*63.)
        val['brace_lb']=.02*val['peak_moment']/(s.d-s.t)+.01*val['p']
        val['saving']=sum(v['saving'] for v in take)
        val['primary']=len(rows)
        comparison[key]=val
    assert len(data['runs'])==(23 if W=='W12X22' else 119)
    for k,rows in data.items():csvfile(k,rows)
    write('options.json',settings)
    write('results.json',dict(comparison=comparison,tests=[x for x in data['runs'] if x['option']=='repeat'],
              counts={k:len(v) for k,v in data.items()}))

if __name__=='__main__':generate(Path(sys.argv[1]))

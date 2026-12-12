"""Prepare the full assembly, signed post and foundation forces, and trial comparisons."""
import csv
import math
from loft import *
from codecheck import flexural_capacity
from loft_viewer import viewer

EXPOSE=('B-1','B-1A','B-2','BE','N2',*FEET,*ROOF,'R-W1','W4','BR-W-2','N-M')


def verify(r,option,tag):
    assert (option,tag)==(r['option'],r['case'])
    assert r['stable'] and r['second_order'] and not r['gaps']
    assert (r['strength_combinations'],r['service_combinations'])==(59,9)
    assert len(r['audit'])==len(r['contact'])==len(r['resultant_checks'])==68
    assert set(r['contact'])==set(r['audit'])==set(r['resultant_checks'])
    assert len(r['support_cases'])==12 and all(set(v)==set(r['contact']) for v in r['support_cases'].values())
    assert (tag.startswith('deployed'))==('H' in r['applied'])
    assert r['deck_shear']==int(tag.split('-')[1])*1000
    assert {k:v['section'] for k,v in r['members'].items()}=={**SCHEDULE,**OPTIONS[option]}
    for k,v in OPTIONS[option].items():assert r['solver_sections'][k]==v
    for lc,row in r['contact'].items():
        assert r['audit'][lc]['contact_residual']<.001 and r['audit'][lc]['max_eq_residual']<.001
        assert r['resultant_checks'][lc]['moment_lbin']<30 and r['resultant_checks'][lc]['force_lb']<.001
        assert set(row)==set(FEET)
        for q in row.values():
            y=q['opening_in']
            upper=.25 if option=='short' else TRAVEL
            state='bearing' if y<0 else 'open' if y<=upper else 'stop'
            rest=min(upper,max(y,0))
            if option in ('locked','tied16'):state,rest='tied',0
            if option=='free':state,rest='free',y
            assert state==q['state'] and abs(q['compression_lb']+KY*(y-rest))<.001
            assert max(map(abs,q['foot_local'][3:]))<.001
            assert abs(math.hypot(q['east_on_beam_lb'],q['north_on_beam_lb'])-q['horizontal_lb'])<.001
    if option in ('fitted','offset') and tag.startswith('stowed'):
        for n in FEET:
            q=r['contact'][S1][n]
            assert abs(q['opening_in']-(.25 if option=='offset' else 0))<.00001
            assert abs(q['compression_lb'])<.01


def peak(r):
    return max((v['dcr'],k,v['combo']) for k,v in r['members'].items())


def drift(r):
    return max(abs(v) for d in r['level_response'].values() for lc,u in d.items()
               if lc.startswith(('C6','C7')) for v in u[:2])


def contacts(rs,name):
    rows=[d[name] for r in rs for d in r['contact'].values()]
    return dict(travel=max(v['opening_in'] for v in rows),pull=max(0,-min(v['compression_lb'] for v in rows)),
                push=max(0,max(v['compression_lb'] for v in rows)),side=max(v['horizontal_lb'] for v in rows),
                bearing=sum(v['state']=='bearing' for v in rows),stop=sum(v['state']=='stop' for v in rows),
                head_pull=max(v['head_local'][0] for v in rows))


def metrics(runs,option):
    rs=[runs[t] for t in PRIMARY]
    delta=OPTIONS.get(option,{})
    savings=sum((SHAPES[SCHEDULE[k]].weight-SHAPES[s].weight)*rs[0]['members'][k]['length']/12
                for k,s in delta.items())
    be=max((r['members']['BE'] for r in rs),key=lambda m:m['dcr'])
    assert be['Lb']==83
    brace=[abs(be['Mz'])/(1000*flexural_capacity(SHAPES[be['section']],50,lb))
           for lb in (83,114,125.5,140,265.5)]
    m=dict(saved=round(savings,3),changes=delta,main=max(map(peak,rs)),reduced=peak(runs[R2]),
           members={k:max(r['members'][k]['dcr'] for r in rs) for k in EXPOSE},
           loft=max(map(drift,rs)),brace=brace,beam_moment_lbin=be['Mz'],
           post=max(r['reactions']['West post.base']['max_compression'] for r in rs),
           lift=max(r['reactions']['W4.base']['max_uplift'] for r in rs),
           liftR2=runs[R2]['reactions']['W4.base']['max_uplift'])
    if option!='accepted':
        m['feet']={n:contacts(runs.values(),n) for n in FEET}
        m['sag']={n:{k:max(r['spans'][n][k]['sag_in'] for r in rs) for k in rs[0]['spans'][n]}
                  for n in rs[0]['spans']}
    return m


def check_row(n,t,r):
    p,key,lc=peak(r)
    row=dict(option=n,run=t,peak=p,member=key,combo=lc,
             seismic_base_lb=r['seismic']['base_shear_lb'],loft_translation_in=drift(r),
             W4_uplift_lb=r['reactions']['W4.base']['max_uplift'],
             B2_support_lb=r['reactions']['West post.base']['max_compression'],
             eq=max(q['contact_residual'] for q in r['audit'].values()),
             resultant_lb=max(v['force_lb'] for v in r['resultant_checks'].values()),
             resultant_lbin=max(v['moment_lbin'] for v in r['resultant_checks'].values()),
             min_factor=min(q['elastic_factor'] for q in r['audit'].values() if q['elastic_factor'] is not None))
    for k in EXPOSE:row[k+'_ratio']=r['members'][k]['dcr']
    for k,span in r['spans'].items():
        for field,v in span.items():
            for metric in ('sag_in','rise_in','limit_in'):row[k+'_'+field+'_'+metric]=v[metric]
    for k in FEET:
        for name,v in contacts([r],k).items():row[k+'_'+name]=v
    row['E.W3_zero_in'],row['E.clerestory_zero_in']=r.get('zero_in',[0,0])
    return {k:round(v,8) if type(v)==float else v for k,v in row.items()}


def write(file,headers,rows):
    with (OUT/file).open('w',newline='') as fp:
        w=csv.writer(fp,lineterminator='\n')
        w.writerow(headers)
        w.writerows(rows)


def publish(folder):
    runs={t:json.loads((BASE/'cases'/f'{t}.json').read_text()) for t in (*PRIMARY,R2)}
    result={'accepted':metrics(runs,'accepted')}
    checks,forces,feet,samples=[],[],[],{}
    for n,tags in CASES.items():
        runs={t:json.loads((folder/f'{n}-{t}.json').read_text()) for t in tags}
        for t,r in runs.items():
            verify(r,n,t)
            checks.append(check_row(n,t,r))
            if n in ('guide','light','locked','tied16','fitted','offset'):
                for k,rows in r['support_cases'].items():
                    if n in ('guide','light'):
                        for lc,v in rows.items():forces.append([n,t,k,lc,*v])
                for lc,row in r['contact'].items():
                    for name,q in row.items():
                        feet.append([n,t,name,lc,q['state'],round(q['opening_in'],7),
                                     *[round(q[k],4) for k in ('compression_lb','east_on_beam_lb','north_on_beam_lb')],
                                     *q['foot_local'],*q['head_local']])
            if n=='guide':
                samples[t]={lc:[[q['state'],round(max(0,q['opening_in']),6),round(q['compression_lb'],3) or 0,
                                 round(q['horizontal_lb'],3)] for q in map(row.get,FEET)] for lc,row in r['contact'].items()}
        result[n]=metrics(runs,n)
    assert len(checks)==91 and len(forces)==13056 and len(feet)==4896
    write('checks.csv',checks[0].keys(),(q.values() for q in checks))
    write('support-forces.csv','option run support combo east_lb north_lb up_lb'.split(),forces)
    write('guide-forces.csv','option run post combo state opening_in compression_lb east_on_beam_lb north_on_beam_lb'.split()+
          [prefix+'_'+k for prefix in ('foot','head') for k in ('Fx_lb','Fy_lb','Fz_lb','Mx_lbin','My_lbin','Mz_lbin')],feet)
    data=json.dumps(dict(options=result,cases=samples),ensure_ascii=False,separators=(',',':'),allow_nan=False)
    (OUT/'results.json').write_text(data+'\n')
    if (HERE/'page.html').exists():
        (OUT/'index.html').write_text((HERE/'page.html').read_text().replace('/*DATA*/',data))
    print(len(checks),'runs. Max residual and moment',max(q['eq'] for q in checks),max(q['resultant_lbin'] for q in checks))
    print('Minimum elastic factor',min(q['min_factor'] for q in checks))


if __name__=='__main__':
    folder=Path(sys.argv[1])
    if '--results-only' not in sys.argv:viewer(folder)
    publish(folder)

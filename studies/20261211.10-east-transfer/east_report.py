"""Publish the comparison, reactions and joint forces independently of the selected model."""
import csv
from transfer import *
from east_view import viewer
from east_fit import compare_fit

SHOW='tube8'
TRACK=[U,L,RW,'E.top','W.top','E.W3','E.clerestory','N2','S3','B-S','BE','B-1','B-1A','B-2','BR-W-2','East web 1','East web 2']
def load(folder,n,tag):
    r=json.loads((folder/('matched' if n in COMMON else '')/f'{n}-{tag}.json').read_text())
    assert r['test']==n and r['case']==tag and r['config']==asdict(TESTS[n])
    assert r['stable'] and r['second_order'] and not r['gaps']
    assert len(r['audit'])==len(r['paths'])==len(r['resultant_checks'])==69
    assert len(r['support_cases'])==12 and len(r['ends'][U])==69
    assert max(x['max_eq_residual'] for x in r['audit'].values())<.001
    assert max(x['force_lb'] for x in r['resultant_checks'].values())<.001
    assert max(x['moment_lbin'] for x in r['resultant_checks'].values())<30
    assert min(x['elastic_factor'] for x in r['audit'].values() if x['elastic_factor'])>1
    assert (tag.startswith('deployed'))==('H' in r['applied'])
    assert r['deck_shear']==int(tag.split('-')[1])*1000
    assert all(x['combo']!=TRACE for x in r['members'].values())
    t=TESTS[n]
    for k,v in r['members'].items():
        if k in SCHEDULE:assert v['section']==(t.size if k==U else W if t.b2 and k=='B-2' else COMMON.get(n,{}).get(k,SCHEDULE[k]))
    if n=='accepted':
        ref=json.loads((BASE/'cases'/f'{tag}.json').read_text())
        for name,member in r['members'].items():
            v=ref['members'][name]
            assert abs(member['dcr']-v['dcr'])<1e-6 and member['combo']==v['combo']
        for key,values in ref['support_cases'].items():
            assert all(values[lc]==r['support_cases'][key][lc] for lc in values)
    if t.mode!='split':
        assert abs(r['members'][U]['Lb']-265.5)<.01
        for lc,d in r['paths'].items():
            if t.mode not in ('tie','suspend'):assert d['w_loft_up']==d['c_loft_up']==0
            if t.mode=='suspend':
                assert d['c_loft_up']==0 and abs(d['w_etop_down'])<.001 and d['w_post_up'] is None
            if t.mode in ('tie','suspend'):
                for p,a in zip(P,'cw'):
                    if t.mode=='suspend' and a=='c':continue
                    q=r['ends'][p+'.tie'][lc][0]
                    assert max(map(abs,q[4:]))<.01
                    assert abs(q[0]+d[a+'_loft_up'])<.05
            if not t.endfix:
                assert all(max(map(abs,q[4:]))<.01 for q in r['ends'][U][lc])
    if n in COMMON:
        assert len(r['ends'][RW])==69 and r['members'][RW]['section']==t.size
        assert len(r['restraint'])==3
    return r

def change(r):
    return {k:round(v-r['paths'][TRACE][k],3) if v is not None else None for k,v in r['paths'][C2].items()}

def peak(r):
    return max((v['dcr'],k,v['combo']) for k,v in r['members'].items())

def gross(r):
    return sum(v['weight'] for v in r['members'].values() if v['material']=='steel')

def metric(rs):
    main=[rs[k] for k in PRIMARY]
    test=rs[R2]
    sample=main[0]
    p={k:max(r['members'][k]['dcr'] for r in main) for k in TRACK if k in sample['members']}
    r=max(main,key=lambda r:r['members'][U]['dcr'])
    limits={k:[max(r['restraint'][k][v][0] for r in main) for v in ['83','114','265.51']]
            for k in sample['restraint']}
    sag={k:[max(r['spans'][k][j]['sag_in'] for r in main) for j in ('live','total')]
         for k in sample['spans']}
    chords={k:[max(max(r['chords'][k][j][:2]) for r in main) for j in (S6,S2,'S3 D+Lr')]
            for k in sample['chords']}
    def base(k,case):return max(a['reactions'][k][case] for a in main)
    forces=[v for a in main for lc,v in a['paths'].items() if lc.startswith('C')]
    rng={k:[f(row[k] for row in forces) for f in (min,max)] for k in forces[0] if forces[0][k]!=None}
    other=max((v['dcr'],k,v['combo']) for a in main for k,v in a['members'].items() if k!=U)
    return dict(config=sample['config'],other=other,schedule={k:v['section'] for k,v in sample['members'].items() if k in SCHEDULE and (k in (U,'BE',RW,'B-2') or SCHEDULE[k]!=v['section'])},rw_flags=sorted({v for a in main for v in a['members'][RW]['flags']}),members=p,main=max(map(peak,main)),reduced=peak(test),
                upper_case=[r['case'],r['members'][U]['combo'],r['members'][U]['mode']],
                upper_flags=sorted({v for a in main for v in a['members'][U]['flags']}),
                changes={t:change(rs[t]) for t in PRIMARY},roof=sample['paths'][C3],
                gravity=sample['paths'][C2],ranges=rng,restraint=limits,sag=sag,chords=chords,
                weight=gross(sample),w4=base('W4.base','max_uplift'),
                w4R2=test['reactions']['W4.base']['max_uplift'],
                post=base('West post.base','max_compression'),
                move=max(abs(v) for a in main for d in a['level_response'].values()
                         for lc,u in d.items() if lc.startswith(('C6','C7')) for v in u[:2]))

def write(name,rows):
    with (OUT/name).open('w',newline='') as f:
        cols=list(dict.fromkeys(k for row in rows for k in row))
        w=csv.DictWriter(f,fieldnames=cols,lineterminator='\n')
        w.writeheader()
        w.writerows(rows)

def publish(folder):
    OUT.mkdir(exist_ok=True)
    data={}
    checks,paths,ends,bases=[],[],[],[]
    for n,tags in CASES.items():
        t=TESTS[n]
        rs={tag:load(folder,n,tag) for tag in tags}
        if n in (SHOW,'omit8','w15','match19'):viewer(rs,n)
        data[n]=metric(rs)
        for tag,r in rs.items():
            d,k,lc=peak(r)
            meta=dict(option=n,run=tag)
            row=dict(**meta,peak=d,member=k,combo=lc,section=r['members'][U]['section'],
                     rw_section=r['members'][RW]['section'],outer_section=r['members']['BE']['section'],
                     rw_Lb=r['members'][RW]['Lb'],outer_Lb=r['members']['BE']['Lb'],
                     upper_Lb=r['members'][U]['Lb'],gross_steel_lb=gross(r),
                     base_shear_lb=r['seismic']['base_shear_lb'],
                     W4_uplift_lb=r['reactions']['W4.base']['max_uplift'],
                     post_compression_lb=r['reactions']['West post.base']['max_compression'],
                     residual=max(x['max_eq_residual'] for x in r['audit'].values()),
                     force_lb=max(x['force_lb'] for x in r['resultant_checks'].values()),
                     moment_lbin=max(x['moment_lbin'] for x in r['resultant_checks'].values()),
                     factor=min(x['elastic_factor'] for x in r['audit'].values() if x['elastic_factor']))
            for z in TRACK:
                if z in r['members']:row[z+'_ratio']=r['members'][z]['dcr']
            for z,vs in r['restraint'].items():
                for lb,val in vs.items():row[z+'_Lb_'+lb]=val[0]
            for z,vs in r['spans'].items():
                for key,val in vs.items():row[z+'_'+key+'_in']=val['sag_in']
            for z,vs in r['chords'].items():
                for key,val in vs.items():row[z+'_'+key+'_in']=max(val[:2])
            checks.append({k:round(v,8) if isinstance(v,float) else v for k,v in row.items()})
            paths.append(dict(**meta,combo='C2 minus C2 without L100',**change(r)))
            for case,v in r['paths'].items():
                if t.mode=='suspend' or n in (SHOW,'omit8','omit10','tie','brace','accepted') or case in (C2,C3,S1,S2,S6,TRACE):
                    paths.append(dict(**meta,combo=case,**v))
            if n in COMMON or t.mode=='suspend' or n in (SHOW,'omit8','omit10','tie','brace','pair'):
                for key,vs in r['ends'].items():
                    if key not in [U,L,RW,*P,'S3','East web 1','East web 2','E.W3.tie','E.clerestory.tie']:continue
                    for case,pair in vs.items():
                        if not case.startswith('C'):continue
                        ends.append(dict(**meta,member=key,combo=case,**{a+'_'+k:v for a,x in zip('ij',pair)
                                 for k,v in zip(['Fx','Fy','Fz','Mx','My','Mz'],x)}))
            if n in COMMON or t.mode=='suspend' or n in (SHOW,'omit8','omit10'):
                for key,vs in r['support_cases'].items():
                    for case,(x,y,z) in vs.items():
                        if case!=TRACE:bases.append(dict(**meta,base=key,combo=case,east_lb=x,north_lb=y,up_lb=z))
    for opt,v in data.items():v['delta']=round(v['weight']-data['accepted']['weight'],2)
    for file,rows in [('checks.csv',checks),('forces.csv',paths),('local-ends.csv',ends),('supports.csv',bases)]:write(file,rows)
    results=json.dumps(dict(options=data,fit=compare_fit(),display=SHOW),separators=(',',':'),allow_nan=False)
    (OUT/'results.json').write_text(results+'\n')
    (OUT/'index.html').write_text((HERE/'page.html').read_text().replace('/*DATA*/',results))
    print(len(checks),'runs;',len(paths),'joint rows;',len(ends),'local end pairs;',len(bases),'support vectors')

if __name__=='__main__':publish(Path(sys.argv[1]))

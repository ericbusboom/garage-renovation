"""Build a compact, checked comparison instead of keeping scratch FE models in viz."""
import csv
from math import isclose
import numpy as np
from screen import (BASE, HERE, ROOT, SHAPES, CHANGES, PINS, POSTS, ENDS,
                    SCHEDULE, ROOF, RAILS, Path, sys, json)
from fit import test
from codecheck import flexural_capacity
from paths import POSTS as PROBES, VARIANTS

CASES = ('stowed-5-review','stowed-20-review','deployed-5-review','deployed-20-review')
SENSITIVITY='deployed-20-reduced'
EXTRA=set('upper split head double fixedRails lean integrated thin select all21 five18 four'.split())
C2='C2 1.2D+1.6L+0.5Lr'
OUT=ROOT/'viz'/HERE.name
HIP='Hip NW bottom chord 01'

def audit(r,option,run):
    assert r['stable'] and r['second_order'] and not r['gaps']
    assert len(r['audit'])==68 and r['strength_combinations']==59 and r['service_combinations']==9
    assert len(r['support_cases'])==12 and len(r['resultant_checks'])==68
    assert set(r['members'])==set(SCHEDULE)
    assert (run.startswith('deployed'))==('H' in r['applied'])
    assert r['deck_shear']==int(run.split('-')[1])*1000
    for n,v in r['members'].items():
        assert v['section']==CHANGES[option].get(n,SCHEDULE[n]),(n,option)
        if n in CHANGES[option]: assert r['solver_sections'][n]==v['section']
    if option=='base' and run in CASES:
        ref=json.loads((BASE/'cases'/(run+'.json')).read_text())
        for n,v in r['members'].items():
            assert isclose(v['dcr'],ref['members'][n]['dcr'],abs_tol=1e-6)
            assert v['combo']==ref['members'][n]['combo']
        assert r['support_cases']==ref['support_cases']
    assert max(a['max_eq_residual'] for a in r['audit'].values())<.001
    assert max(a['force_lb'] for a in r['resultant_checks'].values())<.001
    assert max(a['moment_lbin'] for a in r['resultant_checks'].values())<30
    if option in PINS and 'n2_ends' in r:
        for tag in PINS[option]:
            actions=r['n2_ends'][tag]
            assert len(actions)==59 and max(abs(t) for a in actions.values() for t in a[4:])<.05


def drift(r):
    return max(abs(d) for site in r['level_response'].values()
               for lc,q in site.items() if lc.startswith(('C6','C7')) for d in q[:2])


def pin_data(r):
    # Same combination, same crane, same deck. Local end forces for the
    # accepted member come straight from the archived PyNite end vectors.
    if r['variant']=='base':
        a=np.load(BASE/'cases/stowed-5-review.npz')
        info=json.loads(str(a['info']))
        def vector(member,side):
            i,=[i for i,e in enumerate(info['ends']) if e['element']==member and e['side']==side]
            return a['actions'][i,info['cases'].index(C2)].tolist()
        return {tag:vector(k,'j' if i else 'i') for tag,(k,i,_) in ENDS.items()}
    return {k:v[C2] for k,v in r['n2_ends'].items()}


def peak(r):
    return max((v['dcr'],n) for n,v in r['members'].items())


def metrics(option,cases,extra):
    rs=list(cases.values())
    stowed=cases[CASES[0]]
    ends=pin_data(stowed) if option in ('base',*PINS) else {}
    changes=CHANGES[option]
    savings=sum((SHAPES[SCHEDULE[k]].weight-SHAPES[s].weight)*stowed['members'][k]['length']/12
                for k,s in changes.items())
    members={}
    for k in SCHEDULE:
        ratio,key=max((r['members'][k]['dcr'],tag) for tag,r in cases.items())
        v=cases[key]['members'][k]
        members[k]=[v['section'],round(ratio,6),key,v['combo'],v['mode'],v['flags']]
    dcr,where=max(peak(r) for r in rs)
    w4=max(r['reactions']['W4.base']['max_uplift'] for r in rs)
    n2=stowed['support_cases']
    return dict(lb=round(savings,2),changes=changes,members=members,
                peak=round(dcr,6),worst=where, W4=w4, drift=round(max(map(drift,rs)),5),
                end_C2={k:[round(x,3) for x in a] for k,a in ends.items()},
                bases_C2=[n2[b][C2][2] for b in ('N2.base','EF@268.base')],
                cap=round(max(r['cap_service_vertical_in'] for r in rs),5),
                elastic=min(a['elastic_factor'] for r in rs for a in r['audit'].values() if a['elastic_factor']),
                sag={n:[max(r['checks'][n][t]['sag_in'] for r in rs) for t in ('S2 D+L','S6 L+H')]
                     for n in ('BE','B-1A','B-2')},
                deflection_flags=[x for r in rs for x in r['deflection_violations']],
                stress=([round(peak(extra)[0],5),peak(extra)[1],round(extra['members'][HIP]['dcr'],5),
                         round(extra['members']['BR-W-2']['dcr'],5)] if extra else None))


def compare(folder):
    grouped={}
    raw=[]
    for option in CHANGES:
        cases={}
        extra=None
        for run in CASES + ((SENSITIVITY,) if option in EXTRA or option=='base' else ()):
            path=folder/f'{option}-{run}.json'
            if run==SENSITIVITY and option=='base':path=BASE/'cases'/f'{run}.json'
            r=json.loads(path.read_text())
            audit(r,option,run)
            assert abs(r['seismic']['Cs']-(.535 if run==SENSITIVITY else 1.07/3.25))<1e-4
            if run==SENSITIVITY:extra=r
            else: cases[run]=r
            high,member=peak(r)
            raw.append([option,run,r['applied']['D']['self_weight_lb'],r['seismic']['base_shear_lb'],
                        r['reactions']['W4.base']['max_uplift'],drift(r),
                        min(a['elastic_factor'] for a in r['audit'].values() if a['elastic_factor']),
                        max(a['max_eq_residual'] for a in r['audit'].values()),
                        len(r['deflection_violations']),member,round(high,6),
                        *[round(r['members'][k]['dcr'],6) for k in KEY]])
        grouped[option]=metrics(option,cases,extra)
        assert not grouped[option]['deflection_flags'] and grouped[option]['elastic']>1
    return grouped,raw


KEY=('BE','R-W1','B-SO',*ROOF,*POSTS,'N-M','BR-W-2','BR-N-1',HIP)


def investigate(folder):
    detail={k:json.loads((folder/(k+'-path.json')).read_text()) for k in VARIANTS}
    ends=[]
    for case in CASES:
        a=np.load(BASE/'cases'/(case+'.npz'))
        info=json.loads(str(a['info']))
        actions=a['actions']
        for n,node in PROBES.items():
            i,=[i for i,e in enumerate(info['ends']) if e['member']==n and
                e['side']=='i' and e['node']==node]
            assert not any(info['ends'][i]['released'])
            for j,combo in enumerate(info['cases']):
                force=float(actions[i,j,0])/1000
                ends.append([case,combo,n,round(force,6)])
                if case in (CASES[0],CASES[2]) and combo==C2:
                    q=detail['deployed' if case==CASES[2] else 'accepted']['rows']['gravity']
                    assert abs(q[n]['foot_kip']-force)<1e-6
    assert len(ends)==4*59*len(PROBES)
    stats={}
    for name in PROBES:
        values=[v for _,_,n,v in ends if n==name]
        stats[name]=dict(min=min(values),max=max(values),tension=sum(v<0 for v in values))
    assert stats['E.W3']['tension']==236
    for variant,d in detail.items():
        assert d['residual']<.001
        for tag,row in d['rows'].items():
            for n in ('E.top','W.top'):
                assert len(row[n])==6
            if variant in ('free3','freeBoth'): assert row['E.W3']['foot_kip']==0
            if variant=='freeBoth': assert row['E.clerestory']['foot_kip']==0
    with (OUT/'post-forces.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['run','combination','post_above_loft','axial_at_loft_kip_positive_compression'])
        w.writerows(ends)
    return detail,stats

def build(folder):
    data,rows=compare(folder)
    OUT.mkdir(exist_ok=True)
    geometry=test()
    assert len(geometry['BE W12X16']['new_intersections_in3'])==14
    assert len(geometry['R-W1 W12X16']['lost_contact_gap_in'])==5
    # Recheck the critical major-axis moment with no intermediate restraint
    # assumed along the long bay. This is a bound for one force sample only.
    restraint={}
    for option in ('base','east'):
        key=data[option]['members']['BE'][2]
        m=json.loads((folder/f'{option}-{key}.json').read_text())['members']['BE']
        assert m['Lb']==83
        restraint[option]={lb:round(abs(m['Mz'])/(1000*flexural_capacity(SHAPES[m['section']],50,lb)),4)
                           for lb in (83,265.5)}
    paths,statistics=investigate(folder)
    payload=dict(options=data,fit=geometry,restraint=restraint,posts=POSTS,paths=paths,statistics=statistics)
    with (OUT/'checks.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['trial','run','frame_lb','base_shear_lb','W4_uplift_lb','loft_component_in',
                    'elastic_factor','max_residual','deflection_flags','highest_member','highest_ratio',*KEY])
        w.writerows(rows)
    with (OUT/'members.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['trial','member','section','ratio','run','case','mode','warnings'])
        for option,d in data.items():
            for k,v in d['members'].items(): w.writerow([option,k,*v[:-1],' / '.join(v[-1])])
    (OUT/'results.json').write_text(json.dumps(payload,sort_keys=True,allow_nan=False,indent=1)+'\n')
    print(len(rows),'run summaries,',len(data)*191,'member envelopes')
    print('BE major-axis only',restraint)
    for k,d in data.items():
        print(k,d['lb'],d['peak'],d['worst'],d['drift'],d['stress'])
    publish(payload)


def publish(payload):
    source=(HERE/'page.html').read_text()
    # Keep the interactive copy small. Full envelopes are in the two downloads.
    for option in payload['options'].values():
        visible=(*KEY,'B-N','BE.upper','BWI','B-1','B-1A','B-2')
        option['members']={k:option['members'][k] for k in visible}
    embedded=json.dumps(payload,allow_nan=False,separators=(',',':'))
    assert '</script' not in embedded and source.count('/* RESULTS */')==1
    (OUT/'index.html').write_text(source.replace('/* RESULTS */',embedded))


if __name__=='__main__':
    build(Path(sys.argv[1]))

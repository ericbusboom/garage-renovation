"""Trace end forces under identical loads and test the two east connections."""
from unittest.mock import patch
from screen import c, BASE, Path, sys, json
import numpy as np
from Pynite.Member3D import Member3D

C2='C2 1.2D+1.6L+0.5Lr'
C4='C4 1.2D+1.0W+1.0L+0.5Lr [WX-.pi]'
C3='C3 1.2D+1.6Lr+1.0L'
TESTS={'loft':{'L100':1}, 'roof':{'Lr':1}, 'noLoft':{'D':1.2,'Lr':.5},
       'noWind':{'D':1.2,'L100':1,'Lr':.5}, 'wind':{'WX-.pi':1}}
NAMES={'gravity':C2,'roofHeavy':C3,'dead':'S1 D','withWind':C4,**{k:k for k in TESTS}}
POSTS={'E.W3':'@211.5,185','E.clerestory':'@211.5,71','N-M':'N-M.door.foot',
       'W3':'@-34,185','W2':'@-34,71','W4':'@-34,268','N2':'@211.5,268'}
VARIANTS=('accepted','hinge','free3','freeBoth','deployed')


def trace(folder,variant,openscad):
    original=c.service
    adjust=c.modify
    crane=variant=='deployed'
    tests=dict(TESTS)
    names=dict(NAMES)
    if crane:
        tests.update(noLoft={'D':1.2,'H':1.6,'Lr':.5},noWind={'D':1.2,'H':1,'L100':1,'Lr':.5},
                     wind={'WX+.pi':1})
        names['withWind']=C4.replace('WX-','WX+')
    original_kg=Member3D.kg
    def kg(part,P=0):
        # PyNite uses joint displacements for axial strain. An open axial
        # release makes that difference a gap, so omit geometric stiffness
        # from the released first segment only (small self-weight neglected
        # in this term). Keep its actual elastic stiffness and applied loads.
        if part.Releases[0]:
            assert part.i_node.name in (POSTS['E.W3'],POSTS['E.clerestory'])
            return np.zeros((12,12))
        return original_kg(part,P)
    def modify(b,mode):
        adjust(b,mode)
        if variant=='accepted' or crane:return
        for post in ('E.W3','E.clerestory'):
            key=post+'#0'
            e=b.model.members[key]
            assert not any(e.Releases) and e.i_node.name==POSTS[post]
            assert np.allclose(e.T()[0,:3],[0,1,0])
            # Match the hinge control, then remove the vertical tie at one or
            # both feet. These are bounds only, not unilateral contact elements.
            free=variant=='freeBoth' or (variant=='free3' and post=='E.W3')
            b.model.def_releases(key,Dxi=free,Ryi=True,Rzi=True)

    def save(state,deck,mode,b,r,f):
        from checks import recovery
        m=b.model
        assert r['stable'] and not r['gaps'] and ('H' in r['applied'])==crane
        checks=recovery(b,f)
        residual=max(v['max_eq_residual'] for v in m.study.audit.values())
        resultants=checks['resultant_checks']
        assert residual<.001 and max(v['force_lb'] for v in resultants.values())<.001
        assert max(v['moment_lbin'] for v in resultants.values())<30
        assert len(m.study.audit)==73
        rows={}
        for tag,case in names.items():
            def ends(n):
                for key in b.index[n]:
                    e=m.members[key]
                    parts=list(e.sub_members.values())
                    for node,part,offset in ((e.i_node,parts[0],0),(e.j_node,parts[-1],6)):
                        values=part.f(case)[offset:offset+6,0]
                        yield node,offset,values,part
            row={'vertical_lb':resultants[case]['applied'][1]}
            nm=m.members['N-M#0']
            row['NM_mid_My_kft']=round(float(nm.moment('My',nm.L()/2,case))/12000,6)
            for n,node in POSTS.items():
                foot,=[v for v in ends(n) if v[0].name==node and not v[1]]
                top=max(ends(n),key=lambda v:v[0].Y)
                assert np.allclose(foot[3].T()[0,:3],[0,1,0])
                data=dict(foot_kip=foot[2][0]/1000,head_kip=-top[2][0]/1000,
                        drop_in=-foot[0].DY[case],head_drop_in=-top[0].DY[case],
                        bend_kft=max(abs(v[2][4:]).max() for v in ends(n))/12000)
                row[n]={k:round(float(v),6) for k,v in data.items()}
            for n in ('E.top','W.top'):
                forces=list(ends(n))
                assert all(np.allclose(v[3].T()[1,:3],[0,1,0]) for v in forces)
                row[n]=[dict(y_in=-v.Z,side='j' if i else 'i',moment_kft=round(float(vec[5])/12000,6),
                             shear_kip=round(float(vec[1])/1000,6)) for v,i,vec,_ in forces]
            rows[tag]=row
        if variant=='accepted' or crane:
            baseline=json.loads((BASE/'cases'/f'{state}-5-review.json').read_text())
            for n,v in baseline['members'].items():
                if v['material']=='steel':
                    assert abs(v['dcr']-r['members'][n]['dcr'])<1e-6,n
            for tag,f in [('gravity',C2),('withWind',names['withWind'])]:
                assert m.load_combos[f].factors['L100']==(1.6 if tag=='gravity' else 1.)
            assert abs(rows['loft']['vertical_lb']+41901.9)<.1
            assert r['members']['N-M']['combo']==names['withWind']
        sag={n:c.old.sample(b,n,3.75,247.5)['sag_in'] for n in ('B-1','B-2')}
        result=dict(rows=rows,residual=residual,sag_S2=sag,labels=names,tests=tests,
                    ratios={n:v['dcr'] for n,v in r['members'].items() if n in (*POSTS,'E.top','W.top','BE','B-1','B-2','B-N')})
        (folder/(variant+'-path.json')).write_text(json.dumps(result,allow_nan=False,default=float,indent=1)+'\n')
    with patch.object(c,'service',lambda case:{**original(case),**tests}), \
         patch.object(Member3D,'kg',kg), \
         patch.object(c,'save',save),patch.object(c,'modify',modify):
        c.run('deployed' if crane else 'stowed','5','review',openscad)


if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument('folder',type=Path)
    p.add_argument('variant',choices=VARIANTS)
    p.add_argument('--openscad',default='/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD')
    a=p.parse_args()
    a.folder.mkdir(parents=True,exist_ok=True)
    trace(**vars(a))

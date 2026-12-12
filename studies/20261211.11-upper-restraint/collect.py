"""Recover study 10 and condense the rest of the garage at the 16 girder nodes."""
from pathlib import Path
import sys, json
from unittest.mock import patch
import numpy as np
from scipy.sparse.linalg import splu
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'20261211.10-east-transfer'))
import transfer as t
from transfer import c, U, RW, PRIMARY, R2, C3, AN, SHAPES, W
BASE=t.OUT
OUT=t.ROOT/'viz'/HERE.name
CASES=PRIMARY+(R2,)
N=32

def collect(folder,tag,seat=False,roll=False,points=False):
    real=c.run
    build=t.layout
    posts=t.P.copy()
    def layout(cap,f,trial,option):
        f=build(cap,f,trial,option)
        if seat:
            for post,(lo,mid) in posts.items():
                name=post+'.seat'
                point=f.nodes[mid]
                rise=SHAPES[W].d/2+.5
                f.nodes[name]=dict(x=point['x'],y=point['y'],z=point['z']+rise,support=False,members=[])
                f.segments=[(m,name if m==post and i==mid else i,j) for m,i,j in f.segments]
                f.members[post]['nodes'][0]=name
                f.links.append((mid,name,'Rigid seat offset to pin at top of bearing envelope'))
                f.pinned_ends.remove((post,mid))
                f.pinned_ends.append((post,name))
                f.unbraced_length_overrides[post]=f.member_length(post)
                t.P[post]=(lo,name)
            cap.update_incidence()
        return f
    def capture(state,deck,mode,b,r,f):
        m=b.model
        assert r['stable'] and r['second_order'] and not r['gaps']
        assert r['members'][U]['section']==W and r['members'][RW]['section']==W
        assert len(m.study.audit)==69
        combos=[k for k in m.load_combos if k.startswith(('C','S'))]
        assert len(combos)==68 and sum(k.startswith('C') for k in combos)==59
        parts=[p for k in b.index[U] for p in m.members[k].sub_members.values()]
        parts.sort(key=lambda e:-e.i_node.Z)
        assert len(parts)==15 and all(e.j_node==a.i_node for e,a in zip(parts,parts[1:]))
        nodes=[e.i_node for e in parts]+[parts[-1].j_node]
        names=[n.name for n in nodes]
        pts=np.array([(n.X,n.Y,n.Z) for n in nodes])
        assert names[0]==t.END[0] and names[-1]==t.END[1]
        print('Ports',names,'points',pts[[0,-1]],flush=True)
        # Retain all 6 DOFs per girder station. Kenv is the stiffness
        # delivered by the rest of the building with all girder elements removed.
        ports=np.array([6*n.ID+i for n in nodes for i in range(6)])
        free=np.array(m.study.free)
        assert set(ports)<=set(free)
        other=np.setdiff1d(free,ports)
        K=m.study.K
        oo=splu(K[other,:][:,other].tocsc())
        po=K[ports,:][:,other]
        proj=oo.solve(po.T.toarray())
        condensed=K[ports,:][:,ports].toarray()-po@proj
        beam=np.zeros_like(condensed)
        ke=[]
        for j,e in enumerate(parts):
            ke.append(e.Ke())
            beam[6*j:6*j+12,6*j:6*j+12]+=ke[-1]
        env=condensed-beam
        print('asymmetry',abs(env-env.T).max(),'eigs',np.linalg.eigvalsh((env+env.T)/2)[:5],flush=True)
        env=(env+env.T)/2
        print('Axis',parts[0].T()[:3,:3], 'node loads',nodes[1].NodeLoads[:4],
              'example girder loads',parts[0].DistLoads,flush=True)
        assert not any(e.PtLoads for e in parts)
        data={k:[] for k in ['drive','fixed','elastic','d','trace','forces','raf','residual','links']}
        lenses=np.array([e.L() for e in parts])
        for lc in combos:
            loads=(m.P(lc)-m.FER(lc)).ravel()
            drive=loads[ports]-proj.T@loads[other]
            direct=m.study.lu.solve(loads[free])
            elastic=np.zeros(len(loads))
            elastic[free]=direct
            de=elastic[ports]
            res=condensed@de-drive
            d=m.D(lc).ravel()[ports]
            data['residual'].append(max(abs(res)))
            data['drive'].append(drive)
            data['fixed'].append([e.fer(lc).ravel() for e in parts])
            data['elastic'].append(de)
            data['d'].append(d)
            data['forces'].append([e.f(lc).ravel() for e in parts])
            data['trace'].append([np.stack([e.axial_array(N+1,lc)[1],e.moment_array('Mz',N+1,lc)[1],
                                         e.moment_array('My',N+1,lc)[1],e.shear_array('Fy',N+1,lc)[1],
                                         np.full(N+1,e.f(lc)[3,0])],axis=-1) for e in parts])
            ends=[]
            links=[]
            for i in range(1,13):
                e,=[a for k in b.index['LT.R%02d'%i] for a in m.members[k].sub_members.values()]
                assert e.i_node.name==f'LT.rafter.{i}.high'
                ends.append(e.F(lc).ravel())
                arm,=[a for a in m.members.values() if {a.i_node.name,a.j_node.name}=={e.i_node.name,f'LT.beam.{i}.high'}]
                off=0 if arm.i_node.name==f'LT.beam.{i}.high' else 6
                links.append(list(arm.sub_members.values())[0].F(lc).ravel()[off:off+6])
            data['raf'].append(ends)
            data['links'].append(links)
        print('Peak elastic residual',max(data['residual']),flush=True)
        assert max(data['residual'])<.01
        # No distributed torsional load. PyNite's torque-array routine returns
        # None for this solution type. Use the local constant end action.
        assert max(abs(e[3]+e[9]) for forces in data['forces'] for e in forces)<.001
        data['trace']=np.asarray(data['trace'],dtype=float)
        assert np.isfinite(data['trace']).all()
        data.update(parts=names,coords=pts,env=env,beam=beam,ke=ke,T=[e.T() for e in parts],lengths=lenses,
                    combos=combos,tag=tag,dcr=r['members'][U]['dcr'],peak=r['members'][U]['combo'],
                    audit=max(v['max_eq_residual'] for v in m.study.audit.values()),
                    support_count=len(r['reactions']),rw_dcr=r['members'][RW]['dcr'])
        if seat:
            eq=t.recovery(b,f)
            assert max(a['force_lb'] for a in eq['resultant_checks'].values())<.001
            assert max(a['moment_lbin'] for a in eq['resultant_checks'].values())<30
            feet={}
            for post in posts:
                main=m.members[b.index[post][0]]
                assert np.allclose(list(main.sub_members.values())[0].T()[2,:3],[0.,0.,1.])
                assert main.Releases[4] and bool(main.Releases[5])!=roll
            for post,(lo,mid) in posts.items():
                assert post not in f.nodes[mid]['members']
                assert abs(m.nodes[post+'.seat'].Y-m.nodes[mid].Y-6.6)<1e-6
                feet[post]={lc:t.end(b,post,True,lc) for lc in combos}
                assert max(abs(x) for v in feet[post].values() for x in v[4:5 if roll else 6])<.01
            detail=dict(members=r['members'],feet=feet,checks=eq['resultant_checks'],
                        supports=eq['support_cases'],sag=t.floor_service(b,'B-2'))
            (folder/(tag+'.json')).write_text(json.dumps(detail,default=float,allow_nan=False))
        np.savez_compressed(folder/(tag+'.npz'),**data)
        print('Saved',tag,flush=True)
    def relay(*a,**kw):
        modify=c.modify
        def connection(b,mode):
            modify(b,mode)
            if roll:
                for post in posts:
                    key=b.index[post][0]
                    m=b.model
                    el=m.members[key]
                    assert el.i_node.name==post+'.seat'
                    assert list(el.Releases)==[False]*4+[True,True]+[False]*6
                    m.def_releases(key,Ryi=True)
        with patch.object(c,'save',capture),patch.object(c,'modify',connection):
            real(*a,**kw)
    def capture_points(m,*a,**kw):
        # Rebuild the load input without doing a second solution. Separate
        # nodal earthquake inertia at girder nodes from the adjoining frame.
        ids=[n.ID for n in sorted(m.nodes.values(),key=lambda n:-n.Z)
             if n.name.startswith('LT.beam.') and n.name.endswith('.high')
             or n.name in (t.END+[x[1] for x in posts.values()])]
        assert len(ids)==16
        combos=[k for k in m.load_combos if k.startswith(('C','S'))]
        forces=np.array([m.P(lc).reshape(-1,6)[ids] for lc in combos])
        np.savez(folder/(tag+'-point.npz'),forces=forces,combos=combos)
        print('Nodal loads',tag,flush=True)
        raise c.Finished
    with patch.object(c,'run',relay),patch.object(t,'layout',layout),patch.dict(t.P,posts), \
         patch.object(c,'step',capture_points if points else c.step):
        try:
            t.run(folder,'match19',tag,'/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD')
        except ValueError as error:
            if not (points and str(error).strip()=='Finished:' and (folder/(tag+'-point.npz')).exists()):raise

if __name__=='__main__':
    folder=Path(sys.argv[1])
    roll='--roll' in sys.argv
    seat='--seat' in sys.argv or roll
    if seat:folder=folder/('roll' if roll else 'seat')
    folder.mkdir(parents=True,exist_ok=True)
    for tag in [v for v in sys.argv[2:] if v not in ('--seat','--roll','--points')] or CASES:
        assert tag in CASES
        collect(folder,tag,seat,roll,'--points' in sys.argv)

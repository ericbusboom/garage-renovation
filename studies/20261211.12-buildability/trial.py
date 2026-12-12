"""Connection and section trials for the independent loft. Solver units lb, in, rad."""
from pathlib import Path
import json,sys
from dataclasses import dataclass, asdict, replace
from unittest.mock import patch
import numpy as np
from scipy.sparse import csc_matrix

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'20261211.11-upper-restraint'))
from collect import t,c,U,RW,SHAPES,AN,PRIMARY,R2,W,N,BASE
from restraint import elastic_grid,cb,E,G,CW,s,FY
from screen import POSTS,RIM
from iterate import System
from checks import recovery

OUT=t.ROOT/'viz'/HERE.name
CASES=PRIMARY+(R2,)
POST=('E.clerestory','E.W3')
HEAVY='HSS5X5X1/4'
THIN='HSS5X5X3/16'
# Project workbook sheet 2, US labels. Nominal line weights differ from
# A times density for design-thickness HSS. Keep them separate in takeoff.
for name,values in [(HEAVY,(.233,4.3,16.,25.8,7.61,6.41,1.93,15.62)),
                    (THIN,(.174,3.28,12.6,19.9,5.89,5.03,1.96,11.97))]:
    wall,area,I,J,Z,S,r,w=values
    SHAPES[name]=c.sections.Section(name,'HSS',5,5,wall,area,I,I,J,Z,Z,S,S,r,r,w,
                                    (5-3*wall)/wall<=1.12*np.sqrt(E/FY))
TAB=3.             # face to bolt center
OFF=2.5+TAB
RISE=6.6
STUDY={'standard':(), 'selected':tuple(n for n in POSTS if n not in
      ('S3','W1','N2','W4','E.clerestory','E.W3')), 'all':POSTS}
@dataclass(frozen=True)
class Trial:
    omit:bool=False
    rim:str='W8X24'
    tubes:str='standard'
    seat:float=2e6       # lb-in/rad, each bending rotation
    yaw:float=2e6        # about the post axis
    tab:float=1.         # fraction of elastic strip estimate
    warp:bool=True
    slip:float=1.0       # scaling of tab in-plane translation stiffness
    head:float=0.        # zero keeps original head. Otherwise spring stiffness
    raf:float=0.
    fit:bool=False
    face:float=0.
    backing:float=0.
    compact:bool=False
    endbend:float=0.
    roofset:tuple=RIM

    def overrides(self):
        return {**dict.fromkeys(STUDY[self.tubes],THIN),**dict.fromkeys(self.roofset,self.rim),
                **(dict.fromkeys(POST,SMALL) if self.compact else {})}

TRIALS={}
for omit,name in [(False,'pair'),(True,'one')]:
    a=Trial(omit=omit)
    TRIALS[name]=a
    for key,d in [('soft',dict(seat=2e5,yaw=2e5,tab=.1,slip=.1)),
                  ('stiff',dict(seat=2e7,yaw=2e7,tab=3)),
                  ('pin',dict(seat=0.,yaw=0.)),
                  ('noWarp',dict(warp=False)),('head',dict(head=1e6)),
                  ('rim',dict(rim='W8X18')),('thin',dict(tubes='selected')),
                  ('light',dict(rim='W8X18',tubes='selected')),
                  ('all',dict(rim='W8X18',tubes='all')),
                  ('15',dict(rim='W8X15',tubes='selected'))]:
        TRIALS[name+'-'+key]=replace(a,**d)

# Use top-aligned perimeter rails and flexible post heads for the final alternatives.
for name,props in [('build',{}),('same',dict(tubes='standard')),('lean',dict(rim='W8X15')),
                   ('walls',dict(tubes='all')),('keep',dict(rim='W8X24',tubes='standard')),
                   ('spring',dict(seat=2e5,yaw=2e5,head=2e5,tab=.1,slip=.1,raf=500.)),
                   ('firm',dict(seat=2e7,yaw=2e7,head=2e7,tab=1.,raf=1e6,endbend=2e5)),
                   ('hinge',dict(seat=0.,yaw=0.)),('bare',dict(raf=10.,tab=.03,slip=.1)),
                   ('torsion',dict(warp=False)),('single',dict(omit=True))]:
    TRIALS[name]=replace(Trial(rim='W8X18',tubes='selected',fit=True,
                               head=2e6,raf=2e4,tab=.35),**props)

# Include the tube face in series at four simple ends. Reduce bending
# transfer at the heads relative to a direct tie and test the entire path.
for key,root,fac in [('shop','build',2.),('uniform','same',2.),('give','spring',1.),
                     ('rigid','firm',4.),('economy','lean',2.),('thin','walls',2.),
                     ('unseat','hinge',2.),('noPost','single',2.),('softRoof','bare',1.),
                     ('noWarp','torsion',2.),('stock','keep',2.)]:
    TRIALS[key]=replace(TRIALS[root],face=fac)

WIDTH,HEIGHT=3.625,10.5
for key,stem in [('repeat','shop'),('equal','uniform'),('light','economy'),('flex','give'),
                 ('strong','rigid'),('open','noPost'),('weak','softRoof'),('pinned','unseat'),
                 ('classic','noWarp'),('reference','stock'),('minimum','thin')]:
    TRIALS[key]=replace(TRIALS[stem],backing=.5)

TRIALS['clearance']=replace(TRIALS['repeat'],rim='W8X24')
SMALL='HSS4X4X1/4'
SHAPES[SMALL]=c.sections.Section(SMALL,'HSS',4,4,.233,3.37,7.8,7.8,12.8,
                                4.69,4.69,3.9,3.9,1.52,1.52,12.21,True)
for key,stem in [('square','repeat'),('squareFlex','flex'),('squareLight','light'),
                 ('squareEqual','equal')]:
    TRIALS[key]=replace(TRIALS[stem],compact=True)

def nodes(f,name):
    order=c.frame._ordered(f,[(i,j) for k,i,j in f.segments if k==name])
    return [i for i,j in order]+[order[-1][1]]

def split(f,mark,old,new,xyz):
    assert new not in f.nodes
    f.nodes[new]=dict(zip('xyz',map(float,xyz)),members=[],support=False)
    f.segments=[(k,new if k==mark and i==old else i,new if k==mark and j==old else j)
                for k,i,j in f.segments]
    f.members[mark]['nodes']=[new if n==old else n for n in f.members[mark]['nodes']]
    f.pinned_ends=[(k,n) for k,n in f.pinned_ends if k!=mark or n!=old]

def arrangetrial(cap,f,a):
    joints=[]
    for mark,sec in {**dict.fromkeys(POSTS,HEAVY),**a.overrides()}.items():
        if mark in f.members:f.section_of[mark]=SHAPES[sec]
    if a.fit:
        diff=SHAPES[a.rim].d-SHAPES['W8X24'].d
        if diff:
            for mark in ('Cross W girder','Cross E girder'):
                ns=nodes(f,mark)
                for parent in (ns[0],ns[-1]):
                    child=parent+' rail'
                    released=(mark,parent) in f.pinned_ends
                    split(f,mark,parent,child,f.xyz(parent))
                    if released:f.pinned_ends.append((mark,child))
                    joints.append((mark,parent,child,'rail'))
            for name in set(n for mark in RIM for n in nodes(f,mark)):
                f.nodes[name]['z']-=diff/2
            for n in f.nodes:
                if n.startswith('Fascia at ') and n.endswith(' underside'):
                    f.nodes[n]['z']-=diff
    for mark in POST:
        if mark not in f.members:continue
        mid=t.P[mark][1]
        assert nodes(f,mark)[0]==mid
        point=np.array(f.xyz(mid))
        split(f,mark,mid,mark+'.seat',point+[0,0,RISE])
        joints.append((mark,mid,mark+'.seat','base'))
        t.P[mark]=(t.P[mark][0],mark+'.seat')
        if a.head:
            top=nodes(f,mark)[-1]
            joints.append((mark,top.removesuffix(' underside'),top,'head'))
        f.unbraced_length_overrides[mark]=f.member_length(mark)
    for mark in (U,RW):
        ns=nodes(f,mark)
        f.unbraced_length_overrides[mark]=f.member_length(mark)
        for n,adj,side in [(ns[0],ns[1],'i'),(ns[-1],ns[-2],'j')]:
            xyz=np.array(f.xyz(n))
            vec=np.array(f.xyz(adj))-xyz
            name=mark+'.tab.'+side
            split(f,mark,n,name,xyz+vec*OFF/np.linalg.norm(vec[:2]))
            joints.append((mark,n,name,'tab'))
    cap.update_incidence()
    f.joints=joints
    return f

def skew(v):
    x,y,z=v
    return np.array([[0,-z,y],[z,0,-x],[-y,x,0]])

def couplings(b,a):
    m=b.model
    nd=6*len(m.nodes)
    K=csc_matrix((nd,nd))
    b.conn={}
    for mark,parent,child,kind in b.frame.joints:
        u,v=m.nodes[parent],m.nodes[child]
        xyz=lambda n:np.array([n.X,n.Y,n.Z])
        lever=xyz(v)-xyz(u)
        B=np.zeros((6,nd))
        B[:,6*u.ID:6*u.ID+6]=-np.eye(6)
        B[:,6*v.ID:6*v.ID+6]=np.eye(6)
        B[:3,6*u.ID+3:6*u.ID+6]=skew(lever)
        if kind=='rail':
            diag=[1e8]*3+[1e8]*3
        elif kind in ('lean','shoe'):
            # High-end links transfer vertical load. Exercise horizontal
            # compliance at both rafter groups independently of the deck.
            diag=[a.raf,5e6,a.raf,1e6,1e6,1e6]
        elif kind=='tab':
            # Couple at the web bolt line. Vertical and axial forces
            # transfer with finite slip. A cantilever plate strip gives
            # the normal and roll scales. End bending can rotate freely.
            h,th=9.,.375
            arm=TAB-a.backing
            normal=a.tab*E*h*th**3/(4*arm**3)
            roll=normal*h**2/12
            e=m.members[b.index[mark][0]]
            B=np.kron(np.eye(2),e.T()[:3,:3])@B
            axial=vertical=5e6*a.slip
            if a.face:
                # One-way strips spanning between tube sidewalls. End
                # fixity bracket of 1 to 4, excluding corner radii.
                wall=SHAPES[THIN if a.tubes=='all' else HEAVY].t
                k=a.face*48*E*h*wall**3/12/(5-2*wall)**3
                axial=1/(1/axial+1/k)
                if a.backing:
                    # Strip bending in the pad plus two short edge strips
                    # of the HSS face in series. Use the loaded tab height.
                    edge=(5-wall-WIDTH)/2
                    pad=a.face*48*E*h*a.backing**3/12/WIDTH**3
                    sides=2*3*E*h*wall**3/12/edge**3
                    k=1/(1/pad+1/sides)
                    axial=1/(1/(5e6*a.slip)+1/k)
                vertical=1/(1/vertical+arm**2/(k*h*h/12))
            diag=[axial,vertical,normal,roll,a.endbend,a.endbend]
        else:
            # Post connection measured at the seat, including offset.
            # Express local x up the post, y west and z south.
            e=m.members[b.index[mark][0]]
            assert np.allclose(e.T()[:3,:3],[[0,1,0],[-1,0,0],[0,0,1]])
            B=np.kron(np.eye(2),e.T()[:3,:3])@B
            diag=[2e7,5e6,5e6]+([a.yaw,a.seat,a.seat] if kind=='base' else [a.head]*3)
        B=csc_matrix(B)
        K+=B.T@B.multiply(np.array(diag)[:,None])
        b.conn[child]=(B,np.array(diag))
    if a.warp:
        for mark,d in b.torsion.items():
            K+=d['V'].T@csc_matrix(d['addition'])@d['V']
    return K

def torsion(b,mark,n=3):
    # Replace the St Venant bar term with a condensed free-warping beam.
    m=b.model
    el=[x for key in b.index[mark] for x in m.members[key].sub_members.values()]
    assert all(e.j_node==f.i_node for e,f in zip(el,el[1:]))
    assert all(abs(e.T()-el[0].T()).max()<1e-9 for e in el)
    assert not any(any(e.Releases) for e in el)
    line=[e.i_node for e in el]+[el[-1].j_node]
    lengths=np.array([e.L() for e in el])
    V=np.zeros((len(line),6*len(m.nodes)))
    for j,node in enumerate(line):V[j,6*node.ID+3:6*node.ID+6]=el[0].T()[0,:3]
    M=len(el)*n
    grid=elastic_grid(lengths,n)[0]
    ids=np.ravel([[4*j+2,4*j+3] for j in range(M+1)])
    block=grid[np.ix_(ids,ids)]
    keep=2*n*np.arange(len(line))
    free=np.setdiff1d(np.arange(len(ids)),keep)
    z=np.linalg.solve(block[np.ix_(free,free)],block[np.ix_(free,keep)])
    transform=np.zeros((len(ids),len(line)))
    transform[keep]=np.eye(len(line))
    transform[free]=-z
    A=np.diff(np.eye(len(line)),axis=0)
    bar=A.T@np.diag(G*s.J/lengths)@A
    full=transform.T@block@transform
    addition=(full+full.T)/2-bar
    assert np.linalg.eigvalsh(addition)[0]>-.001
    assert np.max(abs(addition@np.c_[np.ones(len(line)),np.r_[0.,np.cumsum(lengths)]]))<.02
    return dict(V=csc_matrix(V),lengths=lengths,el=el,addition=addition,T=transform,n=n,full=full)

def install(b,a):
    m=b.model
    # The existing vertical roof arm passes directly through each rail
    # end. Start it on the rail so PyNite cannot create a second arm
    # across the same 0.105 in eccentricity during automatic subdivision.
    for mark,parent,child,kind in b.frame.joints:
        if kind!='rail':continue
        arm,=[e for e in m.members.values() if e.i_node.name==parent and
              e.j_node.name.startswith('Cap node ') and e.material.name=='link']
        arm.i_node=m.nodes[child]
    if a.raf:
        for key,el in list(m.members.items()):
            if el.material.name!='link':continue
            i,j=el.i_node.name,el.j_node.name
            if i.startswith('LT.beam.') and i.endswith('.high'):
                b.frame.joints.append(('LT',i,j,'lean'))
            if j.startswith('RW1.seat@') and i.endswith('.RW1'):
                b.frame.joints.append(('RS',j,i,'shoe'))
        assert sum(k[3] in ('lean','shoe') for k in b.frame.joints)==17
    # Replace each rigid arm once, including the post heads. Model stiffness
    # is checked after addition of external links, including formerly free DOFs.
    for mark,parent,child,kind in b.frame.joints:
        if kind in ('lean','shoe','head'):
            item,=[k for k,e in m.members.items() if {e.i_node.name,e.j_node.name}=={parent,child}]
            assert m.members[item].material.name=='link'
            m.delete_member(item)
    old=m.Ke
    def stiffness(*args,**kwargs):
        if a.fit:kwargs['check_stability']=False
        raw=old(*args,**kwargs)
        if not hasattr(b,'connections'):
            small=[(k,x.L()) for k,v in m.members.items() for x in v.sub_members.values() if x.L()<.5]
            print('Short elements',small,flush=True)
            b.torsion={k:torsion(b,k) for k in (U,RW)}
            b.connections=couplings(b,a)
            rigid=np.zeros((raw.shape[0],6))
            for v in m.nodes.values():
                sl=slice(6*v.ID,6*v.ID+6)
                rigid[sl]=np.eye(6)
                rigid[sl.start:sl.start+3,3:]=-skew([v.X,v.Y,v.Z])
            assert abs(b.connections@rigid).max()<.01
        total=raw+b.connections
        assert np.min(total.diagonal())>0
        return total
    m.Ke=stiffness

def extended(m,case,p,fer,free,fixed,d2,*args,**kwargs):
    """Very soft floors need more fixed-point steps. Same load and tolerance."""
    from scipy.sparse.linalg import splu,eigsh
    assert not np.any(d2)
    if not hasattr(m,'study'):m.study=System(m,case,free)
    sysm=m.study
    rhs=(p-fer).ravel()
    try:
        return sysm.solve(m,case,rhs,fixed,d2)
    except RuntimeError as exc:
        if 'No P-delta convergence' not in str(exc):raise
    d=np.zeros(sysm.K.shape[0])
    d[free]=sysm.lu.solve(rhs)
    kg=sysm.geometric(d)[free,:][:,free]
    eig=eigsh(-kg,k=1,M=sysm.k,Minv=sysm.inverse,which='LA',v0=sysm.start,
              return_eigenvectors=False,tol=1e-6)[0]
    factor=1/float(eig) if eig>0 and case.startswith('C') else None
    for it in range(1,161):
        K=(sysm.k+kg).tocsc()
        imbalance=rhs-sysm.k@d[free]-kg@d[free]
        correction=splu(K).solve(imbalance)
        delta=abs(correction).max()
        # Iterate on residual, with relaxation to suppress a two-cycle.
        if delta<3e-8 and abs(imbalance).max()<.001:
            n=d[free]
            break
        d[free]+=.5*correction
        kg=sysm.geometric(d)[free,:][:,free]
    else:raise RuntimeError('No convergence at 160 steps for '+case)
    err=abs(sysm.k@d[free]+kg@d[free]-rhs).max()
    assert err<.002
    c.Analysis._store_displacements(m,n[:,None],d2,free,fixed,m.load_combos[case])
    m.solution='P-Delta'
    sysm.audit[case]=dict(steps=it,elastic_factor=factor,max_eq_residual=err)
    print('Extended',case,it,err)

def run(folder,key,tag):
    a=TRIALS[key]
    name='one19' if a.omit else 'match19'
    t.COMMON[name]={RW:W}
    t.TESTS[name]=t.Test(W,mode='omit' if a.omit else 'clear',b2=True)
    real=c.run
    original=t.layout
    def layout(cap,f,x,option):
        return arrangetrial(cap,original(cap,f,x,option),a)
    def relay(*args,**kw):
        modify=c.modify
        def modify2(b,mode):
            modify(b,mode)
            # Restore nominal self weight of catalogued five-inch HSS
            # above the reduced wall properties used for stiffness.
            for n in POSTS:
                if n in b.index:
                    q=b.frame.section_of[n]
                    for el in b.index[n]:
                        b._dist(el,'FY',-(q.weight/12-q.A*.2836),'D')
            for node in b.frame.joints:
                if node[3]=='tab' and node[0]==RW:
                    b._point(node[1],'FY',-25.,'D')
            install(b,a)
        def capture(state,deck,mode,b,r,f):
            record(folder,key,tag,b,r,f,a)
        with patch.object(c,'modify',modify2),patch.object(c,'save',capture):
            real(*args,**kw)
    with patch.object(c,'run',relay),patch.object(t,'layout',layout),patch.dict(t.P,t.P.copy()):
        with patch.object(c,'step',extended):
            t.run(folder,name,tag,'/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD')

def record(folder,key,tag,b,r,f,a):
    m=b.model
    assert r['stable'] and r['second_order'] and not r['gaps']
    assert len(m.study.audit)==69 and len(r['reactions'])==12
    combo=[k for k in m.load_combos if k.startswith(('C','S'))]
    assert len(combo)==68 and len([k for k in combo if k.startswith('C')])==59
    d=np.array([m.D(k).ravel() for k in combo])
    eq=recovery(b,f)
    audit=dict(residual=max(v['max_eq_residual'] for v in m.study.audit.values()),
               factor=min(v['elastic_factor'] for v in m.study.audit.values() if v['elastic_factor']),
               force=max(v['force_lb'] for v in eq['resultant_checks'].values()),
               moment=max(v['moment_lbin'] for v in eq['resultant_checks'].values()))
    assert audit['residual']<.002 and audit['force']<.002 and audit['moment']<40,audit
    joints={k:dict(diag=g,delta=d@B.T,actions=(d@B.T)*g) for k,(B,g) in b.conn.items()}
    info=dict(option=key,tag=tag,inputs=asdict(a),combos=combo,audit=audit,members=r['members'],
              seat=f.joints,connections=joints,drift=eq['level_response'],bases=eq['support_cases'],
              flags=r['deflection_violations'],seismic=r['seismic'],r=r['reactions'],
              spans={k:t.floor_service(b,k) for k in ('B-1','B-1A','B-2','BE')},
              chords={k:t.chord(b,k) for k in (RW,U,'E.top','W.top')},
              cap=r['cap_service_vertical_in'])
    out=folder/(key+'_'+tag)
    for mark,v in b.torsion.items():
        el=v['el']
        trace=np.array([[np.stack([e.axial_array(N+1,k)[1],e.moment_array('Mz',N+1,k)[1],
                             e.moment_array('My',N+1,k)[1],e.shear_array('Fy',N+1,k)[1],
                             e.shear_array('Fz',N+1,k)[1]],axis=-1) for e in el] for k in combo])
        ends=np.array([[e.f(k).ravel() for e in el] for k in combo])
        line=[e.i_node for e in el]+[el[-1].j_node]
        ports=np.array([n.ID*6+i for n in line for i in range(6)])
        free=np.array(m.study.free)
        other=np.setdiff1d(free,ports)
        K=m.study.K
        from scipy.sparse.linalg import splu
        oo=splu(K[other,:][:,other].tocsc())
        po=K[ports,:][:,other]
        condensed=K[ports,:][:,ports].toarray()-po@oo.solve(po.T.toarray())
        rot=np.kron(np.eye(len(line)),el[0].T()[:6,:6])
        np.savez_compressed(str(out)+'_'+mark+'.npz',trace=trace,angles=d@v['V'].T,lengths=v['lengths'],
                T=v['T'],n=v['n'],full=v['full'],ends=ends,cond=rot@condensed@rot.T,
                nodes=[n.name for n in line],local=d[:,ports]@rot.T)
    def enc(x):
        if isinstance(x,np.ndarray):return x.tolist()
        if isinstance(x,np.generic):return x.item()
        raise TypeError(type(x))
    out.with_suffix('.json').write_text(json.dumps(info,default=enc,allow_nan=False))
    print('DONE',key,tag,audit,flush=True)

if __name__=='__main__':
    folder=Path(sys.argv[1])
    for tag in sys.argv[3:] or CASES:run(folder,sys.argv[2],tag)

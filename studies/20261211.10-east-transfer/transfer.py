"""S3 to N2 transfer tests. Same accepted support, floor, roof and crane datums."""
from pathlib import Path
import json,sys,argparse
from unittest.mock import patch
import numpy as np
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'20261211.09-independent-loft'))
from loft import c,service as floor_service,C2,S1,S2,S6,SHAPES,PRIMARY,R2,BASE,ACCEPTED,ROOT,SCHEDULE,recovery
from dataclasses import dataclass,asdict
OUT=ROOT/'viz'/HERE.name
AN=c.roof_fascia.roof.analysis
U,L='BE.upper','BE.lower'
W='W12X19'
P={'E.clerestory':('@211.5,71','BE.small@71.0'),'E.W3':('@211.5,185','BE.small@185.0')}
FOOT=['@211.5,3','@211.5,71','@211.5,128','@211.5,185','@211.5,268']
END=['BE.small@2.5','BE.small@268.0']
TRACE='D+roof without floor live'
C3='C3 1.2D+1.6Lr+1.0L'
# US rows of the project's AISC Shapes v16 database. Strong axis vertical.
BOX8,BOX10='HSS8X3X.250','HSS10X3X.250'
SHAPES={**SHAPES,
 BOX8:c.sections.Section(BOX8,'HSS',3,8,.233,4.77,7.49,35.5,20.8,5.7,11.5,4.99,8.88,1.25,2.73,17.32,True),
 BOX10:c.sections.Section(BOX10,'HSS',3,10,.233,5.70,9.28,63.6,27.6,6.99,16.7,6.19,12.7,1.28,3.34,20.72,True)}

@dataclass(frozen=True)
class Test:
    size:str=W
    mode:str='clear'
    b2:bool=False
    moment:bool=False
    lower:str=''
    diagonal:bool=False
    endfix:bool=False

TESTS={
'accepted':Test('W6X8.5','split'),
'heavy':Test(W,'split'),
'clear16':Test(),
'clear':Test(b2=True),
'frame':Test(b2=True,moment=True),
'tie':Test(mode='tie'),
'rigid':Test(mode='tie',moment=True),
'pair':Test(lower=W),
'brace':Test(b2=True,diagonal=True),
'clear12':Test('W12X16',b2=True),
'clear8':Test('W8X24',b2=True),
'light8':Test('W8X18',b2=True),
'mid8':Test('W8X21',b2=True),
'tie8':Test('W8X24',mode='tie'),
'tube8':Test(BOX8,b2=True),
'tube10':Test(BOX10,b2=True),
'portal':Test(b2=True,moment=True,endfix=True),
'bracedTie':Test(mode='tie',diagonal=True),
'omit8':Test(BOX8,mode='omit',b2=True),
'omit10':Test(BOX10,mode='omit',b2=True),
'suspend8':Test(BOX8,mode='suspend'),
'suspend10':Test(BOX10,mode='suspend'),
'suspend12':Test(W,mode='suspend'),
'w13':Test('W8X13',b2=True),
'w15':Test('W8X15',b2=True),
}
# W12 packages. Hold R-W1 and BE.upper roof bearings at their original elevations.
RW='R-W1'
NARROW='W12X16'
COMMON={
 'match16':{RW:NARROW},
 'match19':{RW:W},
 'simple19':{RW:W},
 'ring19':{RW:W,'BE':W},
 'all16':{RW:NARROW,'BE':NARROW},
 'all19':{k:W for k,s in SCHEDULE.items() if s.startswith(('W12','W14'))},
 'web19':{RW:W},
}
for key,sections in COMMON.items():
    TESTS[key]=Test(sections[RW],b2=key!='all16',diagonal=key=='web19')
CASES={n:PRIMARY+(R2,) for n in TESTS}

def add(f,name,nodes,s,group):
    f.members[name]=dict(nodes=[nodes[0],nodes[-1]],group=group,material='steel')
    f.segments.extend((name,i,j) for i,j in zip(nodes,nodes[1:]))
    f.section_of[name]=s

def common(f,n):
    for name,size in COMMON[n].items():
        f.section_of[name]=SHAPES[size]
    # Equal depths and top surfaces mean one work point at S3. Eliminate
    # the old short post element between the two girder centerlines.
    joint=END[0]
    old='@211.5,3,147.355'
    rw=f.members[RW]
    assert old in rw['nodes'] and old in f.nodes
    f.segments.remove(('S3',old,joint))
    def node(x):return joint if x==old else x
    f.segments=[(k,node(a),node(b)) for k,a,b in f.segments]
    rw['nodes']=[node(x) for x in rw['nodes']]
    f.pinned_ends=[(k,node(a)) for k,a in f.pinned_ends]
    if n=='simple19':
        f.pinned_ends.extend((RW,a) for a in rw['nodes'] if (RW,a) not in f.pinned_ends)
    points={p for k,a,b in f.segments if k==RW for p in (a,b)}
    assert len(points)==7 and joint in points
    del f.nodes[old]
    for p in points:f.nodes[p]['z']=f.xyz(joint)[2]
    assert max(abs(f.xyz(p)[2]+f.section_of[RW].d/2-161.91644277) for p in points)<1e-6

def layout(cap,f,t,option):
    old=f.section_of[U]
    if t.size=='W6X8.5':return f
    s=SHAPES[t.size]
    f.section_of[U]=s
    if t.b2:f.section_of['B-2']=SHAPES[W]
    # Keep the upper surface exactly fixed. Retain the work points of the twelve
    # lean-to rafters, adjusting their link eccentricities to the new centroid.
    top={n:f.xyz(n)[2]+old.d/2 for k,i,j in f.segments if k==U for n in (i,j)}
    for n,z in top.items():
        f.nodes[n]['z']=z-s.d/2
        assert abs(f.xyz(n)[2]+s.d/2-z)<1e-7
    assert len(top)==16
    # The existing beam is broken at both posts. For the transfer options,
    # remove the two lower stubs completely and run one continuous girder.
    if t.mode!='split':
        f.pinned_ends=[(m,n) for m,n in f.pinned_ends if m!=U]
        if not t.endfix:f.pinned_ends.extend((U,n) for n in END)
        f.unbraced_length_overrides[U]=f.member_length(U)
        for post,(lo,mid) in P.items():
            oldnode='BE.upper@'+lo.split(',')[1]
            f.segments.remove((post,lo,oldnode))
            f.segments.remove((post,oldnode,mid))
            if post=='E.W3' and t.mode in ('omit','suspend'):
                if t.mode=='suspend':
                    add(f,post+'.tie',[lo,mid],c.sections.hss_square(3,.1875),'Bracing')
                f.segments=[seg for seg in f.segments if seg[0]!=post]
                del f.members[post],f.section_of[post]
                f.unbraced_length_overrides.pop(post,None)
                continue
            chain=c.frame._ordered(f,[(i,j) for k,i,j in f.segments if k==post])
            assert chain[0][0]==mid
            f.members[post]['nodes']=[mid,chain[-1][1]]
            f.unbraced_length_overrides[post]=f.member_length(post)
            if not t.moment:f.pinned_ends.append((post,mid))
            if t.mode=='tie':
                # Two-force tube takes either sign. Do not model a tension-only rod.
                add(f,post+'.tie',[lo,mid],c.sections.hss_square(3,.1875),'Bracing')
        if t.lower:
            add(f,L,FOOT,SHAPES[t.lower],'Beams')
            f.unbraced_length_overrides[L]=f.member_length(L)
            f.pinned_ends.extend((L,n) for n in (FOOT[0],FOOT[-1]))
            f.pinned_ends.extend(zip(('B-1','B-1A','B-2'),FOOT[1:4]))
        if t.diagonal:
            # One compression-capable diagonal in each panel between chords.
            for i,(a,b) in enumerate([('BE.small@71.0','Fascia at 211.5,185 underside'),
                                      ('BE.small@185.0','Fascia at 211.5,268 underside')]):
                add(f,'East web '+str(i+1),[a,b],c.sections.hss_square(3,.1875),'Bracing')
    if option in COMMON:common(f,option)
    cap.update_incidence()
    return f

def vertical(b,member,node,lc):
    # Positive is the vertical force delivered *to* the named member, upward.
    value=0.
    for key in b.index[member]:
        e=b.model.members[key]
        if e.i_node.name==node:value+=list(e.sub_members.values())[0].F(lc)[1,0]
        if e.j_node.name==node:value+=list(e.sub_members.values())[-1].F(lc)[7,0]
    return float(value)

def end(b,member,first,lc):
    j=0 if first else -1
    e=b.model.members[b.index[member][j]]
    sub=list(e.sub_members.values())[j]
    return sub.f(lc)[0:6 if first else 12,0][-6:].round(4).tolist()

def path(b,t,lc):
    r={}
    for post,(lo,mid) in P.items():
        w=post=='E.W3'
        tag='w' if w else 'c'
        roof='Fascia at 211.5,'+('185' if w else '71')
        r[tag+'_loft_up']=-vertical(b,post,lo,lc) if t.mode=='split' else (
            -vertical(b,post+'.tie',lo,lc) if post+'.tie' in b.index else 0.)
        r[tag+'_upper_down']=-vertical(b,U,mid,lc)
        r[tag+'_etop_down']=-vertical(b,'E.top',roof,lc)
        r[tag+'_post_up']=vertical(b,post,mid,lc) if post in b.index else None
    r['south_up']=vertical(b,U,END[0],lc)
    r['north_up']=vertical(b,U,END[1],lc)
    r['S3_foot_down']=vertical(b,'S3',FOOT[0],lc)
    r['rafters_up']=sum(vertical(b,U,'LT.beam.'+str(i)+'.high',lc) for i in range(1,13))
    if t.lower:
        r.update(lower_south=vertical(b,L,FOOT[0],lc),lower_north=vertical(b,L,FOOT[-1],lc))
    return {k:round(v,4) if v is not None else None for k,v in r.items()}

def chord(b,member):
    out={}
    for lc in [S1,S2,S6,'S3 D+Lr']:
        line=[]
        for key in b.index[member]:
            e=b.model.members[key]
            for u in np.linspace(0,1,17):
                y=((1-u)*e.i_node.X+u*e.j_node.X if member==RW else -(1-u)*e.i_node.Z-u*e.j_node.Z)
                z=e.i_node.DY[lc] if not u else e.j_node.DY[lc] if u==1 else sum(
                    e.T()[i,1]*e.deflection('d'+'xyz'[i],u*e.L(),lc) for i in (0,1,2))
                line.append((y,float(z)))
        line.sort()
        q,z=np.array(line).T
        a=(q-q.min())/(q.max()-q.min())
        d=z-(1-a)*z[0]-a*z[-1]
        out[lc]=[float(-min(d)),float(max(d)),float(-min(z))]
    return out

def run(folder,n,tag,openscad):
    t=TESTS[n]
    state,deck,mode=tag.split('-')
    build,modify,svc=c.layout,c.modify,c.service
    def build2(cap,mode):return layout(cap,build(cap,mode),t,n)
    def modify2(b,mode):
        modify(b,mode)
        if t.mode in ('omit','suspend'):
            # Restore the unloaded underside drift probe only. Its one
            # rigid arm ends free, with no link to the transfer girder.
            m=b.model
            name='Fascia at 211.5,185 underside'
            if name not in m.nodes:
                m.add_node(name,*c.frame.to_fe(b.frame.xyz(name)))
                m.add_member('Drift probe',name,'Fascia at 211.5,185','link','link')
            assert 'E.W3' not in b.index
            assert sum(name in [e.i_node.name,e.j_node.name] for e in m.members.values())==1
        if n!='accepted':
            for k in [*END,*[v[1] for v in P.values()]]:
                b._point(k,'FY',-25.,'D')
            if t.lower:
                for k in FOOT:b._point(k,'FY',-25.,'D')
        if t.mode!='split':
            for name,(lo,mid) in P.items():
                if name=='E.W3' and t.mode in ('omit','suspend'):continue
                assert b.model.members[b.index[name][0]].i_node.name==mid
                assert name not in b.frame.nodes[lo]['members']
        for member,section in COMMON.get(n,{}).items():
            assert b.frame.section_of[member].name==section
        assert len(b._canopy_members())==12
    def svc2(*a,**kw):
        return {**svc(*a,**kw),TRACE:{'D':1.2,'Lr':.5,'H':1.6}}
    def save(state,deck,mode,b,r,f):
        m=b.model
        r.update(recovery(b,f))
        assert r['stable'] and r['second_order'] and not r['gaps']
        assert len(m.study.audit)==69 and len(r['support_cases'])==12
        assert max(x['force_lb'] for x in r['resultant_checks'].values())<.001
        assert max(x['moment_lbin'] for x in r['resultant_checks'].values())<30
        assert r['members'][U]['section']==t.size
        for member,section in COMMON.get(n,{}).items():
            assert r['members'][member]['section']==section
        assert set(SCHEDULE)-set(r['members'])==({'E.W3'} if t.mode in ('omit','suspend') else set())
        assert len(b.index[U])==15
        assert set(m.load_combos[C2].factors)-{'L100'}==set(m.load_combos[TRACE].factors)
        assert all(m.load_combos[C2].factors[k]==v for k,v in m.load_combos[TRACE].factors.items())
        pathdata={lc:path(b,t,lc) for lc in m.load_combos}
        names=[U,*P,'E.top','N2','S3','B-S','BE','B-1','B-2',*sorted(set(r['members'])-set(SCHEDULE))]
        ends={k:{lc:[end(b,k,True,lc),end(b,k,False,lc)] for lc in m.load_combos} for k in names if k in b.index}
        if n in COMMON:
            ends[RW]={lc:[end(b,RW,True,lc),end(b,RW,False,lc)] for lc in m.load_combos}
            if n=='simple19':assert max(abs(x) for pair in ends[RW].values() for v in pair for x in v[4:])<.01
        for post,(lo,mid) in P.items():
            if post=='E.W3' and t.mode in ('omit','suspend'):continue
            if t.mode!='split' and not t.moment:
                assert max(abs(x) for v in ends[post].values() for x in v[0][4:])<.01
        strength=[k for k in m.load_combos if k.startswith('C')]
        extra={}
        for key in ((U,L,'BE',RW) if n in COMMON else (U,L)):
            if key not in b.index:continue
            extra[key]={}
            for length in (83,114,265.51):
                a=AN._check_members(f,m,{key:b.index[key]},{key:length},strength,[],None)[key]
                extra[key][length]=[float(a.dcr),a.combo,a.mode]
        r.update(test=n,config=asdict(t),case=tag,audit=m.study.audit,paths=pathdata,ends=ends,
            chords={k:chord(b,k) for k in (U,L,'E.top',*([RW] if n in COMMON else [])) if k in b.index},restraint=extra,
            spans={k:floor_service(b,k) for k in ('B-1','B-1A','B-2','BE')})
        if n in COMMON:
            folder.joinpath('matched').mkdir(exist_ok=True)
        (folder/('matched' if n in COMMON else '')/f'{n}-{tag}.json').write_text(json.dumps(r,default=float,allow_nan=False)+'\n')
        print('DONE',n,tag,r['members'][U]['dcr'],pathdata[C2],flush=True)
    with patch.object(c,'layout',build2),patch.object(c,'modify',modify2),patch.object(c,'save',save),patch.object(c,'service',svc2):
        c.run(state,deck,mode,openscad)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('folder',type=Path)
    p.add_argument('option',choices=TESTS)
    p.add_argument('cases',nargs='*')
    p.add_argument('--openscad',default='/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD')
    args=p.parse_args()
    args.folder.mkdir(exist_ok=True,parents=True)
    for tag in args.cases or CASES[args.option]:
        run(args.folder,args.option,tag,args.openscad)

"""Separate the two east feet. Solve load-specific bearing, lift and keeper contact."""
import argparse
from copy import copy
from itertools import product
import json
from pathlib import Path
import sys
from unittest.mock import patch
import numpy as np
from scipy.sparse import csc_matrix, diags
from scipy.sparse.linalg import splu, LinearOperator

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/'20261211.08-east-beam'))
from screen import c, BASE, ROOT, SHAPES, SCHEDULE, SELECT, COMMON, RIM, ROOF
from iterate import System
from checks import recovery

OUT=ROOT/'viz'/HERE.name
ACCEPTED=ROOT/'viz/20261211.07-accepted-frame'
FEET={'E.W3':'@211.5,185','E.clerestory':'@211.5,71'}
PIN=121.25
TRAVEL=1.
KY=1e7
KH=1e6
B2={'B-2':'W12X19'}
RING=dict.fromkeys(RIM,'W8X18')
LIGHT={**B2,**SELECT,**RING}
OPTIONS={'guide':B2,'locked':B2,'tied16':{},'short':B2,'soft':B2,'free':B2,'originalSize':{},
         'fitted':B2,'offset':B2,
         'rim':{**B2,**RING},'posts':{**B2,**SELECT},'light':LIGHT,
         'both19':{**LIGHT,**dict.fromkeys(COMMON,'W12X19')},
         'south19':{**LIGHT,'R-W1':'W12X19'},
         'rails':{**LIGHT,**dict.fromkeys(ROOF,'W8X18')},
         'common':{**LIGHT,**COMMON},'w12':{**LIGHT,**dict.fromkeys(COMMON,'W12X16')}}
PRIMARY=('stowed-5-review','stowed-20-review','deployed-5-review','deployed-20-review')
R2='deployed-20-reduced'
CASES={k:PRIMARY+(R2,) for k in OPTIONS}
CASES['guide']+=('deployed-20-lift','deployed-20-low','stowed-5-coastal')
CASES['light']+=('deployed-20-lift','deployed-20-low','stowed-5-coastal')
C2='C2 1.2D+1.6L+0.5Lr'
S1,S2,S6='S1 D','S2 D+L','S6 L+H'


class Contact:
    """Piecewise linear guide law in global solver coordinates, Y up.

    Each foot has its own node. Horizontal reactions act at the pin center,
    with the balancing couple returned to the loft by a rigid offset. Each
    active branch uses the coordinated study's converged second order step.
    """
    def __init__(self,m,case,free,option,zero):
        self.base=System(m,case,free)
        self.cache={}
        self.mode='locked' if option=='tied16' else option
        self.zero=zero
        self.travel=.25 if option=='short' else TRAVEL
        self.kh=1e4 if option=='soft' else KH
        self.record={}
        mat=np.zeros((6,self.base.K.shape[0]))
        for i,(post,beam) in enumerate(FEET.items()):
            high=m.nodes[post+'.pin']
            low=m.nodes[beam]
            assert (high.X,high.Z)==(low.X,low.Z)
            u,v=6*high.ID,6*low.ID
            h=high.Y-low.Y
            j=3*i
            mat[j:j+3,u:u+3]=np.eye(3)
            mat[j:j+3,v:v+3]=-np.eye(3)
            mat[j,v+5]=h
            mat[j+2,v+3]=-h
        self.B=csc_matrix(mat)
        self.b=mat[:,free]
        assert np.count_nonzero(self.b)==np.count_nonzero(mat)

    def tangent(self,active):
        mask=tuple(x!=0 for x in active)
        if mask not in self.cache:
            s=copy(self.base)
            k=[v for on in mask for v in (self.kh,KY if on else 0.,self.kh)]
            s.K=(s.K+self.B.T@diags(k)@self.B).tocsc()
            s.k=s.K[s.free,:][:,s.free].tocsc()
            s.lu=splu(s.k)
            s.inverse=LinearOperator(s.k.shape,matvec=s.lu.solve)
            self.cache[mask]=s
        return self.cache[mask]

    def branch(self,opening):
        if self.mode=='free':return (0,0)
        if self.mode=='locked':return (-1,-1)
        return tuple(-1 if x<0 else 1 if x>self.travel else 0 for x in opening)

    def solve(self,m,case,rhs,fixed,d2):
        # Solve each combination independently, including re-closing contacts.
        active=self.branch(-self.zero)
        attempted=set()
        while True:
            if active in attempted:
                active=next(v for v in product((-1,0,1),repeat=2) if v not in attempted)
            attempted.add(active)
            s=self.tangent(active)
            bias=self.b[1::3].T@np.array([KY*(z+(self.travel if v==1 else 0)) if v else 0
                                          for z,v in zip(self.zero,active)])
            m.study=s
            s.solve(m,case,rhs+bias,fixed,d2)
            d=m.D(case).ravel()
            rel=(self.B@d).reshape(2,3)
            wanted=self.branch(rel[:,1]-self.zero)
            if active==wanted:break
            active=wanted
        # Independent check of the nonlinear law on the original matrix.
        force=rel*self.kh
        y=rel[:,1]-self.zero
        force[:,1]=KY*(np.minimum(y,0)+np.maximum(y-self.travel,0))
        if self.mode=='locked':force[:,1]=KY*y
        if self.mode=='free':force[:,1]=0
        internal=self.base.K@d+s.geometric(d)@d+self.B.T@force.ravel()
        residual=float(abs(internal[s.free]-rhs).max())
        assert residual<.001,(case,residual)
        s.audit[case]['contact_residual']=residual
        s.audit[case]['branches_tried']=len(attempted)
        self.record[case]={}
        for i,post in enumerate(FEET):
            state={-1:'bearing',0:'open',1:'stop'}[active[i]]
            if self.mode=='locked': state='tied'
            if self.mode=='free': state='free'
            self.record[case][post]=dict(state=state,opening_in=float(y[i]),
                compression_lb=float(-force[i,1]),east_on_beam_lb=float(force[i,0]),
                north_on_beam_lb=float(-force[i,2]),horizontal_lb=float(np.linalg.norm(force[i,[0,2]])))


def service(b,name):
    # Relative to the instantaneous chord between the actual supports.
    # Also compare loaded minus dead at identical stations, since a foot
    # may go from bearing to open between S1 and S2.
    north=name=='BE'
    start,end=(2.5,268.) if north else (3.75,247.5)
    pts=[]
    for key in b.index[name]:
        el=b.model.members[key]
        assert abs(el.T()[1,1]-1)<1e-6
        a,z=[-v.Z if north else v.X for v in (el.i_node,el.j_node)]
        for frac in np.linspace(0,1,65):
            x=a+(z-a)*frac
            if not start-1e-6<=x<=end+1e-6:continue
            vals=[el.i_node.DY[t] if frac==0 else el.j_node.DY[t] if frac==1 else
                  el.deflection('dy',float(frac*el.L()),t) for t in (S1,S2,S6)]
            pts.append((x,*vals,vals[1]-vals[0]))
    p=np.array(sorted(pts))
    assert np.allclose(p[[0,-1],0],[start,end])
    u=(p[:,0:1]-start)/(end-start)
    down=-(p[:,1:]-(1-u)*p[0,1:]-u*p[-1,1:])
    return {k:dict(sag_in=float(max(col)),rise_in=float(-min(col)),limit_in=(end-start)/div)
            for k,col,div in zip(('dead','total','live','increment'),down.T,(240,240,360,360))}


def run(folder,option,case,openscad):
    state,deck,mode=case.split('-')
    # Fit the lower seat to the stowed dead-load position of the vertically
    # free comparison. Keep this same datum under subsequent crane deployment.
    zero=np.zeros(2)
    if option in ('fitted','offset'):
        path=folder/f'free-stowed-{deck}-review.json'
        seat=json.loads(path.read_text())['contact'][S1]
        zero=np.array([seat[n]['opening_in'] for n in FEET])
        if option=='offset':zero-=.25
    previous=c.layout
    original=c.modify
    def layout(cap,mode):
        f=previous(cap,mode)
        for name,shape in OPTIONS[option].items():
            assert f.section_of[name].name==SCHEDULE[name]
            f.section_of[name]=SHAPES[shape]
        return f

    def modify(b,mode):
        original(b,mode)
        m=b.model
        for post,beam in FEET.items():
            e=m.members[post+'#0']
            assert e.i_node.name==beam and not any(e.Releases)
            assert not e.DistLoads and not e.PtLoads
            m.add_node(post+'.pin',e.i_node.X,PIN,e.i_node.Z)
            e.i_node=m.nodes[post+'.pin']
            # Allowance for fork, base, pin and shortened post end. Retain
            # the existing attachment allowance as a separate dead load.
            b._point(post+'.pin','FY',-25.,'D')
            b._point(beam,'FY',-25.,'D')

    def step(m,lc,p,fer,free,fixed,d2,*args,**kwargs):
        assert not np.any(d2)
        if not hasattr(m,'guide'):m.guide=Contact(m,lc,free,option,zero)
        m.guide.solve(m,lc,(p-fer).ravel(),fixed,d2)

    def save(state,deck,mode,b,r,f):
        m=b.model
        r.update(recovery(b,f))
        assert r['stable'] and r['second_order'] and not r['gaps']
        assert set(r['members'])==set(SCHEDULE)
        assert len(m.guide.record)==68 and len(r['support_cases'])==12
        assert max(x['force_lb'] for x in r['resultant_checks'].values())<.001
        assert max(x['moment_lbin'] for x in r['resultant_checks'].values())<30
        for name,section in OPTIONS[option].items():
            assert r['members'][name]['section']==section==r['solver_sections'][name]
        for post in FEET:
            e=m.members[post+'#0']
            part=list(e.sub_members.values())[0]
            assert part.i_node.name==post+'.pin'
            for lc,row in m.guide.record.items():
                a=part.F(lc)[:6,0]
                p=m.P(lc).reshape(-1,6)[part.i_node.ID]
                v=row[post]
                link=np.array([v['east_on_beam_lb'],-v['compression_lb'],-v['north_on_beam_lb'],0,0,0])
                assert max(abs(a+link-p))<.001,(lc,post,a,link,p)
                head=list(m.members[b.index[post][-1]].sub_members.values())[-1]
                v['head_local']=head.f(lc)[6:,0].round(4).tolist()
                v['foot_local']=part.f(lc)[:6,0].round(4).tolist()
                foot,beam=part.i_node,m.nodes[FEET[post]]
                v['turn_fe_rad']=[float(getattr(foot,rot)[lc]-getattr(beam,rot)[lc])
                                  for rot in ('RX','RY','RZ')]
        if option=='guide':
            r['springs']={k:dict(start=s.i_node.name,end=s.j_node.name,k_lb_in=s.ks,
                          envelope_lb=max((float(abs(s.axial(lc))),lc) for lc in m.load_combos))
                          for k,s in m.springs.items()}
        r.update(option=option,case=case,zero_in=zero.tolist(),audit=m.study.audit,contact=m.guide.record,
                 spans={n:service(b,n) for n in ('B-1','B-1A','B-2','BE')})
        path=folder/f'{option}-{case}.json'
        path.write_text(json.dumps(r,default=float,allow_nan=False)+'\n')
        print('DONE',path,[(n,round(max(x['opening_in'] for x in [v[n] for v in r['contact'].values()]),4)) for n in FEET])
    with patch.object(c,'step',step),patch.object(c,'layout',layout),patch.object(c,'modify',modify),patch.object(c,'save',save):
        c.run(state,deck,mode,openscad)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('folder',type=Path)
    parser.add_argument('option',choices=OPTIONS)
    parser.add_argument('case',nargs='*')
    parser.add_argument('--openscad',default='/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD')
    args=parser.parse_args()
    args.folder.mkdir(parents=True,exist_ok=True)
    for case in args.case or CASES[args.option]:
        run(args.folder,args.option,case,args.openscad)

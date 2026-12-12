"""Postprocess the two W12s and the unqualified connections using concurrent actions."""
from trial import *
import restraint as r

def stress_check(q,warp):
    # Conservative sum of absolute component envelopes within each original
    # girder interval and combination. No stress cancellation assumed.
    theta=q['angles']
    lengths=q['lengths']
    n=int(q['n'])
    ang=theta@q['T'].T
    H=s.d-s.t
    tip,st,vw=[np.zeros((len(ang),len(lengths))) for _ in range(3)]
    if warp:
        for i,h in enumerate(np.repeat(lengths/n,n)):
            j=i//n
            a,b,c1,d=ang[:,2*i:2*i+4].T
            # theta(u)=a + h*b*u + B*u^2 + C*u^3
            B=3*(c1-a)-h*(2*b+d)
            C=2*(a-c1)+h*(b+d)
            u=np.clip(-B/np.where(C!=0,3*C,np.inf),0.,1.)
            t1=np.maximum.reduce([abs(b),abs(d),abs(b+(2*B+3*C*u)*u/h)])
            t2=np.maximum(abs(2*B),abs(2*B+6*C))/h**2
            t3=abs(6*C)/h**3
            tip[:,j]=np.maximum(tip[:,j],E*H*s.b/4*t2)
            st[:,j]=np.maximum(st[:,j],G*s.t*t1)
            vw[:,j]=np.maximum(vw[:,j],E*H*s.b**2/16*t3)
    else:
        st=G*s.t*abs(np.diff(theta)/lengths)
    p,m,w,v,z=np.moveaxis(np.max(abs(q['trace']),axis=2),-1,0)
    normal=p/s.A+m/s.Sz+w/s.Sy+tip
    shear=1.5*v/(s.tw*(s.d-2*s.t))+1.5*z/(s.b*s.t)+st+vw
    return dict(tip_ksi=tip.max(axis=1)/1000,st_ksi=st.max(axis=1)/1000,warp_shear_ksi=vw.max(axis=1)/1000,
                normal=(normal/(.9*FY)).max(axis=1),shear=(shear/(.9*.6*FY)).max(axis=1))

def flex(q,L):
    trace=q['trace']
    # Retain the original centerline-to-centerline length for strength
    # including the offsets. Compute Cb over the actual bolt lines.
    x=np.r_[0.,np.cumsum(q['lengths'])]
    samples=[]
    for loc in x[-1]*np.arange(1,4)/4:
        j=np.searchsorted(x,loc)-1
        u=(loc-x[j])*N/q['lengths'][j]
        k=min(int(u),N-1)
        samples.append(abs(trace[:,j,k,1]*(1-u+k)+trace[:,j,k+1,1]*(u-k)))
    quarters=np.array(samples).T
    peak=np.max(abs(trace[:,:,:,1]),axis=(1,2))
    coeff=12.5*peak/(2.5*peak+quarters@[3,4,3])
    rt,ho={'W12X19':1.02,'W12X22':1.04}[s.name],11.9
    j=s.J/(s.Sz*ho)
    lr=1.95*rt*E/(.7*FY)*np.sqrt(j+np.sqrt(j*j+6.76*(.7*FY/E)**2))
    assert L>lr
    f=np.pi**2*E/(L/rt)**2*np.sqrt(1+.078*j*(L/rt)**2)
    p,m,w,v,_=np.moveaxis(trace,-1,0)
    code=AN.codecheck
    pr=np.where(p>0,p/(1000*code.compression_capacity(s,50,L)),-p/(.9*FY*s.A))
    def check(Cb):
        cap=np.minimum(.9*FY*s.Zz,.9*f*s.Sz*Cb)
        mr=abs(m)/cap[:,None,None]+abs(w)/(1000*code.flexural_capacity(s,50,L,'weak'))
        h=np.where(pr>=.2,pr+8*mr/9,pr/2+mr)
        return np.maximum(h,abs(v)/(1000*code.shear_capacity(s,50))).max(axis=(1,2))
    return dict(cb=coeff,adjusted=check(coeff),uniform=check(np.ones(len(trace))),
                peak_lbin=abs(m).max(axis=(1,2)),reverse=m.max(axis=(1,2)),
                ma=quarters[:,0],mb=quarters[:,1],mc=quarters[:,2])

def schur(K,idx):
    other=np.setdiff1d(np.arange(len(K)),idx)
    a=K[np.ix_(other,idx)]
    return r.sym(K[np.ix_(idx,idx)]-a.T@np.linalg.solve(K[np.ix_(other,other)],a))

def stability(q,warp):
    # Use measured return stiffness at all real girder stations. Reproduce
    # the condensed matrix before subdivision. Roll springs are retained.
    ne=len(q['lengths'])
    pts=np.arange(ne+1)
    ids=np.ravel([[6*i+2,6*i+4,6*i+3] for i in pts])
    signs=np.tile([1,-1,1],ne+1)
    recovered=schur(r.sym(q['cond']),ids)*np.outer(signs,signs)
    if not warp:
        A=np.diff(np.eye(ne+1),axis=0)
        recovered[2::3,2::3]+=q['full']-A.T@np.diag(G*s.J/q['lengths'])@A
    ends=q['ends'][:59]
    down=np.zeros((59,ne+1))
    down[:,1:-1]=-(ends[:,1:,1]+ends[:,:-1,7])
    def grid(n):
        g=r.elastic_grid(q['lengths'],n)
        ids=np.ravel([[4*n*i+j for j in (0,1,2)] for i in pts])
        env=recovered-schur(g[0],ids)
        K=g[0].copy()
        K[np.ix_(ids,ids)]+=env
        assert abs(schur(K,ids)-recovered).max()<.01
        return g,K,env
    g,K,env=grid(int(q['n']))
    roots=np.array([r.root(K,r.stress(g,v,z)) for v,z in zip(q['trace'][:59],down)])
    j=int(roots.argmin())
    g,K,_=grid(5)
    fine=r.root(K,r.stress(g,q['trace'][j],down[j]))
    path=None
    if 'BE.small@71.0' in q['nodes']:
        pos=list(q['nodes']).index('BE.small@71.0')
        x=q['lengths'][:pos].sum()/q['lengths'].sum()
        force=np.zeros(len(env))
        force[[0,3*pos,-3]]=[x-1,1,-x]
        force[[2,-1]]=force[[0,-3]]*((s.d-s.t)/2)
        # Balance at the flange centroids. Local ry is minus the slope.
        pitch=np.arctan(.288675/265.5)
        force[3*pos+2]=RISE*np.cos(pitch)
        force[3*pos+1]=RISE*np.sin(pitch)
        sol=np.linalg.lstsq(env,force,rcond=1e-8)[0]
        if abs(env@sol-force).max()<.0001 and force@sol>0:
            path=float(1/(force@sol))
    return j,float(fine),float(abs(fine/roots[j]-1)),path

def analyze(folder,key,tag,eigen=False):
    name=key+'_'+tag
    info=json.loads((folder/(name+'.json')).read_text())
    metrics={}
    for mark in (U,RW):
        q=dict(np.load(folder/(name+'_'+mark+'.npz')))
        assert np.allclose(q['local'][:,3::6],q['angles'])
        warp=info['inputs']['warp']
        # PyNite reports the bar torque. Recover the external warping
        # term before comparing spring actions with the end moments.
        A=np.diff(np.eye(len(q['nodes'])),axis=0)
        add=q['full']-A.T@np.diag(G*s.J/q['lengths'])@A
        for side,j,offset in [('i',0,0),('j',-1,6)]:
            spring=np.array(info['connections'][mark+'.tab.'+side]['actions'])
            balance=spring+q['ends'][:,j,offset:offset+6]
            if warp:balance[:,3]+=q['angles']@add[j]
            assert abs(balance[:,3:]).max()<.01
            # Separate direct nodal inertial forces from member loads.
            gravity=[i for i,k in enumerate(info['combos']) if k.startswith(('C1','C2','C3','S1','S2','S3'))]
            assert abs(balance[gravity,:3]).max()<.01
        columns={**flex(q,info['members'][mark]['Lb']),**stress_check(q,warp),
                 'angle':np.degrees(abs(q['angles']).max(axis=1))}
        assert all(np.isfinite(v).all() for v in columns.values())
        record={k:float(max(v[:59])) for k,v in columns.items()}
        record['service']=float(max(columns['angle'][59:]))
        for field in ('normal','shear','adjusted','angle'):
            j=int(columns[field][:59].argmax())
            record[field+'_combo']=info['combos'][j]
        if eigen:
            j,m,d,path=stability(q,warp)
            record.update(elastic=m,elastic_case=info['combos'][j],mesh=d)
            if mark==U:
                # One notional point brace. Keep full axial compression length.
                stat=q['trace'][:59]
                abc=stat[:,:,:,:4]
                p,m0,w,v=np.moveaxis(abc,-1,0)
                L=info['members'][mark]['Lb']
                pr=np.where(p>0,p/(1000*AN.codecheck.compression_capacity(s,50,L)),-p/(.9*FY*s.A))
                cap=np.array([1000*AN.codecheck.flexural_capacity(s,50,x) for x in [68.5]*4+[197.]*11])
                mr=abs(m0)/cap[None,:,None]+abs(w)/(1000*AN.codecheck.flexural_capacity(s,50,L,'weak'))
                check=np.maximum(np.where(pr>=.2,pr+8*mr/9,pr/2+mr),abs(v)/(1000*AN.codecheck.shear_capacity(s,50)))
                record.update(projected=path,point=float(check.max()),compression=float(max(p.max(),0)))
        metrics[mark]=dict(check=record,cols=columns)
    return info,metrics

if __name__=='__main__':
    folder=Path(sys.argv[1])
    for file in sorted(folder.glob('*.json')):
        key,tag=file.stem.split('_')
        i,g=analyze(folder,key,tag,'--eigen' in sys.argv)
        a=i['members']
        d,k=max((v['dcr'],k) for k,v in a.items() if k not in (U,RW))
        def fmt(mark):
            x=g[mark]['check']
            return ' '.join('%5.2f'%x[q] for q in ('adjusted','normal','shear','service','angle')+ (('elastic','mesh') if '--eigen' in sys.argv else ()))
        print('%-34s'%file.stem,fmt(U),fmt(RW),'%5.2f'%d,k,flush=True)

"""W12x19 sensitivity to nonuniform bending and elastic restraint at the actual nodes.
Solver units here are lb, inches, radians. Local z points east, local y nearly up.
"""
import numpy as np
from scipy.linalg import eigh, block_diag
from collect import SHAPES,W,AN,N
s=SHAPES[W]
E,G,FY,CW=29e6,11.2e6,50000.,131.
H=s.d-s.t
POST=(4,10)
RAFT=tuple(i for i in range(1,15) if i not in POST)
ENDS=(0,15)
LENGTH=265.5
# Extra compliance in series at rafter high ends, post feet and end roll.
# Values are illustrative sensitivities only. None preserves the existing tie.
# Lateral translation in lb/in and end roll in lb-in/rad.
OPTIONS={
    'tied':(None,None,None),
    'postsOff':(None,0,None),
    'raftersOff':(0,None,None),
    'ends':(0,0,None),
    'firm':(10000,10000,1e6),
    'soft':(1000,1000,1e5),
    'loose':(100,100,1e4),
    'noRoll':(None,None,0),
    'noYaw':(None,None,None,0),
    'endsSoft':(0,0,1e5),
}
def sym(k):return (k+k.T)/2

def cb(q,a):
    # Quarter points are measured along the entire unbraced girder.
    x=np.r_[0.,np.cumsum(q['lengths'])]
    quarter=x[-1]*np.arange(1,4)/4
    samples=[]
    for point in quarter:
        j=np.searchsorted(x,point)-1
        u=(point-x[j])/(x[j+1]-x[j])*N
        k=int(u)
        samples.append(abs(a[:,j,k,1]*(1-u+k)+a[:,j,k+1,1]*(u-k)))
    m=np.max(abs(a[:,:,:,1]),axis=(1,2))
    return 12.5*m/(2.5*m+np.array([3,4,3])@samples),np.array(samples).T

def ratios(q,a,gradient=False,tabulated=False,breaks=()):
    # Compare with study 10 using identical strengths. Adjust the major axis
    # only for F1-1. Keep the full length in the compression check.
    code=AN.codecheck
    length=q['lengths'].sum()
    grad=cb(q,a)[0] if gradient else np.ones(len(a))
    assert not (gradient and breaks)
    cap=np.empty((len(a),15,1))
    ii=[0,*breaks,15]
    for start,end in zip(ii,ii[1:]):
        l=sum(q['lengths'][start:end])
        if tabulated:
            # Independent AISC F2 elastic expression using workbook US rts, ho.
            r,ho=1.02,11.9
            j=s.J/(s.Sz*ho)
            lr=1.95*r*E/(.7*FY)*np.sqrt(j+np.sqrt(j*j+6.76*(.7*FY/E)**2))
            assert l>lr
            f=np.pi**2*E/(l/r)**2*np.sqrt(1+.078*j*(l/r)**2)
            base=.9*f*s.Sz
        else:base=1000*code.flexural_capacity(s,50,l)
        cap[:,start:end,:]=np.minimum(.9*FY*s.Zz,grad*base)[:,None,None]
    p,m,w,v,_=np.moveaxis(a,-1,0)
    pr=np.where(p>0,p/(1000*code.compression_capacity(s,50,length)), -p/(.9*FY*s.A))
    mr=abs(m)/cap+abs(w)/(1000*code.flexural_capacity(s,50,length,'weak'))
    h=np.where(pr>=.2,pr+8*mr/9,pr/2+mr)
    h=np.maximum(h,abs(v)/(1000*code.shear_capacity(s,50)))
    return h.max(axis=(1,2))

def read(folder,tag):
    q=dict(np.load(folder/(tag+'.npz')))
    with np.load(folder/(tag+'-point.npz')) as m:
        assert (q['combos']==m['combos']).all()
        q['point']=m['forces']
    return q

def incidence(q):
    assert np.max(abs(q['T']-q['T'][0]))<1e-10
    rot=np.kron(np.eye(16),q['T'][0,:6,:6])
    env=sym(rot@q['env']@rot.T)
    beam=sym(rot@q['beam']@rot.T)
    assert np.linalg.eigvalsh(env)[0]>-.001
    # Local nodal loads originating on girder elements. Joint point loads
    # stay on the frame side of the virtual springs.
    direct=np.zeros_like(q['drive'])
    for j in range(15):
        direct[:,6*j:6*j+12]-=q['fixed'][:,j]
    direct[:,6:-6]+=(q['point'].reshape(-1,96)@rot.T)[:,6:-6]
    return rot,env,beam,direct

def soften(q,settings,keep=RAFT,foot=(None,None),recover=False):
    rot,env,beam,direct=incidence(q)
    drives=q['drive']@rot.T
    kr,kp,kt=settings[:3]
    springs={6*i+2:kr if i in keep else 0. for i in RAFT}
    springs.update({6*i+2:kp for i in POST})
    springs.update({6*i+3:kt for i in ENDS})
    indices=[i for i,k in springs.items() if k is not None]
    # Relative rotations at a raised post foot preserve the lateral
    # translation of the pin 6.6 inches above the member work point.
    vectors=[np.eye(96)[i] for i in indices]
    stiffnesses=[springs[i] for i in indices]
    for j,stiff in zip(POST,foot):
        if stiff is None:continue
        v=np.zeros(96)
        v[6*j]=6.6
        v[6*j+5]=1.
        vectors.append(rot@v)
        stiffnesses.append(stiff)
    if len(settings)==4:
        for j in POST:
            v=np.zeros(96)
            v[6*j+4]=1.
            vectors.append(rot@v)
            stiffnesses.append(settings[3])
    if vectors:
        B=np.array(vectors)
        k=B@env@B.T+np.diag(stiffnesses)
        assert np.linalg.eigvalsh(k)[0]>1
        z=np.linalg.solve(k,B@env)
        if recover:
            return (np.linalg.solve(k,B@(drives-direct).T).T,z)
        drives=drives-(drives-direct)@B.T@z
        env=sym(env-env@B.T@z)
    return rot,env,beam,drives

def support(q,settings,keep=RAFT):
    # Remove BE.upper weak-axis flexure and torsion. Retain its in-plane
    # vertical and longitudinal compliance in the return path. Leave local
    # weak slopes coupled at interior nodes only. End slopes are released.
    _,env,b,_=soften(q,settings,keep)
    mask=np.tile([1,1,0,0,0,1],16)
    k=env+b*mask[:,None]*mask[None,:]
    take=np.array([6*j+axis for j in range(16)
                   for axis in ((2,3) if j in ENDS else (2,3,4))])
    rest=np.setdiff1d(np.arange(96),take)
    r=k[np.ix_(rest,rest)]
    w=k[np.ix_(rest,take)]
    # Purely free rotations have zero energy. Drop them from the inverse.
    lam,v=np.linalg.eigh(r)
    assert lam[0]>-.001
    active=lam>.001
    assert abs(v[:,~active].T@w).max(initial=0)<.01
    z=v[:,active].T@w
    result=sym(k[np.ix_(take,take)]-z.T@(z/lam[active,None]))
    assert np.linalg.eigvalsh(result)[0]>-.002
    return result

def linear(q,settings,foot=(None,None)):
    # Recompute first-order elastic actions for each connection sensitivity.
    # Strong moment = -sagging in PyNite. Weak moment is -My at i and +My at j.
    rot,k,b,f=soften(q,settings,foot=foot)
    d=np.linalg.solve(k+b,f.T).T
    assert abs(d@(k+b)-f).max()<.001
    if settings==OPTIONS['tied'] and foot==(None,None):
        assert abs(d-q['elastic']@rot.T).max()<2e-6
    ends=np.array([d[:,6*j:6*j+12]@(T@a@T.T).T+q['fixed'][:,j]
                   for j,(T,a) in enumerate(zip(q['T'],q['ke']))]).transpose(1,0,2)
    # Each element has constant distributed load. Interpolate end axial
    # and shear linearly, integrate both moment fields from the i-end.
    u=np.linspace(0,1,N+1)[None,None,:]
    dx=u*q['lengths'][None,:,None]
    v=lambda i:ends[:,:,i,None]
    interp=lambda i:(1-u)*v(i)-u*v(i+6)
    major=v(5)-dx*(v(1)+interp(1))/2
    weak=-v(4)-dx*(v(2)+interp(2))/2
    assert abs(major[:,:,-1]+ends[:,:,11]).max()<.01
    assert abs(weak[:,:,-1]-ends[:,:,10]).max()<.01
    trace=np.stack((interp(0),major,weak,interp(1),interp(3)),axis=-1)
    return d.reshape(-1,16,6),trace,ends

def elastic_grid(lengths,n):
    # Cubic Hermite interpolation for lateral displacement u and twist t.
    # Degrees of freedom per node are u, u', t, t'. Warping is free at ends.
    # Return the full elastic matrix and quadrature terms for the stress matrix.
    size=4*(len(lengths)*n+1)
    K=np.zeros((size,size))
    rows=[]
    x,w=np.polynomial.legendre.leggauss(5)
    for j,whole in enumerate(lengths):
        h=whole/n
        a=(x+1)/2
        H0=np.array([1-3*a*a+2*a**3,h*(a-2*a*a+a**3),3*a*a-2*a**3,h*(a**3-a*a)]).T
        H1=np.array([(-6*a+6*a*a)/h,1-4*a+3*a*a,(6*a-6*a*a)/h,3*a*a-2*a]).T
        H2=np.array([(-6+12*a)/h**2,(-4+6*a)/h,(6-12*a)/h**2,(-2+6*a)/h]).T
        wt=w*h/2
        block=lambda g,h:g.T@(wt[:,None]*h)
        local=block_diag(E*s.Iy*block(H2,H2),E*CW*block(H2,H2)+G*s.J*block(H1,H1))
        for k in range(n):
            ind=4*(j*n+k)+np.array([0,1,4,5,2,3,6,7])
            K[np.ix_(ind,ind)]+=local
            rows.append((j,ind,(k+a)/n,wt,H0,H1,H2))
    return K,rows

def stress(grid,trace,down=None):
    k,rows=grid
    D=np.zeros_like(k)
    xx=np.linspace(0.,1.,trace.shape[1])
    for j,ids,u,wt,h0,h1,h2 in rows:
        # Negative second variation per unit load. The coupling term in
        # the potential energy is +M_sag * u'' * t. Ignore axial tension benefit.
        m=np.interp(u,xx,trace[j,:,1])
        p=np.maximum(0,np.interp(u,xx,trace[j,:,0]))
        c=h1.T@((wt*p)[:,None]*h1)
        mix=h2.T@((wt*m)[:,None]*h0)
        D[np.ix_(ids,ids)]+=np.block([[c,mix],[mix.T,c*(s.Iy+s.Iz)/s.A]])
    if down is not None:
        # Screening penalty for downward point loads near flange height,
        # no stabilizing term for upward reactions. Self-weight acts at centroid.
        n=len(rows)//len(trace)
        pos=4*n*np.arange(len(trace)+1)+2
        D[pos,pos]+=np.maximum(down,0)*s.d/2
    return sym(D)

def stiffness(grid,n,restraint):
    K=grid[0].copy()
    # Local ry = -u' for u positive along local z.
    seq=[(4*n*j+offset,-1 if offset==1 else 1) for j in range(16)
         for offset in ((0,2) if j in ENDS else (0,2,1))]
    idx,sign=np.asarray(seq).T
    K[np.ix_(idx,idx)]+=restraint*np.outer(sign,sign)
    return sym(K)

def root(K,D,mode=False):
    # D v = lambda K v. The reciprocal of the largest positive eigenvalue
    # is the elastic critical multiplier of this stress pattern.
    sub=[len(K)-1,len(K)-1]
    val,vec=eigh(D,K,subset_by_index=sub,driver='gvx',check_finite=False)
    assert val[0]>0
    return (1/val[0],vec[:,0]) if mode else 1/val[0]

def benchmark(n=32):
    K,rows=elastic_grid([LENGTH],n)
    a=np.zeros((1,N+1,5))
    a[:,:,1]=-1.
    D=stress((K,rows),a)
    # Classical fork-ended doubly symmetric member in constant moment.
    use=np.setdiff1d(np.arange(len(K)),[0,2,len(K)-4,len(K)-2])
    actual=root(K[np.ix_(use,use)],D[np.ix_(use,use)])
    wave=np.pi/LENGTH
    exact=wave*np.sqrt(E*s.Iy*(G*s.J+wave**2*E*CW))
    assert abs(actual/exact-1)<.00001
    return actual,exact

def warp(q,settings,n=2,foot=(None,None)):
    """Elastic sensitivity with free warping and Saint-Venant torsion.
    No distributed torque. Replace the 16-node bar torsion block exactly once.
    """
    rot,k,b,f=soften(q,settings,foot=foot)
    idx=6*np.arange(16)+3
    torsion=b[np.ix_(idx,idx)]
    B=np.diff(np.eye(16),axis=0)
    assert np.max(abs(torsion-B.T@np.diag(G*s.J/q['lengths'])@B))<.001
    grid=elastic_grid(q['lengths'],n)[0]
    ids=np.ravel([[4*j+2,4*j+3] for j in range(n*15+1)])
    block=grid[np.ix_(ids,ids)]
    keep=2*n*np.arange(16)
    free=np.setdiff1d(np.arange(len(ids)),keep)
    z=np.linalg.solve(block[np.ix_(free,free)],block[np.ix_(free,keep)])
    trial=block[np.ix_(keep,keep)]-block[np.ix_(keep,free)]@z
    stiff=k+b
    stiff[np.ix_(idx,idx)]+=sym(trial)-torsion
    x=np.linalg.solve(stiff,f.T).T
    assert np.max(abs(x@stiff-f))<.001
    theta=np.zeros((len(f),len(ids)))
    theta[:,keep]=x[:,idx]
    theta[:,free]=-x[:,idx]@z.T
    stress_tip=[]
    for j,dx in enumerate(np.repeat(q['lengths']/n,n)):
        el=theta[:,2*j:2*j+4]
        curvature=el@np.array([[-6,6],[-4*dx,2*dx],[6,-6],[-2*dx,4*dx]])/dx**2
        stress_tip.append(np.abs(curvature)*E*s.b*H/4)
    return x.reshape(-1,16,6),np.max(stress_tip,axis=(0,2))

def downward(ends):
    # Project local element forces on local vertical, end bearings at zero.
    d=np.zeros((len(ends),16))
    d[:,1:-1]=-(ends[:,1:,1]+ends[:,:-1,7])
    return d

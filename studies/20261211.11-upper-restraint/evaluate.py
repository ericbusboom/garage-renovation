"""Build the published comparison from the 15 second-order solutions."""
import csv,json,sys
from pathlib import Path
from collect import HERE,OUT,BASE,CASES,C3,PRIMARY
from restraint import *

MODELS=('axis','seat','roll')
STEPS={'free':(0,0),'cler':(1e6,0),'w3':(0,1e6),
       'low':(1e5,1e5),'mid':(1e6,1e6),'high':(1e7,1e7)}
def csvfile(name,rows):
    with (OUT/(name+'.csv')).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        for row in rows:
            assert set(row)==set(rows[0])
            w.writerow({k:round(float(v),8) if isinstance(v,(float,np.floating)) else v for k,v in row.items()})

def isolated(q):
    # Apply unit horizontal force at the attachment line, returning it
    # at end stations in simple-span proportions. No weak girder stiffness.
    out=[]
    for j in (*RAFT,*POST):
        ka,kp=(None,0) if j in RAFT else (0,None)
        K=support(q,(ka,kp,None),[j])
        idx=[0,1,3*j-1,44,45]
        # Condense the other post's translation and fix internal rotations
        # for this pure-translation path test. Released feet have free roll.
        if j in POST:
            other=3*(sum(POST)-j)-1
            K=K-np.outer(K[:,other],K[other])/K[other,other]
        C=K[np.ix_(idx,idx)]
        x=q['coords'][0,2]-q['coords'][j,2]
        rhs=np.array([x/LENGTH-1,0,1,-x/LENGTH,0])
        assert np.linalg.eigvalsh(C)[0]>0
        k=1/(rhs@np.linalg.solve(C,rhs))
        # For the raised posts, also release all interior rotations and
        # apply the same unit pull at the actual seat height, with reactions
        # at the end flange centroids. Account for the girder's slight slope.
        seat_k=None
        if j in POST:
            matrix=support(q,(0,None,None))
            forces=np.zeros(len(matrix))
            forces[[0,3*j-1,44]]=rhs[[0,2,3]]
            forces[[1,45]]=H/2*forces[[0,44]]
            forces[3*j]=6.6*q['T'][0,1,1]
            forces[3*j+1]=-6.6*q['T'][0,0,1]
            displacement=np.linalg.lstsq(matrix,forces,rcond=1e-8)[0]
            assert abs(matrix@displacement-forces).max()<1e-6
            seat_k=1/(forces@displacement)
            assert abs(seat_k/k-1)<.01
        out.append(dict(mark=('LT.R%02d'%(RAFT.index(j)+1) if j in RAFT else 'E.clerestory' if j==4 else 'E.W3'),
                        station=x,interval=min(x,LENGTH-x),stiffness=k,free_rotation_post=seat_k))
    return sorted(out,key=lambda d:d['station'])

def elastic(q,label):
    opt=OPTIONS[label]
    d,a,z=linear(q,opt)
    w,sigma=warp(q,opt)
    env=support(q,opt)
    grid=elastic_grid(q['lengths'],2)
    K=stiffness(grid,2,env)
    down=downward(z)
    roots=np.array([root(K,stress(grid,t,v)) for t,v in zip(a[:59],down)])
    j=roots.argmin()
    g4=elastic_grid(q['lengths'],4)
    finer=root(stiffness(g4,4,env),stress(g4,a[j],down[j]))
    assert abs(finer/roots[j]-1)<.003,(label,roots[j],finer)
    return dict(condition=label,case=q['combos'][j],elastic_multiplier=finer,mesh_difference=abs(finer/roots[j]-1),
                unit_cb=ratios(q,a[:59]).max(),gradient=ratios(q,a[:59],True,True).max(),
                service_deg=np.degrees(abs(d[59:,:,3]).max()),warp_service_deg=np.degrees(abs(w[59:,:,3]).max()),
                warp_stress_ksi=sigma[:59].max()/1000,peak_roll_deg=np.degrees(abs(d[:59,:,3]).max()))

def foots(q,p):
    opt=OPTIONS['tied']
    for key,ks in STEPS.items():
        d,a,z=linear(q,opt,ks)
        free,jac=soften(q,opt,foot=ks,recover=True)
        m=np.abs((free-d.reshape(68,-1)@jac.T)*ks)
        w,_=warp(q,opt,foot=ks)
        if key=='free':
            assert abs(d-linear(p,opt)[0]).max()<1e-6
            assert abs(w-warp(p,opt)[0]).max()<1e-6
        yield dict(key=key,k_cler=ks[0],k_w3=ks[1],service_deg=np.degrees(abs(d[59:,:,3]).max()),
                warp_service_deg=np.degrees(abs(w[59:,:,3]).max()),strength_deg=np.degrees(abs(d[:59,:,3]).max()),
                cler_moment_lbin=m[:59,0].max(),w3_moment_lbin=m[:59,1].max())

def generate(folder):
    OUT.mkdir(exist_ok=True,parents=True)
    audit=[]; actions=[]; angles=[]; checks=[]; trial=[]; joints=[]; links=[]; extra=[]; bases=[]
    weights=json.loads((BASE/'results.json').read_text())['options']['match19']
    with (BASE/'checks.csv').open() as f:
        original={r['run']:r for r in csv.DictReader(f) if r['option']=='match19'}
    assert len(original)==5
    res={}
    paths=[]
    for name in MODELS:
        src=folder if name=='axis' else folder/name
        for tag in CASES:
            q=read(src,tag)
            a=q['trace']
            C=q['combos']
            assert q['audit']<.001 and q['support_count']==12 and q['residual'].max()<.001
            assert all(v.startswith('C') for v in C[:59]) and all(v.startswith('S') for v in C[59:])
            raw=ratios(q,a[:59])
            grad=ratios(q,a[:59],True,True)
            uniform=ratios(q,a[:59],False,True)
            post=ratios(q,a[:59],breaks=(4,))
            both=ratios(q,a[:59],breaks=POST)
            adj=ratios(q,a[:59],True)
            assert abs(raw.max()-q['dcr'])<.0001
            if name=='axis':
                assert abs(raw.max()-float(original[tag]['BE.upper_ratio']))<.0001
                assert abs(q['rw_dcr']-float(original[tag]['R-W1_ratio']))<1e-7
            coeff,quarters=cb(q,a[:59])
            xyz=q['coords']
            x=xyz[0,2]-xyz[:,2]
            dd=(q['d']@incidence(q)[0].T).reshape(-1,16,6)
            deg=np.degrees(dd[:,:,3])
            service=abs(deg[59:]).max(axis=1).argmax()+59
            strength=abs(deg[:59]).max(axis=1).argmax()
            ref=list(C).index(C3)
            meta=dict(model=name,run=tag)
            audit.append(dict(**meta,residual=float(q['audit']),condensed=q['residual'].max(),rw=float(q['rw_dcr']),
                         raw=raw.max(),uniform_table=uniform.max(),cb=coeff[ref],adjusted=grad.max(),governing=C[grad.argmax()],
                         gradient_legacy=adj.max(),cler_only=post.max(),both=both.max(),
                         max_torque_lbin=abs(a[:59,:,:,4]).max(),service_deg=abs(deg[service]).max(),service_case=C[service],
                         strength_deg=abs(deg[strength]).max(),strength_case=C[strength]))
            print(name,tag,round(raw.max(),4),round(grad.max(),4),round(abs(deg[service]).max(),3),flush=True)
            for j,lc in enumerate(C):
                key=dict(**meta,combo=lc)
                if j<59:
                    checks.append(dict(**key,raw=raw[j],uniform_table=uniform[j],cb=coeff[j],gradient_legacy=adj[j],adjusted=grad[j],
                        cler_only=post[j],both=both[j],peak_moment_lbin=abs(a[j,:,:,1]).max(),
                        quarter1=quarters[j,0],quarter2=quarters[j,1],quarter3=quarters[j,2],
                        reverse_lbin=a[j,:,:,1].max(),compression_lb=max(0.,a[j,:,:,0].max())))
                for h,part in enumerate(q['parts']):
                    angles.append(dict(**key,node=part,from_S3_in=x[h],roll_deg=deg[j,h],
                          east_in=dd[j,h,2],up_local_in=dd[j,h,1]))
                for h in range(15):
                    actions.append(dict(**key,from_in=x[h],to_in=x[h+1],
                        start_mz_lbin=a[j,h,0,1],end_mz_lbin=a[j,h,-1,1],torque_lbin=a[j,h,0,4],
                        peak_major_lbin=abs(a[j,h,:,1]).max(),peak_minor_lbin=abs(a[j,h,:,2]).max(),
                        peak_axial_lb=abs(a[j,h,:,0]).max(),peak_shear_lb=abs(a[j,h,:,3]).max()))
                if name=='seat':
                    for h,v in enumerate(q['links'][j]):
                        links.append(dict(**key,rafter='LT.R%02d'%(h+1),east_lb=v[0],up_lb=v[1],north_lb=-v[2],
                                     east_lbin=v[3],up_lbin=v[4],north_lbin=-v[5]))
            if name=='seat' and tag in PRIMARY:
                for l in isolated(q):paths.append(dict(run=tag,**l))
            if name!='axis':
                m=json.loads((src/(tag+'.json')).read_text())
                for postname,records in m['feet'].items():
                    for lc,v in records.items():
                        joints.append(dict(**meta,post=postname,combo=lc,**dict(zip(['Fx','Fy','Fz','Mx','My','Mz'],v))))
                for base,records in m['supports'].items():
                    for lc,v in records.items():
                        if lc in C:bases.append(dict(**meta,base=base,combo=lc,east_lb=v[0],north_lb=v[1],up_lb=v[2]))
                for k,v in m['members'].items():
                    extra.append(dict(**meta,member=k,section=v['section'],ratio=v['dcr'],mode=v['mode'],combo=v['combo'],
                                     flags=' / '.join(v['flags'])))
            if name=='roll':
                trial.extend([dict(run=tag,**v) for v in foots(q,read(folder/'seat',tag))])
            for k in OPTIONS:
                if name=='axis' and k!='tied':continue
                checks_el=elastic(q,k)
                res.setdefault('lateral',[]).append(dict(**meta,**checks_el))
            if tag in PRIMARY:
                # Thin the sampled plot only. The reports always use all stations.
                curve=[(x[h]+(x[h+1]-x[h])*j/N,-a[ref,h,j,1]/12000.) for h in range(15) for j in range(0,N+1,4)]
                res.setdefault('plots',{}).setdefault(name,[]).append(dict(run=tag,bending=curve,
                    service=list(zip(x,deg[service])),case=C[service],peak=abs(deg[service]).max()))
    mmax=max(r['peak_moment_lbin'] for r in checks if r['model']=='seat' and r['run'] in PRIMARY)
    pmax=max(r['compression_lb'] for r in checks if r['model']=='seat' and r['run'] in PRIMARY)
    rev=max(r['reverse_lbin'] for r in checks if r['model']=='seat' and r['run'] in PRIMARY)
    assert rev<1
    for r in paths:
        r['screen_lb']=.02*mmax/H+.01*pmax
        r['target']=(10*mmax/H+8*pmax)/(.75*r['interval'])
        r['fraction']=r['stiffness']/r['target']
    closed=benchmark()
    files=dict(runs=audit,strength=checks,angles=angles,girder=actions,connections=joints,
               rafters=links,restraint=paths,elastic=res['lateral'],spring=trial,members=extra,supports=bases)
    for k,v in files.items():csvfile(k,v)
    res.update(runs=audit,tests=trial,restraint=paths,options=OPTIONS,steps=STEPS,benchmark=closed,
               rows={k:len(v) for k,v in files.items()})
    def encoder(obj):
        if isinstance(obj,np.generic):return obj.item()
        raise TypeError(type(obj))
    (OUT/'results.json').write_text(json.dumps(res,default=encoder,separators=(',',':'),allow_nan=False)+'\n')
    page=(HERE/'page.html').read_text()
    assert page.count('/*RESULTS*/')==1
    (OUT/'index.html').write_text(page.replace('/*RESULTS*/',(OUT/'results.json').read_text().strip()))
if __name__=='__main__':generate(Path(sys.argv[1]))

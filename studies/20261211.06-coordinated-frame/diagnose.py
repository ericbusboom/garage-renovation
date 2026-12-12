"""Trace the lowest elastic mode, holding plan and supports constant."""
from coordinated import *
from iterate import System, eigsh

def inspect(cap,*,load_builder,**kw):
    import analysis
    base=layout(cap,'original')
    import copy
    summary={}
    for name in sys.argv[1:]:
        f=copy.deepcopy(base)
        if name=='loose':
            f.pinned_ends.append(('West wall post','West post.bearing'))
        if name in ('design','deck','continuous','wind'):
            for member,(b,t) in TRIAL.items():
                f.section_of[member]=sections.hss_square(b,t)
        if name.startswith('size'):
            for key in ('BR-N-1','BR-N-2','BR-NU-1','E.slope','W.slope'):
                f.section_of[key]=sections.hss_square(f.section_of[key].b,int(name[4:])/16)
        m,index=frame.build(f,omit=cap.removed)
        b=load_builder(f,m,index,cap.params,'B',cap=cap,deck_shear=kw['deck_shear'])
        modify(b,name)
        roof_fascia.add_analysis_nodes(m,cap,kw['mesh'])
        b.dead();b.separate_structure();b.roof_live();b.loft_live('L100',100)
        w=b.nodal_weights()
        for ax in ('X','Z'):
            for sign in (1,-1):
                b.seismic(ax,sign,w)
        check={c:v for c,v in combos().items() if c.startswith(('C2','C6+','C7+'))}
        for c,v in check.items():
            m.add_load_combo(c,{{'EY+':'EZ-','EY-':'EZ+'}.get(k,k):a for k,a in v.items()})
        m.analyze_linear(check_stability=True,check_statics=False)
        free,_,_=Analysis._partition_D(m)
        s=System(m,next(iter(check)),free)
        rows={}
        for case in check:
            d=m.D(case).ravel()
            kg=s.geometric(d)[free,:][:,free].tocsc()
            val,vec=eigsh(-kg,k=1,M=s.k,Minv=s.inverse,which='LA',v0=s.start,tol=1e-6)
            motion=np.zeros_like(d);motion[free]=vec[:,-1];xyz=motion.reshape(-1,6)
            norm=np.linalg.norm(xyz[:,:3],axis=1)
            nodes=sorted(m.nodes.values(),key=lambda n:-norm[n.ID])[:3]
            rows[case]=dict(factor=round(1/float(val[-1]),5),dominant=[n.name for n in nodes])
        print(name,'critical',sorted(rows.items(),key=lambda x:x[1]['factor'])[:2],'gravity',rows[next(iter(rows))],flush=True)
        summary[name]=dict(modes=rows)
        if name=='loose': continue
        ids={k:v for k,v in index.items() if f.members[k]['material']!='wood'}
        members=analysis._check_members(f,m,ids,analysis.unbraced_lengths(f,cap.removed),list(check),[],{})
        controlling=sorted([(round(v.dcr,4),k,v.combo) for k,v in members.items()],reverse=True)[:10]
        print(controlling,flush=True)
        summary[name]['critical']=controlling
    (HERE/'elastic-check.json').write_text(json.dumps(summary,indent=2)+'\n')
    raise Finished


if __name__=='__main__':
    with TemporaryDirectory() as temp,patch.object(loads,'seismic_coefficient',coefficient),patch.object(roof_fascia,'solve',inspect):
        try:
            accepted_crane.run_state(Path(temp),'/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD','deployed',['second'])
        except Finished:
            pass

"""Whole-frame resultant and concurrent story response records."""
import numpy as np


def recovery(b,f):
    m=b.model
    checks,drifts,bases = {},{},{}
    nodes=sorted(m.nodes.values(),key=lambda n:n.ID)
    p=np.array([(n.X,n.Y,n.Z) for n in nodes])
    def resultant(v):
        return np.r_[v[:,:3].sum(axis=0),(np.cross(p,v[:,:3])+v[:,3:]).sum(axis=0)]
    for c in m.load_combos:
        loads=(m.P(c)-m.FER(c)).reshape(-1,6)
        reaction=np.zeros_like(loads)
        for n in nodes:
            if n.support_DY:
                reaction[n.ID]=[getattr(n,'Rxn'+q)[c] for q in ('FX','FY','FZ','MX','MY','MZ')]
                bases.setdefault(n.name,{})[c]=[round(float(v),3) for v in (n.RxnFX[c],-n.RxnFZ[c],n.RxnFY[c])]
        d=m.D(c).ravel()
        geo=(m.study.geometric(d)@d).reshape(-1,6)
        error=resultant(loads+reaction-geo)
        checks[c]=dict(force_lb=round(float(max(abs(error[:3]))),6),
                       moment_lbin=round(float(max(abs(error[3:]))),5),
                       pd_moment_lbin=resultant(geo)[3:].round(4).tolist(),
                       applied=resultant(loads).round(3).tolist())
        if not c.startswith(('C6','C7','S5')):continue
        for site,lo,hi in [('W4','@-34,268','-34,268'),('N1','N1.top','40.35,268'),
                          ('N2','@211.5,268','211.5,268'),('W3','@-34,185','-34,185'),
                          ('east','@211.5,185','211.5,185'),('W2','@-34,71','-34,71'),
                          ('clerestory','@211.5,71','211.5,71')]:
            loft=m.nodes[lo]
            top=m.nodes['Fascia at '+hi+' underside']
            a=np.array([loft.DX[c],-loft.DZ[c]])
            z=np.array([top.DX[c],-top.DZ[c]])
            drifts.setdefault(site,{})[c]=np.r_[a,z-a,z].round(6).tolist()
    print('residuals',max(v['force_lb'] for v in checks.values()),max(v['moment_lbin'] for v in checks.values()),flush=True)
    return dict(resultant_checks=checks,level_response=drifts,support_cases=bases,
                solver_sections={k:s.name for k,s in f.section_of.items() if k in b.index})

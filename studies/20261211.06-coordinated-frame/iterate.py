"""Study-only continuation of PyNite 3.2's elastic P-delta step for bilateral frames."""
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import splu, LinearOperator, eigsh
from Pynite import Analysis


class System:
    """Reuse elastic stiffness and each released member's geometric matrix per unit force."""
    def __init__(self,m,case,free):
        assert not any(e.tension_only or e.comp_only for e in (*m.members.values(),*m.springs.values()))
        self.free = free
        self.K = m.Ke(case,check_stability=True).tocsc()
        self.k = self.K[free,:][:,free].tocsc()
        self.lu = splu(self.k)
        self.inverse = LinearOperator(self.k.shape, matvec=self.lu.solve)
        self.start = np.random.default_rng(27).normal(size=len(free))
        terms = [e for p in m.members.values() for e in p.sub_members.values()]
        self.dof = np.array([[6*n.ID+i for n in (e.i_node,e.j_node) for i in range(6)] for e in terms])
        self.strain = np.array([e.material.E*e.section.A/e.L()*(e.T()[6]-e.T()[0]) for e in terms])
        matrices = np.stack([e.Kg(1.) for e in terms])
        self.idx,i,j = np.nonzero(matrices)
        self.ij = self.dof[self.idx,i],self.dof[self.idx,j]
        self.g = matrices[self.idx,i,j]
        self.audit = {}
        self.first = None

    def geometric(self,d):
        force = np.einsum('ij,ij->i',self.strain,d[self.dof])
        return coo_matrix((self.g*force[self.idx],self.ij),shape=self.K.shape).tocsc()

    def solve(self,m,c,rhs,restrained,d2,linear=False):
        d = np.zeros(self.K.shape[0])
        d[self.free] = self.lu.solve(rhs)
        initial = d.copy()
        factor = None
        if c.startswith('C'):
            kg = self.geometric(d)[self.free,:][:,self.free].tocsc()
            vals,vec = eigsh(-kg,k=1,M=self.k,Minv=self.inverse,which='LA',v0=self.start,
                        return_eigenvectors=True,tol=1e-6)
            val=vals[0]
            motion = np.zeros_like(d)
            motion[self.free] = vec[:,0]
            norms = np.linalg.norm(motion.reshape(-1,6)[:,:3],axis=1)
            top = sorted(m.nodes.values(),key=lambda n:-norms[n.ID])[:4]
            mode = [n.name for n in top]
            if c.startswith(('C2','C6+ [EX+ 0.3Y+ T-1]')):
                print(c,round(1/val,3),mode,flush=True)
            factor = round(1/float(val),5) if val>0 else None
        for step in range(1,32):
            g = self.geometric(d)
            if linear:
                break
            k = self.k + g[self.free,:][:,self.free]
            new = splu(k).solve(rhs)
            delta = np.max(abs(new-d[self.free]))
            d[self.free] = new
            if step==1:
                two_step = d.copy()
            if delta<3e-8:
                break
        else:
            raise RuntimeError(f'No P-delta convergence for {c}, change {delta}')
        assert np.isfinite(d).all()
        Analysis._store_displacements(m,d[self.free,None],d2,self.free,restrained,m.load_combos[c])
        m.solution = 'Linear' if linear else 'P-Delta'
        g = self.geometric(d)
        if self.first is None or c.startswith('C6') and c.endswith('[EX+]'):
            # Compare against PyNite's own global assembly, including releases.
            check = m.Kg(c,first_step=False).tocsc()
            assert np.max(abs((g-check).data),initial=0)<.02
            self.first = c
        gd = g@d if not linear else np.zeros_like(d)
        residual = (self.K@d + gd)[self.free] - rhs
        self.audit[c] = dict(steps=step, elastic_factor=factor,dominant=mode if factor else [],
            max_eq_residual=float(np.max(abs(residual))),
            peak_linear_displacement_in=float(np.max(abs(initial.reshape(-1,6)[:,:3]))),
            max_change_from_two_steps_in=0 if linear else float(np.max(abs((two_step-d).reshape(-1,6)[:,:3]))))
        if step==1 and not linear:
            raise RuntimeError('No geometric update')
        if factor and factor<=1:
            print('Elastic instability',c,factor,flush=True)


def step(m,c,p,fer,free,fixed,d2,*args,**kwargs):
    assert not np.any(d2)
    if not hasattr(m,'study'):
        m.study = System(m,c,free)
    m.study.solve(m,c,(p-fer).ravel(),fixed,d2)

"""Solve the constrained regression in the curvature metric of past experience."""
from .structural_growth import Structural,np,UTILITY,require
from scipy.linalg import solve_triangular
from scipy.optimize import minimize

class Constrained(Structural):
    def consolidate(self,protect=True):
        candidate=np.linalg.solve(self.A,self.b)
        if not protect or not len(self.bound):
            self.w=candidate
            return
        # A = L L^T. Solve min ||u||^2/2 with w = w0 + L^-T u.
        # Add violated constraints on demand, then recheck ALL of them.
        L=np.linalg.cholesky(self.A)
        w0=candidate@UTILITY
        H=solve_triangular(L,self.constraints.T,lower=True).T
        rhs=self.bound-self.constraints@w0
        norms=np.linalg.norm(H,axis=1)
        require(np.all(norms>0),"zero comparison")
        H/=norms[:,None]
        rhs/=norms
        u=np.zeros_like(w0)
        active=np.zeros(len(H),bool)
        for j in range(80):
            gap=rhs-H@u
            if gap.max()<=1e-8:break
            ids=np.flatnonzero((gap>1e-9)&~active)
            require(len(ids)>0,"subproblem infeasible")
            active[ids[np.argsort(-gap[ids])[:64]]]=True
            G=H[active]
            b=rhs[active]
            res=minimize(lambda v:.5*(v@v),u,jac=lambda v:v,
                constraints=[dict(type="ineq",fun=lambda v:G@v-b,jac=lambda v:G)],
                method="SLSQP",options=dict(ftol=1.e-10,maxiter=300))
            require(np.isfinite(res.x).all()and np.min(G@res.x-b)>=-1.e-8,"projection failed")
            u=res.x
        delta=solve_triangular(L.T,u,lower=False)
        w=candidate+np.outer(delta,UTILITY)/(UTILITY@UTILITY)
        require(np.min(self.constraints@(w@UTILITY)-self.bound)>=-1.e-7,"unprotected")
        self.w=w

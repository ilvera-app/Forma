"""Use the same learned embedding when a project has many possible locations."""
from .project import Project
import numpy as np


class GuidedProject(Project):
    policy=None

    def focus(self,request,mind,budget=5,method="shared"):
        if self.policy is None or method!="shared":
            return super().focus(request,mind,budget,method)
        paths,x,prior=self.possibilities(request)
        est=mind.read("locate",x)
        candidates=[(p.replace("/"," ")," ".join(n for n,*_ in self.files[p].symbols[:70])+" "+
                     (self.files[p].body or "")[:2048]) for p in paths]
        scores=self.policy.embed(candidates,text=False)@self.policy.embed([request])[0]
        def norm(v):
            return (v-v.mean())/max(.05,float(v.std()))
        order=np.argsort(-(norm(est.p)+.45*norm(scores)),kind="stable")
        top=[]
        for j in order[:budget]:
            path=paths[j]
            f=self.files[path]
            top.append(dict(path=path,source=f.receipt,probability=float(est.p[j]),
                            query_score=float(prior[j]),spans=f.symbols[:10],neural=float(scores[j]),
                            depends_on=self.links[path],affected=self.close([path])))
        return top,est.latent[order[0]]

"""A common policy interface to the adaptive solver and project retrieval."""
import torch,numpy as np,math
from .horizon_sense import surface,pad,site_features,encode_code,INDEX,CONTEXT_WIDTH,TEXT_WIDTH,CODE_WIDTH
from .horizon_features import measure,proposal,OPS,OPID
from .horizon_model import load_weights
from .operations import parse
from .paths import sha,require


class Policy:
    def __init__(self,path):
        torch.set_num_threads(1)
        self.model=load_weights(path)
        self.identity=sha(path)

    @torch.inference_mode()
    def embed(self,records,*,text=True):
        data=[surface(x)for x in records] if text else [encode_code(name,body)for name,body in records]
        x=torch.from_numpy(pad(data,TEXT_WIDTH if text else CODE_WIDTH))
        return torch.cat([self.model.embed(v,text)for v in x.split(512)]).numpy()

    @torch.inference_mode()
    def guide(self,brief,rows,prior):
        z=self.model.relation(torch.from_numpy(measure(rows)[None,:]))
        p=self.model.plan(z).sigmoid()[0].tolist()
        return {k:.55*v+.9*p[OPID[k]] if k in OPID else v for k,v in prior.items()}

    @torch.inference_mode()
    def rank(self,brief,rows,proposals):
        if not proposals:return
        z=self.model.relation(torch.from_numpy(measure(rows)[None,:]))
        x=torch.tensor([proposal(p,len(rows[0][0]))for p in proposals],dtype=torch.float32)
        prob=self.model.survival(z.expand(len(proposals),-1),x).sigmoid().tolist()
        name=self.embed([brief])[0]
        codes=self.embed([("",p.text)for p in proposals],text=False)
        behavior=torch.nn.functional.normalize(self.model.align(z),dim=1)[0].numpy()
        score=codes@name
        semantic=codes@behavior
        for p,q,v,w in zip(proposals,prob,score,semantic):
            p.score=float(.42*p.score+.53*q+.15*float(v)+.10*float(w)-.018*p.cost)

    @torch.inference_mode()
    def operation(self,job,features,scores):
        _,f,node,kind=parse(job["masked"],job["hole"])
        x=torch.tensor(pad([site_features(f,node,kind)],CONTEXT_WIDTH))
        hints=torch.tensor(pad([surface(job["brief"])],TEXT_WIDTH))
        y=self.model.sites(x,hints)[0].numpy()
        return {op:float(.32*s+y[INDEX[kind,op]])for op,s in scores.items()}

"""Stateful nonlinguistic prediction. No labels beyond the events passed to observe()."""
from .concept_joint import load_joint,read_logits
from .concept_policy import tensor,form
from forma.paths import require
import numpy as np
import torch

class NeuralMind:
    def __init__(self,mode="adaptive",model=None):
        require(mode in ("adaptive","cold","frozen","rolling"),"memory mode")
        self.m=load_joint()if model is None else model
        self.mode=mode
        self.old=None
        self.context=None

    @torch.inference_mode()
    def observe(self,x,y,r):
        """Batched independent situations. Each has n interventions, d inputs,
        h outcome bits and two demonstrated judgments [desired, preserved].
        Retain effects across episodes. Learn preferences afresh on current evidence.
        """
        x,y,r=map(tensor,[x,y,r])
        require(x.ndim==3 and y.ndim==3 and x.shape[:2]==y.shape[:2]and r.shape==(*x.shape[:2],2),"shape")
        require(all(bool((v.abs()==1).all())for v in [x,y,r]),"expected signed binary values")
        b,n,_=x.shape
        mask=torch.zeros(b,dtype=torch.bool)
        accuracy=torch.full((b,),.5)
        tx,ty=x,y
        if self.old is not None and self.mode!="cold":
            a,c=self.old
            require(a.shape==x.shape and c.shape==y.shape,"batch domains changed")
            accuracy=(read_logits(self.m,form(self.m,a,c),x)*y>0).float().mean((1,2))
            mask=accuracy>=.62 if self.mode=="adaptive"else torch.ones_like(mask)
            # Compute both forecasts, using the larger context only on retained rows.
            tx=torch.cat([a,x],1)
            ty=torch.cat([c,y],1)
        if self.mode!="frozen"or self.old is None:self.old=x.clone(),y.clone()
        state=form(self.m,x,y)
        if mask.any():
            expanded=form(self.m,tx,ty)
            # The mask selects which stream can reuse the extra evidence.
            self.expanded=expanded
        else:self.expanded=None
        self.mask=mask
        self.context=(state,form(self.m,y,r),form(self.m,x,r))
        return dict(agreement=accuracy.tolist(),retained=mask.tolist())

    def effects(self,q):
        expect=read_logits(self.m,self.context[0],q)
        if self.expanded is not None:
            extended=read_logits(self.m,self.expanded,q)
            expect=torch.where(self.mask[:,None,None],extended,expect)
        return torch.tanh(expect*.5)

    @torch.inference_mode()
    def predict(self,q):
        require(self.context is not None,"observe first")
        q=tensor(q)
        s,_,_,goal,conf=self.m.imagine(self.context,q)
        if self.expanded is not None:
            a,_,_,g,c=self.m.imagine((self.expanded,*self.context[1:]),q)
            s=torch.where(self.mask[:,None,None],a,s)
            goal=torch.where(self.mask[:,None,None],g,goal)
            conf=torch.where(self.mask[:,None],c,conf)
        return dict(state=s.sigmoid().numpy(),goals=goal.sigmoid().numpy(),confidence=conf.sigmoid().numpy(),
                    choice=goal.sigmoid().prod(2).argmax(1).numpy())

    @torch.inference_mode()
    def two_steps(self,start,actions):
        """Predict from a start state and action vocabulary without seeing test outcomes."""
        start=tensor(start)
        actions=tensor(actions)
        b=len(start);k=len(actions)
        u=actions[None].expand(b,k,-1)
        first=torch.cat([start[:,None].expand(b,k,-1),u],-1)
        mid=self.effects(first)
        keep=read_logits(self.m,self.context[1],mid).sigmoid()[:,:,1]
        second=torch.cat([mid[:,:,None,:].expand(b,k,k,-1),u[:,None].expand(b,k,k,-1)],-1).flatten(1,2)
        final=self.effects(second)
        value=read_logits(self.m,self.context[1],final).sigmoid().prod(2)
        utility=keep[:,:,None]*value.reshape(b,k,k)
        idx=utility.flatten(1).argmax(1)
        return torch.stack([idx//k,idx%k],1).tolist()

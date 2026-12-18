"""A finite family of observed behaviors with a separate outside possibility.

Each nonnegative integer encodes the true replies for a single possible world.
Neither a posterior preference nor a repeated measurement closes the family.
"""
from __future__ import annotations
from dataclasses import dataclass

@dataclass(frozen=True)
class Inference:
    consistent:bool
    support:int
    yes:int
    no:int
    observed:int
    unrestricted:bool

class Catalogue:
    @classmethod
    def from_matrix(cls,x):
        """Rows are observations, columns possible states. Drop duplicate states."""
        import numpy as np
        x=np.asarray(x)
        if x.ndim!=2 or min(x.shape)<1 or x.dtype.kind not in 'biu' or x.min()<0 or x.max()>1:raise ValueError('binary matrix required')
        states=[int.from_bytes(bytes(z),'little')for z in np.packbits(x.T,axis=1,bitorder='little')]
        v=cls(len(x),states)
        unique={}
        for i,k in enumerate(states):unique.setdefault(k,i)
        by_row=np.packbits(x[:,list(unique.values())],axis=1,bitorder='little')
        v._mask={i:int.from_bytes(bytes(z),'little')for i,z in enumerate(by_row)}
        return v
    def __init__(self,width,states):
        if type(width)is not int or width<1:raise ValueError('invalid width')
        worlds=tuple(dict.fromkeys(states))
        self.every=(1<<width)-1
        if not worlds or any(type(v)is not int or v<0 or (v&~self.every)for v in worlds):raise ValueError('invalid states')
        self.states=worlds
        self.width=width
        self._mask={}
        self.full=(1<<len(worlds))-1
    def indexed(self,i):
        if type(i)is not int or i<0 or i>=self.width:raise ValueError('invalid channel')
        if i not in self._mask:
            b=1<<i
            self._mask[i]=sum(1<<j for j,v in enumerate(self.states)if v&b)
        return self._mask[i]
    def candidates(self,values,bad=0):
        if type(bad)is not int or not 0<=bad<=2:raise ValueError('unsupported corruption')
        errors=[self.full]+[0]*bad
        observed=0
        for i,k in values:
            if type(k)is not int or k not in (0,1):raise ValueError('invalid outcome')
            match=self.indexed(i)
            if not k:match=self.full^match
            if observed&(1<<i):raise ValueError('observations must be distinct')
            observed|=1<<i
            errors=[(e&match)|(errors[j-1]&~match if j else 0)for j,e in enumerate(errors)]
        return sum(errors),observed

    def conclude(self,values,*,open_world=True,bad=0):
        """Conclusions concern only as-yet unmeasured channels."""
        if type(open_world)is not bool:raise ValueError('must specify scope')
        compatible,observed=self.candidates(values,bad)
        n=compatible.bit_count()
        if open_world:return Inference(True,n,0,0,observed,True)
        if not n:return Inference(False,0,0,0,observed,False)
        yes=no=self.every&~observed
        while compatible and (yes or no):
            bit=compatible&-compatible
            first=self.states[bit.bit_length()-1]
            yes&=first
            no&=~first
            compatible^=bit
        return Inference(True,n,yes,no,observed,False)

    def partition(self,values,probes):
        mask,used=self.candidates(values)
        n=mask.bit_count()
        if n<2:return None
        best,j=0,None
        for v in probes:
            if used&(1<<v):continue
            k=(mask&self.indexed(v)).bit_count()
            gain=k*(n-k)
            if gain>best:best,j=gain,v
        return j

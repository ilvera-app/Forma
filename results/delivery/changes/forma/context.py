"""Challenge an apparent equivalence of actions on both sides of their occurrence."""
from __future__ import annotations

import itertools
import random

from .roles import Roles
from .paths import require


class Context(Roles):
    def discover(self,examples,seed):
        super().discover(examples,seed)
        start=self.reader.cost
        upper=min(self.reader.budget,start+self.reader.budget//5)
        self.inspections=[]
        if len(self.classes)==self.reader.width:return
        rng=random.Random(seed)
        # Interleave diverse histories and futures. Never reveal the world labels.
        contexts=list(itertools.product(self.classes,repeat=2))
        rng.shuffle(contexts)
        for before,after in contexts:
            if len(self.classes)==self.reader.width:break
            if self.reader.cost+self.reader.width>upper:break
            alternatives=[(a,b)for a in self.actions if (b:=self.classes[self.names[a]])!=a]
            rng.shuffle(alternatives)
            for x,y in alternatives:
                if self.reader.cost+2>upper:break
                u,v=(before,x,after),(before,y,after)
                left=self.reader(u)
                right=self.reader(v)
                if left==right:continue
                if self.reader.cost+self.reader.width-2>upper:break
                require(self.classify((before,),(after,)),"Evidence lost")
                self.inspections.append(dict(a=u,b=v,first=left,second=right))
                break
        self.spent=self.reader.cost-start

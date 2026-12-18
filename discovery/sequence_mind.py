"""Temporal research API. There is no privileged access to the state of the process."""
from .temporal import explore,simulate
from .concepts import Archive,compose
from .relation_trial import bound
from .fast import reverse
from .reverse_compile import compose as four_steps
import struct

class SequenceMind:
    def __init__(self):
        self.archive=Archive()
        self.machine=None

    def learn(self,observe,*,reports=(),budget=1200,seed=0,transfer=True):
        """observe accepts a tuple of 0..3, resets on every call and returns a terminal integer."""
        if budget<5:raise ValueError("need empty word and four actions")
        def checked(w):
            y=observe(w)
            if type(y)is not int:raise ValueError("expected integer sensor")
            return y
        hints=[tuple(w)for w in reports]
        if any(a not in range(4)for w in hints for a in w):raise ValueError("unknown control")
        result=explore(checked,budget,seed,bound(self.archive)if transfer else (),hints)
        if transfer and not result["errors"]:self.archive.update(result)
        self.machine=result["model"]
        self.proof=reverse(self.machine,[],depth=4)
        self.jump=four_steps(self.machine)
        return result

    def predict(self,actions):
        w=bytes(actions)
        if w and max(w)>3:raise ValueError("unknown control")
        i=0
        for a in reversed(w):
            i=self.proof[i][a]
            if i is None:break
            if i<0:return self.machine["sensors"][-i-1]
        i=0
        for key in struct.unpack("="+str(len(w)//4)+"I",w[:len(w)//4*4]):
            i=self.jump[key][i]
        for a in w[len(w)//4*4:]:i=self.machine["edges"][i][a]
        return self.machine["sensors"][i]

    def plan(self,observations):
        """A shortest predicted path visiting these sensor values as a subsequence."""
        return compose(self.machine,tuple(observations))

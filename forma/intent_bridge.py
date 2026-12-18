"""Read the request into a distribution over operators. No API name is supplied by the caller."""
import re
import numpy as np
from . import focus_intent,apprentice,discover as d
from .paths import sha,read,require,STATE,HOME
from .transfer import phrase,language

def vocabulary():
    # Enumerate ordinary primitive names from their type domains, with no intent labels.
    return sorted(set(op[0]for values in (("x y",),(("x","y"),))
                  for op,price in d.choices(values,("",))))

def attend(requests):
    names=vocabulary()
    bank=STATE/"focus/intent.npz"
    pin=read(HOME/"results/focus/intent-model.json")
    require(pin["model"]==sha(bank)and pin["features"]==sha(focus_intent.__file__),"Changed reader")
    model=apprentice.Forest(bank)
    sensor=language()
    texts=[v for request in requests for v in (re.split(r"(?<=[.!?])\s",request)[0],request)]
    cache={t:phrase(t,sensor)for t in sorted(set(names+texts))}
    nv=np.asarray([cache[t]for t in names],dtype="f")
    tv=np.asarray([cache[t]for t in texts],dtype="f")
    x,_,base=focus_intent.features(names,texts,nv,tv)
    p=model.predict_proba(x.reshape(-1,x.shape[-1]))[:,1].reshape(x.shape[:2])[1::2]
    strength=.6*p/np.maximum(p.max(1,keepdims=True),.01)+.4*np.clip(base["encoder"][1::2],0.,1.)
    return [{n:float(.87*v/max(.20,row.max()))for n,v in zip(names,row)}for row in strength]

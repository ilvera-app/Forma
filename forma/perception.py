"""Learn a population prior and individual deviations from measured artifacts.

Perception happens once per artifact. The belief update consumes only an
explicit comparison and its scope. A single direction is never a vote.
"""
from __future__ import annotations

from collections import Counter
import hashlib
from functools import lru_cache
from io import BytesIO
import math
import os
from pathlib import Path
import re
import sys
import numpy as np

from .paths import MODELS,STUDY,read,sha,key,digest,require
from .taste import text_style,image_style,TERM,Panel,style_input
from .mind import normalized,sigmoid
from .evidence import expected_ambiguity,revise,simplex


def shingles(text,length=3072):
    """Hashed measurements of style. No file name, sender or stored solution identity."""
    text=text[:8192]
    tokens=TERM.findall(text)
    signs=["v"if t[0].isalpha() else "0"if t[0].isnumeric()else t for t in tokens]
    sequence=re.sub(r"\s+"," ",text.casefold())
    vec=np.zeros(length,"f")
    for section,stream,ngram in [(0,sequence,(3,4)),(1,signs,(2,3,4)),(2,tokens,(1,2))]:
        for n in ngram:
            raw=(stream[i:i+n] for i in range(len(stream)-n+1))
            for k,v in Counter(q if isinstance(q,str)else " ".join(q)for q in raw).items():
                signature=int.from_bytes(hashlib.blake2b(k.encode(),digest_size=4).digest(),"little")
                vec[section*1024+signature%1024]+=math.log1p(v)
    return normalized(vec.reshape(3,-1))


def code_signals(text):
    return [text_style(text),*shingles(text)]


def writing_signals(text):
    from .transfer import phrase
    words=text.split()
    segments=[" ".join(words[i:i+48])for i in range(0,min(240,len(words)),48)]or[""]
    sample=np.stack([phrase(s)for s in segments])
    return [text_style(text),sample.mean(0),sample.std(0)]


@lru_cache(maxsize=1)
def eyes():
    """The same pinned processor as the earlier website study, loaded from disk on demand."""
    os.environ["HF_HUB_OFFLINE"]="1"
    os.environ["HF_HUB_DISABLE_PROGRESS_BARS"]="1"
    os.environ["TRANSFORMERS_OFFLINE"]="1"
    if str(STUDY)not in sys.path:
        sys.path.insert(0,str(STUDY))
    import pixels
    from transformers import Dinov2Model
    for name,pin in read(pixels.DINO/"sources.json").items():
        require(sha(pixels.DINO/name)==pin["digest"],"Different visual model")
    require(sha(pixels.__file__)==read(STUDY/"visual-pages.json")["extractor"],"Different visual processing")
    model=Dinov2Model.from_pretrained(str(pixels.DINO),local_files_only=True,use_safetensors=True).eval()
    return pixels,model


@lru_cache(maxsize=32)
def appearance(blob):
    from PIL import Image
    with Image.open(BytesIO(blob))as im:
        require(im.width*im.height<18000000,"Large viewport")
    sensor,model=eyes()
    x,tiny=sensor.read(BytesIO(blob),(308,196))
    y=sensor.encode(model,x[None])[0]
    return [*y,tiny.astype("f").reshape(-1)/255.]


def perceive(domain,raw):
    if domain=="visual":
        return appearance(raw)
    if domain=="writing":
        return writing_signals(raw.decode())
    return code_signals(raw.decode())


def matrix(measures):
    return [np.stack(parts).astype("f")for parts in zip(*measures,strict=True)]


class Population:
    """One anonymous profile per learned reaction pattern. No stored personal demographics."""
    def __init__(self,domain,count=50,path=None):
        self.domain=domain
        name=path or MODELS/f"observers-{domain}-{count}.npz"
        self.identity=sha(name)
        with np.load(name,allow_pickle=False)as data:
            self.data={k:data[k]for k in data.files}
        self.prior=self.data["prior"].astype("d")
        self.temperature=float(self.data["temperature"])
        require(str(self.data["domain"])==domain and len(self.prior)==count and
                self.temperature>0 and (self.prior>0).all()and abs(self.prior.sum()-1)<1.e-6,
                "Invalid perception state")
        self.common=float(self.data["shared"])

    def coordinates(self,signals):
        d=self.data
        require(len(signals)==len(d["scales"]),"Wrong sensor set")
        x=[]
        for i,v in enumerate(signals):
            r=(np.asarray(v,dtype="f")-d[f"mean{i}"])*d[f"inverse{i}"]
            x.append(r*d["scales"][i])
        inputs=np.hstack(x)
        views=inputs@d["coefficients"]+d["bias"]
        require(views.shape==(len(inputs),len(self.prior))and np.isfinite(views).all(),"Unreadable response")
        return views.astype("d")

    def traits(self,items):
        return self.coordinates(matrix([perceive(self.domain,r)for r in items]))

    def initial(self,mem,scope):
        if mem is None:
            n=len(self.prior)
            return dict(model=self.identity,scope=scope,mass=self.prior.tolist(),experiences=0,
                 tension=[0.]*n,movement=[0.]*n,delight=[0.]*n,curiosity=[.5]*n)
        require(mem["model"]==self.identity and mem["scope"]==scope and scope,
                "Feedback belongs to a different project, person or model")
        require(len(mem["mass"])==len(self.prior)and all(0<w<=1 for w in mem["mass"])and
                abs(sum(mem["mass"])-1)<1.e-6,"Invalid personal history")
        return dict(mem)

    def revise(self,mem,left,right,choice,scope):
        require(choice in ("first","second","tie")and scope,"Missing pairwise reply")
        state=self.initial(mem,scope)
        before=np.asarray(state["mass"],float)
        p=self.likelihood(left,right)
        outcomes=np.column_stack([p*p,(1-p)**2,2*p*(1-p)])
        likelihood=outcomes[:,("first","second","tie").index(choice)]
        # Repeated pair feedback from one person is correlated. Discount overconfidence.
        reliability=float(self.data["reliability"])
        adjusted=np.power(likelihood.clip(1.e-6),reliability)
        weights,evidence=revise(before,adjusted,smoothing=.04)
        weights=simplex(weights.clip(1.e-11))
        feeling=-np.log(likelihood.clip(1.e-6))
        state.update(experiences=state["experiences"]+1,mass=weights.tolist(),
                     tension=(.78*np.array(state["tension"])+.22*feeling).tolist(),
                     curiosity=(.66*np.array(state["curiosity"])+.34*4*p*(1-p)).tolist(),
                     delight=(.68*np.array(state["delight"])+.32*likelihood).tolist(),
                     movement=np.log(weights/before).tolist(),likelihood=float(before@likelihood))
        return state

    def likelihood(self,left,right):
        return sigmoid((np.asarray(left)-np.asarray(right))/self.temperature).clip(1.e-5,.99999)

    def assess(self,mind,styles,hints,scope,mem=None,*,traits):
        state=self.initial(mem,scope)
        w=np.asarray(state["mass"])
        m=len(traits)
        require(m==len(styles)==len(hints)and m>0 and len(traits[0])==len(w),"Incompatible stimuli")
        predicted=mind.read("prefer",style_input(self.domain,styles,hints))
        common=sigmoid(predicted.logits-predicted.logits.mean())
        pairs=[(i,j)for i in range(m)for j in range(i)]
        opinions=np.zeros_like(traits)
        next_question=None
        if pairs:
            p=np.stack([self.likelihood(traits[i],traits[j])for i,j in pairs])
            reply=np.stack([p*p,(1.-p)**2,2*p*(1-p)],axis=2)
            info=expected_ambiguity(reply,w)
            curiosity=np.array(state["curiosity"])
            tension=np.array(state["tension"])
            # Cost of repeatedly eliciting reactions from already stressed directions.
            interest=(4*p*(1-p))@(w*(.5+curiosity)/(1.+tension))
            which=int((info*(1+.18*interest)).argmax())
            next_question=dict(pair=list(pairs[which]),bits=float(info[which]),observed=None)
            for k,(i,j)in enumerate(pairs):
                opinions[i]+=p[k]
                opinions[j]+=1.-p[k]
            opinions/=m-1
        else:
            opinions+=.5
        personalized=opinions@w
        initial=opinions@self.prior
        spread=np.sqrt(((opinions-personalized[:,None])**2)@w)
        rating=(1.-self.common)*personalized+self.common*common
        return dict(domain=self.domain,scope=scope,model=self.identity,informative_pair=next_question,
                    estimate=rating.tolist(),shared=common.tolist(),personal=personalized.tolist(),
                    population=initial.tolist(),disagreement=spread.tolist(),views=opinions.tolist(),
                    mass=w.tolist(),history=state["experiences"],observed_liking=None,
                    brief_proxies=[list(map(float,h)) for h in hints],
                    recommendation=int(np.argmax(rating)),authority=None)

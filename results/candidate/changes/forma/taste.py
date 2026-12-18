"""Separate style, craft, fit, individual response and technical outcomes."""
from __future__ import annotations

from dataclasses import dataclass
import math
from collections import Counter
import re
import numpy as np

from .mind import normalized, sigmoid, squash
from .evidence import revise as condition_on_outcome, expected_ambiguity
from .paths import MODELS, require, sha

DOMAINS=("code","writing","visual")
COUNT=50
STYLE=72
TERM=re.compile(r"[^\W\d_]+(?:['_-][^\W\d_]+)*|\d+|[^\w\s]",re.UNICODE)


def _statistics(v):
    x=np.array(v if len(v) else [0],dtype="d")
    return [float(x.mean()),float(x.std()),float(x.min()),float(x.max()),float(np.mean(x==0))]


def text_style(s):
    """Cold-start perception. No list of preferred words, templates or producer identity."""
    text=s[:65536]
    lines=text.splitlines() or [""]
    tokens=TERM.findall(text)
    names=[v for v in tokens if v[0].isalpha()]
    freq=Counter(v.lower() for v in names)
    syllables=[len(re.findall("[aeiouy]+",k.lower())) for k in names]
    sentence=[len(m.split()) for m in re.split(r"[.!?;:\n]",text) if m.strip()]
    gaps=[len(l.expandtabs(4))-len(l.expandtabs(4).lstrip()) for l in lines]
    lengths=[len(l) for l in lines]
    n=max(1,len(text))
    out=[len(text),len(tokens),len(names),len(lines),len(freq),len(set(tokens)),
         len(freq)/max(1,len(names)),len(set(tokens))/max(1,len(tokens)),
         sum(l.isspace() for l in text)/n,sum(l.isdigit() for l in text)/n,
         sum(l.isupper() for l in text)/n,sum(l.isalpha() for l in text)/n]
    for v in (lengths,gaps,[len(t) for t in names],syllables,sentence,np.abs(np.diff(gaps))):
        out.extend(_statistics(v))
    for subset in ("{}","[]","()","<>","_","=","+*/%","-","'","\"","#",";","!",".",",","\\",chr(96),"|&",":","?","\t"):
        out.append(sum(text.count(c) for c in subset)/n)
    for k in (1,2,3,4):
        phrases=Counter(tuple(tokens[j:j+k]) for j in range(max(0,len(tokens)-k+1)))
        out.extend([len(phrases)/max(1,len(tokens)-k+1),max(phrases.values(),default=0)/max(1,len(tokens))])
    out.append(sum(1 for s in names if "_" in s or any(c.isupper() for c in s[1:]))/max(1,len(names)))
    require(len(out)==STYLE,"Style channel dimension")
    return squash(out)


def image_style(rgb):
    """Measure an actual viewport. Missing motion or interaction is never filled in."""
    a=np.asarray(rgb,dtype="d")/255
    require(a.shape==(12,16,3) and np.isfinite(a).all() and 0<=a.min()<=a.max()<=1,"Incomplete viewport")
    luma=a@np.array([.2126,.7152,.0722])
    sat=a.max(2)-a.min(2)
    dx=np.abs(np.diff(luma,axis=1))
    dy=np.abs(np.diff(luma,axis=0))
    out=[]
    for frame in (luma,sat,dx,dy,a[:,:,0],a[:,:,1],a[:,:,2]):
        out.extend(_statistics(frame.flatten()))
    for patch in (luma,sat):
        for row in np.array_split(patch,3,axis=0):
            for col in np.array_split(row,4,axis=1):
                out.append(float(col.mean()))
    out.extend([np.mean(luma<.15),np.mean(luma>.85),np.mean(sat>.4),
                np.abs(luma-luma[:,::-1]).mean(),np.abs(luma-luma[::-1]).mean()])
    per=np.histogram(luma,8,range=(0,1))[0]/luma.size
    out.extend(per.tolist())
    require(len(out)==STYLE,"Visual channel dimension")
    return np.array(out,dtype="f")


def camera(path):
    from PIL import Image,ImageOps
    with Image.open(path)as im:
        require(im.width*im.height<18000000,"Large viewport")
        clean=ImageOps.exif_transpose(im).convert("RGB")
        return image_style(np.asarray(clean.resize((16,12),Image.Resampling.BOX)))


def words(s):
    return {t.casefold() for t in TERM.findall(s)if len(t)>2}


def fit_hint(brief,text,reference=""):
    """Observations of word coverage and local conventions. Never a proof of relevance."""
    a,b,c=words(brief),words(text),words(reference)
    return [len(a&b)/max(1,len(a)),len(a&b)/max(1,len(b)),len(b&c)/max(1,len(b|c)),
            len(c)>0,len(a)>0,len(b)>0]


def style_input(domain,styles,hints=None):
    v=np.asarray(styles,dtype="f")
    if v.ndim==1:
        v=v[None]
    n=len(v)
    out=np.zeros((n,176),dtype="f")
    out[:,:STYLE]=v
    out[:,STYLE:2*STYLE]=v-v.mean(0)
    out[:,144+DOMAINS.index(domain)]=1
    if hints is not None:
        out[:,148:154]=hints
    return out


def _softmax(z):
    v=np.exp(z-z.max(axis=-1,keepdims=True))
    return v/v.sum(axis=-1,keepdims=True)


def fit_views(differences,person,choice,seed,count=COUNT,epochs=15):
    """Fit a mixture of comparison models to the response history of each observer."""
    r=np.random.default_rng(seed)
    _,owner=np.unique(person,return_inverse=True)
    x=np.asarray(differences,dtype="d")
    y=np.asarray(choice,dtype="d")
    require(x.shape==(len(y),STYLE) and len(y)==len(owner) and len(y)>0,"Empty preference data")
    norm=np.maximum(.025,x.std(0))
    d=(x/norm).clip(-4,4)/np.sqrt(STYLE)
    N=owner.max()+1
    counts=np.bincount(owner)
    base=np.zeros(STYLE)
    gram=d.T@d
    penalty=.013*len(y)/STYLE+1.
    for _ in range(7):
        p=sigmoid(d@base)
        grad=d.T@(y-p)-penalty*base
        base+=np.linalg.solve(d.T@(d*(p*(1-p))[:,None])+penalty*np.eye(STYLE),grad)
    residual=np.zeros((N,STYLE))
    np.add.at(residual,owner,d*(2*y-2*sigmoid(d@base))[:,None])
    residual/=np.sqrt(counts[:,None])
    projected=residual@np.linalg.solve(gram/max(1,len(y))+.02*np.eye(STYLE),np.eye(STYLE))
    centers=normalized(projected[r.choice(N,size=count,replace=N<count)])*2.7
    prior=np.full(count,1/count)
    # Soft EM with an annealed assignment. Components are correlated.
    for it in range(epochs):
        z=d@(base+centers).T
        pred=sigmoid(z)
        ll=y[:,None]*z-np.logaddexp(0,z)
        total=np.zeros((N,count))
        np.add.at(total,owner,ll)
        temp=1.65-1.10*min(1,it/8)
        q=_softmax(np.log(prior)+total/temp)
        prior=(q.sum(0)+2)/(N+2*count)
        weight=q[owner]
        h=weight.sum(0)
        grad=(weight*(y[:,None]-pred)).T@d
        force=(.001*h+0.20)[:,None]
        step=(grad-force*centers)/(.013*h[:,None]+.5)
        centers+=step.clip(-.7,.7)
        centers-=prior@centers
    return dict(base=base.astype("f"),centers=centers.astype("f"),prior=prior.astype("d"),norm=norm.astype("f"),
                owners=int(N),pairs=len(x))


@dataclass
class Panel:
    domain:str
    prior:np.ndarray
    norm:np.ndarray
    directions:np.ndarray
    identity:str

    @classmethod
    def from_model(cls, domain, path=None):
        require(domain in DOMAINS,"Unknown preference channel")
        path=path or MODELS/f"taste-{domain}.npz"
        with np.load(path,allow_pickle=False)as f:
            p=f["prior"]
            norm=f["norm"]
            directions=f["centers"]+f["base"]
        require(directions.shape==(len(p),STYLE) and norm.shape==(STYLE,) and
                np.isfinite(directions).all() and (p>0).all() and (norm>0).all() and
                abs(p.sum()-1)<1.e-7,"Invalid perspectives")
        return cls(domain,p,norm,directions,sha(path))

    def likelihood(self,left,right):
        d=((np.asarray(left)-np.asarray(right))/self.norm).clip(-4,4)/np.sqrt(STYLE)
        return sigmoid(self.directions@d).astype("d").clip(.00001,.99999)

    def revise(self,mem,left,right,choice,scope):
        """One comparison alters only the originating scope. A tie is a possible answer."""
        require(choice in ("first","second","tie") and scope,"No reply or scope")
        state=self.initial(mem,scope)
        mass=np.array(state["mass"],float)
        p=self.likelihood(left,right)
        a=p*p
        b=(1-p)**2
        reply={"first":a,"second":b,"tie":1.-a-b}[choice]
        posterior,evidence=condition_on_outcome(mass,reply.clip(1.e-7))
        after=np.maximum(posterior*evidence,1.e-12)
        after/=after.sum()
        state.update(mass=after.tolist(), experiences=state["experiences"]+1,
                     last_observation_probability=evidence,
                     tension=(.7*np.array(state["tension"])+.3*(-np.log(reply.clip(1.e-7)))).tolist(),
                     movement=np.log(after/mass).tolist())
        return state

    def initial(self,mem,scope):
        if mem:
            require(mem["scope"]==scope and mem["model"]==self.identity,"Different person, scope or model")
            w=np.asarray(mem["mass"],float)
            require(w.shape==self.prior.shape and (w>0).all() and abs(w.sum()-1)<1.e-6,"Invalid opinion weights")
            return dict(mem)
        return dict(model=self.identity,scope=scope,mass=self.prior.tolist(),experiences=0,
                    tension=[0.]*len(self.prior),movement=[0.]*len(self.prior))

    def assess(self,mind,styles,hints,scope,mem=None):
        x=style_input(self.domain,styles,hints)
        outlook=mind.read("prefer",x)
        state=self.initial(mem,scope)
        weights=np.asarray(state["mass"],dtype="d")
        m=len(styles)
        opinions=np.zeros((m,len(weights)))
        for i in range(m):
            for j in range(i):
                outcome=self.likelihood(styles[i],styles[j])
                opinions[i]+=outcome
                opinions[j]+=1-outcome
        opinions=opinions/(m-1) if m>1 else opinions+.5
        avg=opinions@weights
        dissent=np.sqrt(((opinions-avg[:,None])**2)@weights)
        grouped=outlook.logits-outlook.logits.mean()
        common=sigmoid(grouped)
        ranking=.5*common+.5*avg
        # A prospective disagreement can guide which pair to examine next.
        comparisons=[(i,j)for i in range(m)for j in range(i)]
        next_question=None
        if comparisons:
            p=np.stack([self.likelihood(styles[i],styles[j])for i,j in comparisons])
            law=np.stack([p*p,(1-p)**2,2*p*(1-p)],axis=2)
            info=expected_ambiguity(law,weights)
            which=int(np.argmax(info))
            next_question=dict(pair=list(comparisons[which]),bits=float(info[which]),observed=None)
        return dict(domain=self.domain,scope=scope,model=self.identity,
                    informative_pair=next_question,
                    estimate=ranking.tolist(),shared=common.tolist(),personal=avg.tolist(),
                    disagreement=dissent.tolist(),views=opinions.tolist(),mass=weights.tolist(),
                    history=state["experiences"],observed_liking=None,
                    brief_proxies=[list(map(float,h)) for h in hints],
                    recommendation=int(np.argmax(ranking)),authority=None)

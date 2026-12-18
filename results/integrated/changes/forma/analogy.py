"""Infer a reusable, role-bound source change from an observed intervention.

The same language-independent edit proposes a location, yields replacement
bytes, explains its bindings and can be reversed. Syntactic agreement is not
evidence of intended behavior. Never execute a proposed source change here.
"""
from __future__ import annotations

from collections import Counter,defaultdict
from dataclasses import dataclass
from functools import cached_property,lru_cache
import heapq
import itertools
from pathlib import PurePosixPath
import math
import re
import difflib

import numpy as np

from .paths import key,digest,require,canonical
from .project import Project,parse_python
from .mind import features

TOKEN=re.compile(r"""(?:"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|`(?:\\.|[^`\\])*`|[^\W\d]\w*|\d[\w.]*|===|!==|=>|->|::|<=|>=|==|!=|&&|\|\||\*\*|<<|>>|\+=|-=|\S)""",re.UNICODE)
PART=re.compile(r"[A-Z]+(?=[A-Z][a-z]|[^A-Za-z]|$)|[A-Z]?[a-z]+|\d+")
BRACKETS="()[]{}"


def category(token):
    if not token:return "boundary"
    if token[0]in "'\""+chr(96):return "string"
    if token[0].isdigit():return "number"
    if token[0].isalnum()or token[0]=="_":return "name"
    return token


def variable(token):
    return category(token)in {"name","number","string"}


def split(text):
    return tuple(TOKEN.findall(text))


def shape(tokens):
    return tuple(category(v) for v in tokens)


def fragment(path):
    return set(t.casefold() for t in PART.findall(path)if len(t)>1)


def indent(line):
    return line[:len(line)-len(line.lstrip())]


def common(a,b):
    return next((i for i,(l,r)in enumerate(zip(a,b))if l!=r),min(len(a),len(b)))


def contrast(a,b):
    left=common(a,b)
    right=common(a[left:][::-1],b[left:][::-1])
    return left,len(a)-right,len(b)-right


def iou(a,b):
    return len(a&b)/max(1,len(a|b))


def order_similarity(a,b):
    return difflib.SequenceMatcher(None,a,b,autojunk=False).ratio()


def overlap(a,b):
    return len(set(a)&set(b))/max(1,len(set(a)))


def shape_slots(tokens):
    ids={}
    return tuple((category(t),ids.setdefault(t,len(ids))) if variable(t) else t for t in tokens)


def raw_between(text,matches,start,stop):
    left=matches[start-1].end()if start else 0
    right=matches[stop].start()if stop<len(matches)else len(text)
    return text[left:right]


@dataclass(frozen=True)
class Edit:
    old:str
    new:str
    path:str
    line:int
    reason:str="observation"

    def __post_init__(self):
        require(type(self.line)is int and self.line>0 and self.old!=self.new and self.path,"Missing example")
        require(all(0<len(t)<=4096 and "\n"not in t and "\r"not in t for t in (self.old,self.new)),
                "One bounded source line per demonstration")

    @cached_property
    def identity(self):
        return key([self.path,self.line,self.old,self.new])

    @cached_property
    def before(self):
        return split(self.old)

    @cached_property
    def after(self):
        return split(self.new)

    @cached_property
    def zone(self):
        return contrast(self.before,self.after)

    @cached_property
    def removed(self):
        i,j,_=self.zone
        return self.before[i:j]

    @cached_property
    def added(self):
        i,_,k=self.zone
        return self.after[i:k]

    @cached_property
    def left(self):
        return self.before[:self.zone[0]]

    @cached_property
    def right(self):
        return self.before[self.zone[1]:]

    @cached_property
    def neighbors(self):
        return self.left[-2:]+self.right[:2]

    @cached_property
    def anchors(self):
        lost=[t for t in self.removed if variable(t)and t not in self.added]
        return tuple(sorted(set(lost),key=lambda t:(-len(t),t)))

    @cached_property
    def handle(self):
        return tuple(t for t in self.before if len(t)>=3 and variable(t))

    def reverse(self):
        return Edit(self.new,self.old,self.path,self.line,"inverse")

    def expression(self):
        return dict(id=self.identity,old=self.old,new=self.new,path=self.path,line=self.line,
                    removed=list(self.removed),added=list(self.added),context=[self.left,self.right],
                    premise=self.reason)

    def revise(self,text):
        lines=text.splitlines(keepends=True)
        require(0<self.line<=len(lines),"No such source line")
        prior=lines[self.line-1]
        require(prior.rstrip("\r\n")==self.old,"Stale source line")
        lines[self.line-1]=self.new+prior[len(self.old):]
        return "".join(lines)


def original(edit):
    """The literal substring baseline acts once on the earliest matching span."""
    p=edit.old.strip()
    q=edit.new.strip()
    i,j,k=contrast(p,q)
    return p[i:j],q[i:k]


def replace_atom(old,new,target):
    """Rebind a sub-word edit only when the old span occurs once in a peer atom."""
    if old==target:return new
    i,j,k=contrast(old,new)
    lost,add=old[i:j],new[i:k]
    if len(lost)>=2 and target.count(lost)==1:
        return target.replace(lost,add,1)
    if i==0 and j==0 and add and target[0]==old[0]:
        return add+target
    if i==j==len(old)and add and target[-1]==old[-1]:
        return target+add
    return None


@dataclass
class Proposal:
    edit:Edit
    match:tuple
    roles:dict
    descriptor:tuple
    prior:float
    route:str
    score:float=0.

    def explain(self):
        return dict(signature=self.edit.identity,old=self.edit.old,new=self.edit.new,index=self.edit.line,
                    path=self.edit.path,plan=self.route,roles=self.roles,alignment=list(self.match),
                    analogical_fit=self.prior,forecast=self.score,derived_from=self.edit.reason)


def rebinding(seed,tokens,first,last):
    """Unify relative positions, enforcing consistent argument substitution for repeated roles."""
    context=[]
    l,r,k=seed.zone
    slots=seed.before
    for i in range(1,min(l,first,10)+1):
        a,b=slots[l-i],tokens[first-i]
        if category(a)!=category(b):
            break
        context.append((a,b))
    for i in range(min(len(slots)-r,len(tokens)-last,10)):
        a,b=slots[r+i],tokens[last+i]
        if category(a)!=category(b):
            break
        context.append((a,b))
    core=list(zip(seed.removed,tokens[first:last]))
    roles={}
    invalid=set()
    consistent=0
    repeated=0
    for a,b in core+context:
        if variable(a) and category(a)==category(b):
            if a in roles:
                repeated+=1
                if b!=roles[a]:
                    invalid.add(a)
                else:
                    consistent+=1
            else:
                roles[a]=b
    for token in invalid:
        roles.pop(token,None)
    return roles,len(invalid),consistent,repeated


def printers(seed,src,spans,a,b,bindings):
    """Keep local formatting from the measured example and original surrounding bytes."""
    before=seed.before
    left,right,stop=seed.zone
    tokens=tuple(v[0]for v in spans)
    if before==tokens:
        yield indent(src)+seed.new.lstrip(),"identical"
        return
    lo=spans[a-1].end()if a else len(indent(src))
    hi=spans[b].start()if b<len(spans)else len(src.rstrip())
    new=seed.new.strip()
    new_spans=list(TOKEN.finditer(new))
    lead=new_spans[left-1].end()if left else 0
    end=new_spans[stop].start()if stop<len(new_spans)else len(new)
    insert=new[lead:end]
    if not left and a:
        insert=src[lo:spans[a].start()]+insert if a<len(spans)else " "+insert
    if stop==len(new_spans)and b<len(spans):
        insert+=src[spans[b-1].end():hi]if b else " "
    if left and not a:
        insert=insert.lstrip()
    if stop<len(new_spans)and b==len(spans):
        insert=insert.rstrip()
    def composed(replacement):
        return src[:lo]+replacement+src[hi:]
    exact=seed.removed==tokens[a:b]
    if bindings:
        adjusted=TOKEN.sub(lambda m:bindings.get(m[0],m[0]),insert)
        if adjusted!=insert or not exact:
            yield composed(adjusted),"bind"
    if exact:
        yield composed(insert),"literal"
    elif len(seed.removed)==len(seed.added)==b-a==1:
        peer=replace_atom(seed.removed[0],seed.added[0],tokens[a])
        if peer is not None:
            yield src[:spans[a].start()]+peer+src[spans[a].end():],"within"
    if not seed.added:
        yield composed(insert),"remove"


def positions(seed,tokens,allow_loose=True):
    """Lazy for long inputs. Identity and like-role fits compete for the same budget."""
    n=len(seed.removed)
    sig=shape(seed.removed)
    kinds=shape(tokens)
    sr=seed.right
    sl=seed.left
    for k in range(len(tokens)-n+1):
        if kinds[k:k+n]!=sig:
            continue
        left=common(sl[::-1],tokens[:k][::-1])
        right=common(sr,tokens[k+n:])
        exact=tokens[k:k+n]==seed.removed
        if n==0 and not left+right:
            continue
        if not exact and not (allow_loose and left+right>=1):
            continue
        if not (left or right or seed.anchors or seed.before==tokens):
            continue
        yield k,k+n,left,right,exact


def propose(seed,line,path,index,maximum=8,loose=True):
    if not line.strip() or len(line)>512 or line.lstrip().startswith(("#","//","/*","* ","<!--")):
        return []
    if not seed.removed and not seed.added:
        return []
    spans=list(TOKEN.finditer(line))
    tokens=tuple(v[0]for v in spans)
    if not tokens or len(tokens)>125 or tokens==seed.after:
        return []
    # Refrain from inventing a change where the example's discriminating token is entirely absent.
    shared=set(seed.before)&set(tokens)
    if not shared:
        return []
    picks={}
    slot_shape=shape_slots(tokens)==shape_slots(seed.before)
    for a,b,left,right,exact in positions(seed,tokens,loose):
        binding,conflicts,consistent,repeats=rebinding(seed,tokens,a,b)
        unmapped=sum(t not in binding for t in seed.added if t in seed.before and variable(t))
        l=min(len(seed.left),a)
        r=min(len(seed.right),len(tokens)-b)
        equivalent=seed.before==tokens
        near=left+right
        context=near/max(1,len(seed.left)+len(seed.right))
        both=(left>0 or a==len(seed.left)==0) and (right>0 or len(seed.right)==len(tokens)-b==0)
        aligned=slot_shape and a==len(seed.left)
        exact_words=sum(len(x)>=2 for x in shared)
        quality=(2.*equivalent+.9*aligned+.7*context+.36*both+.40*exact+
                 .05*min(8,near)+.12*min(5,exact_words)-.24*conflicts-.15*unmapped)
        for new,route in printers(seed,line,spans,a,b,binding):
            if (not new.strip()or split(new)==tokens or len(new)>1024 or
                new.strip().startswith(("#","//","/*")) or split(new)==seed.before):
                continue
            if len(seed.added)>0 and not seed.removed and len(seed.added)<=len(tokens):
                if tokens[a:a+len(seed.added)]==seed.added or tokens[max(0,a-len(seed.added)):a]==seed.added:
                    continue
            score=quality+.10*(route=="bind")+.12*(route=="within")
            if new in picks and picks[new].prior>=score:
                continue
            desc=(exact,equivalent,near,left,right,context,aligned,both,
                  a,b,len(tokens),len(seed.removed),len(seed.added),len(seed.left),len(seed.right),l,r,
                  conflicts,consistent,repeats,unmapped,len(binding),sum(v!=k for k,v in binding.items()),
                  slot_shape,len(shared),exact_words,seed.anchors and any(t in tokens for t in seed.anchors)or False,
                  a==len(seed.left),len(tokens)-b==len(seed.right),len(tokens)==len(seed.before),
                  len(tokens)==len(seed.after),len(new),len(line),len(seed.old),len(seed.new),
                  score,route=="bind",route=="identical",route=="literal",route=="within",route=="remove")
            edit=Edit(line,new,path,index,reason=seed.identity)
            picks[new]=Proposal(edit,(a,b),{k:v for k,v in binding.items()if k!=v},desc,score,route)
    return sorted(picks.values(),key=lambda p:-p.prior)[:maximum]


def filters(seed):
    """Estimate a cheap precondition using nearby unchanged symbols and the changed region."""
    markers=list(dict.fromkeys([*seed.anchors,*seed.neighbors,*seed.handle]))
    columns=[k for k in markers if len(k)>=3]
    if not columns:
        columns=[v for v in markers if len(v)>1]
    central=seed.anchors[:3]or tuple(x for x in seed.neighbors if len(x)>1)
    if central:
        return central[:3],tuple(columns[:7])
    if columns:
        return tuple(sorted(columns,key=lambda s:-len(s))[:3]),tuple(columns[:7])
    return tuple(markers[:3]or seed.before[:1]),tuple(markers[:6])


def sweep(seed,files,limit=900):
    """Stream broad observations, retain only the most promising local contexts."""
    primary,extra=filters(seed)
    old=seed.old.strip()
    needle=seed.removed
    before=seed.left[-1] if seed.left else ""
    after=seed.right[0]if seed.right else ""
    hot=(list(primary)+[t for t in extra if len(t)>2])[:5]
    paths=set()
    counts=Counter()
    heap=[]
    peers={}
    shape0=len(old)
    loose=not seed.anchors
    for name,text in files:
        if name==seed.path:
            continue
        counts["files"]+=1
        counts["chars"]+=len(text)
        if not any(t in text for t in hot):
            continue
        counts["touched"]+=1
        lines=text.splitlines()
        for i,s in enumerate(lines):
            if not s or len(s)>512:
                continue
            hits=sum(t in s for t in primary)
            if not hits and not (loose and len(extra)>1 and sum(t in s for t in extra)>=2):
                continue
            stripped=s.strip()
            if not stripped or stripped.startswith(("#","/*","//","* ","<!--")):
                continue
            counts["open"]+=1
            near=sum(t in s for t in extra)
            ratio=min(shape0,len(stripped))/max(shape0,len(stripped))
            edge=int(bool(before and before in s))+int(bool(after and after in s))
            cost=8*(old==stripped)+1.4*hits+.45*near+.32*edge+ratio
            local="\n".join(lines[max(0,i-2):i]+lines[i+1:i+3])
            entry=(cost,-counts["open"],name,i+1,s,local)
            if len(heap)<limit:
                heapq.heappush(heap,entry)
            elif entry[:2]>heap[0][:2]:
                heapq.heapreplace(heap,entry)
    counts["shortlist"]=len(heap)
    return sorted(heap,reverse=True),dict(counts)


def raw_options(seed,near,maximum=256):
    offers=[]
    for rank,(rough,position,path,i,line,local) in enumerate(near):
        for v in propose(seed,line,path,i):
            offers.append((v.prior,rough,-rank,v,local))
    offers.sort(key=lambda t:(-t[0],-t[1],-t[2]))
    return [(v,local)for prior,rough,rank,v,local in offers[:maximum]],len(offers)


def observations(seed,options,proximity=""):
    """All candidates for a change share a single calibration set and relative coordinates."""
    if not options:
        return np.empty((0,176),dtype="f")
    seen=set(seed.before)
    old=seed.before
    new=seed.after
    f0=fragment(seed.path)
    text0=fragment(proximity)
    pp=PurePosixPath(seed.path).parent
    group=Counter(t.edit.path for t,_ in options)
    repeated=Counter((t.edit.path,t.edit.line)for t,_ in options)
    lines=Counter(t.edit.old.strip()for t,_ in options)
    names=Counter(t.route for t,_ in options)
    features_=[]
    for row,text in options:
        plan=row.edit
        a,b=plan.before,plan.after
        query=fragment(plan.path)
        before=set(a)
        after=set(b)
        pair=shape_slots(a)
        earlier=shape_slots(old)
        values=list(row.descriptor)
        values.extend([order_similarity(earlier,pair),order_similarity(old,a),order_similarity(new,b),
            iou(before,seen),iou(after,set(new)),overlap(seed.neighbors,a),
            overlap(seed.anchors,a),iou(f0,query),iou(text0,fragment(text)),
            PurePosixPath(plan.path).parent==pp,len(query),group[plan.path],
            repeated[plan.path,plan.line],lines[plan.old.strip()],names[row.route],
            abs(len(indent(plan.old))-len(indent(seed.old))),len(indent(plan.old)),
            abs(len(a)-len(old)),abs(len(b)-len(new)),len(before-seen),len(after-set(new)),
            len(before&seen),len(after&set(new)),len(plan.removed),len(plan.added),
            abs(len(plan.removed)-len(seed.removed)),abs(len(plan.added)-len(seed.added)),
            sum(t in before for t in seed.added),sum(w in a for w in seed.handle),len(seed.handle),
            (len(a)-len(b))==(len(old)-len(new)),len(set(row.roles.values()))==len(row.roles),
            len(plan.path.split("/")),len(seed.path.split("/")),len(options),
            any(x in after for x in seed.anchors),len(row.roles),
            sum(len(t)>2 for t in row.roles),stripped_ratio(plan.old,seed.old),
            sum(1 for x in seen if x in text)])
        features_.append(values)
    x=np.asarray(features_,dtype="f")
    z=np.sign(x)*np.log1p(abs(x))
    centered=(z-z.mean(0))/np.maximum(.3,z.std(0))
    return features(np.hstack((z,centered)))


def stripped_ratio(a,b):
    return min(len(a.strip()),len(b.strip()))/max(1,len(a.strip()),len(b.strip()))


def inspect(seed,files,reader=None,*,limit=900,maximum=256,proximity=""):
    near,stats=sweep(seed,files,limit)
    offers,total=raw_options(seed,near,maximum)
    stats.update(alternatives=total,retained=len(offers))
    x=observations(seed,offers,proximity)
    options=[v for v,t in offers]
    if reader and len(options):
        pred=reader.read("repair",x)
        for i,v in enumerate(options):
            v.score=float(pred.p[i])
    return options,x,stats


def order(options,mode="learned"):
    if mode=="prior":
        return sorted(options,key=lambda c:-c.prior)
    if mode=="blend":
        return sorted(options,key=lambda c:-float(c.score+.075*c.prior))
    return sorted(options,key=lambda c:-c.score)


def overlay(project,edits):
    """Reject overlapping changes. Validate parse and restoration for every selected source."""
    before=project.revision
    by_path=defaultdict(list)
    for e in edits:
        by_path[e.path].append(e)
    patches=[]
    for path,work in by_path.items():
        lines={v.line for v in work}
        require(len(lines)==len(work),"Two candidates claim the same line")
        raw=project.source(path)
        updated=raw
        for edit in work:
            updated=edit.revise(updated)
        restored=updated
        for edit in reversed(work):
            restored=edit.reverse().revise(restored)
        require(restored==raw and updated!=raw,"Not a reversible edit")
        if path.endswith(".py"):
            require(parse_python(updated)is not None,"Invalid Python source")
            compile(updated,path,"exec",dont_inherit=True)
        patches.append((path,project.manifest[path],updated))
    require(patches,"No patch")
    return project.imagine(before,patches)


"""Learn reusable transformations from observed before/after token sequences.
Retain existing rules. A new example can add generalizations but cannot rewrite its origin."""
from collections import defaultdict,Counter
import keyword,math,ast,tokenize,io,re
from forma.paths import *
D=HOME/"results/delta-v1"
P=STATE/"delta-v1"
def kind(t):
    if t.isidentifier()and not keyword.iskeyword(t):return "@id"
    if t.isdigit():return "@num"
    if t.startswith(("'",'"')):return "@str"
    return t

def code(ts):
    return tokenize.untokenize([(tokenize.NAME if t.isidentifier()else tokenize.NUMBER if t[:1].isdigit()
                                else tokenize.STRING if kind(t)=="@str"else tokenize.OP,t)for t in ts]).strip()
def valid(ts):
    try:
        s=code(ts)
        ast.parse(s+("\n    pass"if ts[-1]==":"else ""))
        return True
    except (ValueError,SyntaxError,IndexError,tokenize.TokenError):return False

def difference(a,b):
    start=0
    while start<min(len(a),len(b))and a[start]==b[start]:start+=1
    end=0
    while end<min(len(a),len(b))-start and a[-end-1]==b[-end-1]:end+=1
    return start,len(a)-end,len(b)-end

def encode(xs,ys):
    binding={}
    def abstract(v):
        k=kind(v)
        if k.startswith("@"):
            if v not in binding:binding[v]=k+str(len(binding))
            return binding[v]
        return v
    source=tuple(map(abstract,xs))
    out=tuple(binding.get(t,t)for t in ys)
    return source,out

class Rules:
    def __init__(self):
        self.by=defaultdict(Counter)
        self.n=0
        self.exact={}
    def learn(self,a,b):
        self.n+=1
        self.exact.setdefault(tuple(a),tuple(b))
        l,h,j=difference(a,b)
        for width in (0,1,2,4,8):
            left=max(0,l-width)
            right=min(len(a),h+width)
            if right==left:continue
            x,y=a[left:right],a[left:l]+b[l:j]+a[h:right]
            shape,repl=encode(x,y)
            if width==0 and len(shape)==1 and shape[0].startswith("@"):continue
            if len(x)>18 or len(y)>24:continue
            if width and (left==0 and right==len(a))and width>1 and l<=width//2 and len(a)-h<=width//2:continue
            self.by[tuple(map(kind,x))][(shape,repl,l-left,right-h)]+=1
    def predict(self,a,limit=40):
        scores=Counter()
        if tuple(a)in self.exact:scores[self.exact[tuple(a)]]=1e8
        shape=list(map(kind,a))
        for i in range(len(a)):
            for j in range(i+1,min(len(a),i+18)+1):
                candidates=self.by.get(tuple(shape[i:j]))
                if not candidates:continue
                xx,_=encode(a[i:j],[])
                binding=dict(zip(xx,a[i:j]))
                for (pattern,replacement,l,r),n in candidates.items():
                    if xx!=pattern:continue
                    new=tuple(binding.get(t,t)for t in replacement)
                    result=tuple(a[:i])+new+tuple(a[j:])
                    if not result or tuple(a)==result:continue
                    score=(1+l+r)**1.5*math.log1p(n)/(1+.18*abs(len(new)-len(pattern)))
                    scores[result]+=score
        answer=[]
        for seq,score in scores.most_common():
            if valid(seq):answer.append((list(seq),score))
            if len(answer)==limit:break
        return answer
def model(n=None):
    rows=read(P/"train-owner.json")
    require(key(rows)==read(D/"archive.json")["train"]["y"],"training source")
    net=Rules()
    for r in rows[:n]:net.learn(r["before"],r["after"])
    return net

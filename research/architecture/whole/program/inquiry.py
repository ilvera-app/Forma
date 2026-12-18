"""Precompute separating questions, adaptive plans and a three-distance code. No reference argument."""
from witness import parse,certificate,value,default,basic,schema,Unsupported
import math,itertools,random,hashlib,json
from collections import Counter

def pairs(n):return itertools.combinations(range(n),2)
def bit(i):return 1<<i
def ids(mask):
    while mask:
        k=mask&-mask
        yield k.bit_length()-1
        mask^=k

def group_by_answer(answers):
    masks={}
    for i,x in enumerate(answers):masks[x]=masks.get(x,0)|bit(i)
    return tuple(sorted(masks.values()))
def split(mask,partition):
    return tuple(x&mask for x in partition if x&mask)
def optimize(weights,partitions,limit=2):
    # Return the value and selected probe at the reachable states, with deterministic tie breaking.
    memo={}
    def solve(mask,steps):
        key=mask,steps
        if key in memo:return memo[key]
        opt=max(weights[i] for i in ids(mask))
        decision=-1
        if steps>0 and mask&(mask-1):
            used=set()
            for j,parts in enumerate(partitions):
                branch=split(mask,parts)
                if len(branch)<2 or branch in used:continue
                used.add(branch)
                gain=math.fsum(solve(rest,steps-1)[0] for rest in branch)
                if gain>opt+1.e-14:
                    opt=gain;decision=j
        memo[key]=(opt,decision)
        return opt,decision
    before=bit(len(weights))-1
    for steps in range(limit+1):solve(before,steps)
    return memo

def design_examples(t,plans):
    # Canonical equivalence fingerprints are the response vectors over this finite collection.
    examples={}
    eq=set()
    def add(rows):
        if rows is not None and rows not in examples:
            answers=tuple(value(rows,p)for p in plans)
            examples[rows]=answers
    add(())
    for p in plans:
        terms={i:(k,v)for i,k,v in p.filters}
        x=basic(t,terms)
        if x is None:continue
        y=x.copy()
        for i,k in enumerate(t):
            if i not in terms:
                x[i]=default(k,2*i)
                y[i]=default(k,10+3*i)
        add((tuple(x),tuple(y)))
    for i,j in pairs(len(plans)):
        witness=certificate(t,plans[i],plans[j])
        if witness is None:eq.add((i,j))
        add(witness)
    stimuli=[];answers=[];seen=set();parts=[]
    for probe,expected in examples.items():
        partition=group_by_answer(expected)
        if len(partition)>1 and partition not in seen:
            stimuli.append(probe);answers.append(expected)
            seen.add(partition);parts.append(partition)
    for i,j in pairs(len(plans)):
        assert all(r[i]==r[j]for r in answers)==((i,j)in eq)
    return stimuli,answers,parts

def cover(groups,n,distance=3):
    all_pairs=list(pairs(n))
    # One bit per pair. Group testing coverage is a property of the questions, independent of weights.
    masks=[]
    for part in groups:
        rows=[next(group for group in part if group&bit(i))for i in range(n)]
        masks.append(sum(bit(j)for j,(a,b)in enumerate(all_pairs)if rows[a]!=rows[b]))
    target=0
    for mask in masks:target|=mask
    matches={j:distance for j in ids(target)}
    selected=[]
    while matches:
        active=sum(bit(j)for j in matches)
        scores=[((m&active).bit_count(),-selected.count(i),-i)for i,m in enumerate(masks)]
        hits,used,minus=max(scores)
        assert hits>0 and -used<distance
        pick=-minus
        selected.append(pick)
        for k in ids(masks[pick]&active):
            matches[k]-=1
            if matches[k]==0:del matches[k]
    return selected

class Book:
    def __init__(self,types,programs,weights,seed):
        self.types=schema(types)
        self.plans=[parse(self.types,p)for p in programs]
        self.weights=tuple(float(w) for w in weights)
        n=len(self.plans)
        if not 1<=n<=8 or n!=len(weights)or not all(math.isfinite(x)and x>=0 for x in weights):raise ValueError('bad candidates')
        self.full=bit(n)-1
        self.x,self.y,self.parts=design_examples(self.types,self.plans)
        self.memo=optimize(self.weights,self.parts,limit=2)
        self.inspections=cover(self.parts,n)
        self.replicas=len(self.inspections)-len(set(self.inspections))
        self.distance={}
        for i,j in pairs(n):
            gap=sum(self.y[k][i]!=self.y[k][j] for k in self.inspections)
            assert gap==0 or gap>=3
            if gap==0:assert all(z[i]==z[j]for z in self.y)
            self.distance[i,j]=gap
        self.profiles=[tuple(self.y[k][i]for k in self.inspections)for i in range(n)]
        self.anonymous=group_by_answer(self.profiles)
        self.seed=seed
        # Plan the random policy before receiving an answer.
        self.order=list(range(len(self.parts)))
        random.Random(seed).shuffle(self.order)
    def digest(self):
        full=dict(inputs=self.x,answers=self.y,policies=sorted(self.memo.items()),distance=self.inspections,
                  weights=self.weights,random=self.order,fragment=self.types)
        return hashlib.sha256(json.dumps(full,sort_keys=True,allow_nan=False,separators=(',',':')).encode()).hexdigest()
    def best(self,mask):
        return max(ids(mask),key=lambda j:(self.weights[j],-j),default=-1)
    def choose(self,mask,steps,method):
        if method=='random':return next((i for i in self.order if len(split(mask,self.parts[i]))>1),-1)
        if method=='greedy':steps=1
        # Memo contains all first decisions from the full state and keeps one step left on every relevant child.
        return self.memo[mask,steps][1]
    def consult(self,reply,steps=2,method='adaptive'):
        mask=self.full
        trace=[]
        while mask and steps>0:
            action=self.choose(mask,steps,method)
            if action<0:break
            trace.append(action)
            observed=reply(self.x[action])
            if observed is None:return -1,0,trace
            mask&=sum(bit(j)for j,v in enumerate(self.y[action])if v==observed)
            steps-=1
        return self.best(mask),mask,trace
    def decode(self,responses,errors=1):
        if len(responses)!=len(self.inspections):raise ValueError('coordinates')
        mask=0
        for j,word in enumerate(self.profiles):
            cost=sum(v is not None and v!=w for v,w in zip(responses,word,strict=True))
            if cost<=errors:mask|=bit(j)
        if sum(bool(x&mask)for x in self.anonymous)!=1:return -1,0
        return self.best(mask),mask
    def corrupt(self,actual):
        # One untrusted source imitates the most attractive different response, if possible.
        result=list(actual)
        if not result:return result
        candidates=[]
        for i,word in enumerate(self.profiles):
            locations=[k for k,(a,b)in enumerate(zip(result,word)) if a!=b]
            if locations:candidates.append((len(locations),-self.weights[i],i,locations[0]))
        if candidates:
            _,_,j,k=min(candidates)
            result[k]=self.profiles[j][k]
        else:result[0]=('outside',)
        return result

def simulated(book,target):
    # Only for a separate grader with a published label as the simulated oracle.
    if target is None:return {}
    t=parse(book.types,target)
    def reply(example):return value(example,t)
    held={}
    for stage,h,method in [('one',1,'adaptive'),('two',2,'adaptive'),('greedy',2,'greedy'),('random',2,'random')]:
        j,m,trace=book.consult(reply,h,method)
        held[stage]=(j,m.bit_count(),len(trace))
    actual=[reply(book.x[k])for k in book.inspections]
    for stage,replies in [('redundant',actual),('one_bad',book.corrupt(actual))]:
        j,m=book.decode(replies)
        held[stage]=(j,m.bit_count(),len(replies))
    return held

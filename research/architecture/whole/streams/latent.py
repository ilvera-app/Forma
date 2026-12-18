"""Learn a finite program from a function bytes -> bool. No access to application internals."""
from machine import Machine
from collections import Counter
import itertools,random,time,hashlib
ALPHABET=tuple(bytes([i])for i in range(256))
STATE_LIMIT=256
BLIND_BUDGET=1_250_000
CHALLENGES=160_000
REVISION_BUDGET=2_000_000

class Limit(Exception):pass

class Reader:
    def __init__(self,test,budget):
        self.test=test
        self.observed={}
        self.budget=budget
        self.total=0;self.byte_count=0;self.yes=0
        self.record=hashlib.sha256()
    def __call__(self,w):
        data=self.observed
        if w in data:return data[w]
        if len(data)>=self.budget:raise Limit('probe budget')
        if type(w)is not bytes or len(w)>65535:raise Limit('word length')
        x=self.test(w)
        if type(x)is not bool:raise ValueError('unsupported observation')
        self.byte_count+=len(w);self.total+=1;self.yes+=int(x)
        data[w]=x
        self.record.update(len(w).to_bytes(2,'little')+w+bytes([x]))
        return x
    def cost(self):
        return dict(probes=self.total,bytes=self.byte_count,positive=self.yes,digest=self.record.hexdigest())

def members(values):
    """Use one representative, extremes and a median of each discovered input class."""
    groups={}
    for i,k in enumerate(values):groups.setdefault(k,[]).append(i)
    choices=[]
    for op in (lambda x:x[0],lambda x:x[-1],lambda x:x[len(x)//2]):
        choices.extend(op(g)for g in groups.values())
    return tuple(dict.fromkeys(choices))
def elementary(read):
    single=tuple(read(w)for w in ALPHABET)
    matrix=tuple(tuple(read(w+y)for y in ALPHABET)for w in ALPHABET)
    return single,matrix

class Learner:
    def __init__(self,read):
        self.read=read
        self.access=[b'']
        self.tests=[b'']
        self.partial={}
        self.current=None
        self.steps=[]
        self.challenges=[]
        self.info=[]
        self.pair_classes=(0,)*256
    def observe_pairs(self):
        single,matrix=elementary(self.read)
        marks=[self.read(b''),*single]
        classes=marks[:]
        for j,key in enumerate(ALPHABET):
            trial=[(c<<1)|bit for c,bit in zip(classes,[single[j],*(v[j]for v in matrix)])]
            if len(set(trial))>len(set(classes)):
                self.tests.append(key)
                classes=trial
        self.pair_classes=tuple(zip(single,matrix,zip(*matrix)))
        return single,matrix
    def row(self,x):
        start,sig=self.partial.get(x,(0,0))
        for t in self.tests[start:]:sig=(sig<<1)|self.read(x+t)
        self.partial[x]=(len(self.tests),sig)
        return sig
    def close(self):
        """Close the current table. Old access histories can split but never merge."""
        index={self.row(v):j for j,v in enumerate(self.access)}
        assert len(index)==len(self.access)
        rows=[];final=[]
        for prefix in self.access:
            final.append(self.read(prefix))
            row=[]
            for a in ALPHABET:
                successor=prefix+a
                key=self.row(successor)
                if key not in index:
                    if len(self.access)>=STATE_LIMIT:raise Limit('state budget')
                    index[key]=len(self.access)
                    self.access.append(successor)
                row.append(index[key])
            rows.append(tuple(row))
        model=Machine(tuple(final),tuple(rows))
        assert all(model.advance(w)==j for j,w in enumerate(self.access))
        self.current=model
        self.steps.append(dict(states=len(model),contexts=len(self.tests),probes=self.read.total))
        return model
    def revise(self,word,origin):
        """Find adjacent distinct truth values in the path of a contrary input."""
        m=self.current
        run=[0]
        for a in word:run.append(m.transition[run[-1]][a])
        def val(i):return self.read(self.access[run[i]]+word[i:])
        lo=0;hi=len(word)
        side=val(lo)
        if side==val(hi):raise ValueError('not a counterexample')
        while hi>lo+1:
            mid=(lo+hi)//2
            if val(mid)==side:lo=mid
            else:hi=mid
        suffix=word[hi:]
        assert suffix not in self.tests and val(lo)!=val(hi)
        self.tests.append(suffix)
        self.challenges.append(word)
        self.info.append(dict(type=origin,word=word.hex(),position=hi,context=suffix.hex(),before=len(m)))
        other=self.close()
        assert len(other)>len(m)
        return other
    def review(self):
        while True:
            key=next((v for v in self.challenges if self.current.accept(v)!=self.read(v)),None)
            if key is None:return
            self.revise(key,'repeat')
    def alphabet(self):
        rows=self.current.transition
        return members([(p,tuple(t[i]for t in rows))for i,p in enumerate(self.pair_classes)])
    def search(self,limit):
        """Explore closure under short compositions and under randomized longer continuations."""
        rng=random.Random(274186)
        previous=self.current
        examined=0;attempts=0
        while examined<limit and attempts<limit*3:
            syms=self.alphabet()
            prefixes=sorted(self.access,key=lambda x:(len(x),x))
            words=[ALPHABET[a]for a in syms]
            suffixes=sorted(self.tests,key=lambda x:(len(x),x))
            def probes():
                if len(syms)<=32:
                    # All learned short contexts, crossed around merged histories.
                    for x,y in itertools.product(words,repeat=2):
                        for r,t in itertools.product(prefixes,suffixes):yield r+x+y+t
                    for r in prefixes:
                        for x,y,z in itertools.product(words,repeat=3):yield r+x+y+z
                while True:
                    r=rng.choice(prefixes)
                    t=rng.choice(suffixes)
                    count=rng.choice((2,2,2,3,3,4,5))
                    middle=bytes(rng.choice(syms)if rng.randrange(3) else rng.randrange(256) for _ in range(count))
                    yield r+middle+t
            for w in probes():
                attempts+=1
                if examined>=limit or attempts>limit*3:break
                if w in self.read.observed:continue
                examined+=1
                if previous.accept(w)!=self.read(w):
                    self.revise(w,'probe')
                    self.review()
                    previous=self.current
                    break
        # A new distinction can invalidate earlier correct guesses. Check the entire acquired memory.
        while True:
            bad=next((v for v,y in self.read.observed.items() if self.current.accept(v)!=y),None)
            if bad is None:break
            self.revise(bad,'memory')
        return dict(proposed=attempts,extra=examined)
    def export(self):
        return dict(steps=self.steps,changes=self.info,cost=self.read.cost(),program=self.current.export()if self.current else None,
                    histories=[x.hex()for x in self.access],experiments=[t.hex()for t in self.tests])

def blind(test):
    stream=Reader(test,BLIND_BUDGET)
    learn=Learner(stream)
    status='finished'
    check={}
    one,table=learn.observe_pairs()
    try:
        regular=learn.close()
        check=learn.search(CHALLENGES)
    except Limit as error:status=str(error)
    same=sum(learn.current.accept(w)!=v for w,v in stream.observed.items())if learn.current else None
    outcome=dict(status=status,observed_disagreements=same,**learn.export(),search=check)
    return outcome,one,table

def assisted(test,teacher,snapshot=None):
    """Additional proposal after a blind freeze, or from scratch with explicit teacher calls."""
    stream=Reader(test,REVISION_BUDGET)
    learn=Learner(stream)
    verified=False;cause=None;checks=0
    prefix=0
    try:
        if snapshot is not None:
            learn.access=list(map(bytes.fromhex,snapshot['histories']))
            learn.tests=list(map(bytes.fromhex,snapshot['experiments']))
            m=learn.close()
            if snapshot['status']=='finished':
                assert m==Machine.parse(snapshot['program'])
        else:m=learn.close()
        prefix=stream.total
        while True:
            word=teacher(m)
            checks+=1
            if word is None:
                verified=True;break
            m=learn.revise(word,'teacher')
    except Limit as error:cause=str(error)
    return dict(verified=verified,cause=cause,teacher_calls=checks,initial_queries=prefix,**learn.export())

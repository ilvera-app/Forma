"""A single-writer, in-memory index over a hash-bound version log. No external effects."""
from hashlib import sha256
from threading import RLock
from dataclasses import dataclass
from rope import Boundaries,Regions,serialize,digest

class Conflict(Exception):pass

class Dynamic:
    def __init__(self,kernel,chunks,stop):
        self.kernel=kernel
        self.stop=stop
        n=self.size=1<<(len(chunks)-1).bit_length()
        unit=bytes(range(len(kernel.model)))
        self.padding=bytes(256-len(unit))
        table=self.table=[unit]*(2*n)
        for i,k in enumerate(chunks,n):table[i]=kernel.transform(k)
        for i in range(n-1,0,-1):table[i]=table[2*i].translate(table[2*i+1]+self.padding)
    def answer(self):return self.table[1][0]
    def replace(self,j,content):
        k=j+self.size
        t=self.table
        out=self.kernel.transform(content)
        steps=0
        while True:
            if self.stop and t[k]==out:break
            t[k]=out
            if k<=1:break
            k//=2
            steps+=1
            out=t[2*k].translate(t[2*k+1]+self.padding)
        return t[1][0],len(content),steps
    def check(self,chunks):
        if self.table!=Dynamic(self.kernel,chunks,self.stop).table:raise Conflict('altered action tree')

class Linear:
    def __init__(self,kernel,chunks):
        self.cache=Boundaries(kernel,chunks)
    def answer(self):return self.cache.end()
    def replace(self,j,content):
        _,used=self.cache.update(j,content)
        return self.cache.end(),used,0
    def check(self,chunks):
        if self.cache.chunks!=list(chunks)or self.cache.states!=Boundaries(self.cache.kernel,chunks).states:
            raise Conflict('altered checkpoints')

class Persistent:
    def __init__(self,kernel,chunks,scope):
        self.view=Regions(kernel,scope)
        self.root=self.view.create(chunks)
    def answer(self):return self.root.action[0]
    def replace(self,j,content):
        self.root=self.view.change(self.root,j,content)
        return self.answer(),len(content),self.root.height-1
    def check(self,chunks):
        self.view.audit(self.root)
        if list(serialize(self.root))!=list(chunks):raise Conflict('different immutable contents')

def engine(name,kernel,chunks,context):
    if name=='boundary':return Linear(kernel,chunks)
    if name=='rope':return Persistent(kernel,chunks,context)
    if name in ('full_path','stop'):return Dynamic(kernel,chunks,name=='stop')
    raise ValueError('unknown schedule')

def stamp(x):
    return len(x).to_bytes(8,'big')+sha256(x).digest()

@dataclass(frozen=True,slots=True)
class Decision:
    serial:int
    tag:bytes
    state:int
    success:bool
    suffix:bytes|None

@dataclass(frozen=True,slots=True)
class Delta:
    position:int
    chunk:bytes
    decision:Decision

class Revision:
    """All bodies and observations are internal. A current or prior result is not a write ticket."""
    def __init__(self,kernel,chunks,scope,method):
        chunks=tuple(chunks)
        if not chunks or any(type(x)is not bytes for x in chunks) or type(scope)is not bytes or not scope:
            raise ValueError('invalid session')
        self.kernel=kernel
        self.scope=scope
        self.lock=RLock()
        self.start=chunks
        self.history=[]
        self.index=engine(method,kernel,chunks,scope)
        s=self.index.answer()
        self.base=digest(b'stream-log.v1',scope,kernel.fingerprint.encode(),kernel.trace['binary'].encode(),
                         b''.join(stamp(c)for c in chunks),bytes([s]))
        self.initial=self.last=self.result(0,self.base,s)
        self.active=True
    def result(self,serial,key,state):
        m=self.kernel.model
        return Decision(serial,key,state,m.accepting[state],m.completions[state])
    def origin(self):
        return digest(b'stream-log.v1',self.scope,self.kernel.fingerprint.encode(),self.kernel.trace['binary'].encode(),
                      b''.join(stamp(c)for c in self.start),bytes([self.initial.state]))
    def change(self,prior,position,chunk):
        with self.lock:
            if not self.active or prior is not self.last:raise Conflict('stale writer')
            if type(position)is not int or type(chunk)is not bytes or not 0<=position<len(self.start):
                raise ValueError('invalid block replacement')
            try:
                state,visited,pairs=self.index.replace(position,chunk)
                seq=prior.serial+1
                token=sha256(prior.tag+seq.to_bytes(8,'big')+position.to_bytes(8,'big')+stamp(chunk)+bytes([state])).digest()
                event=self.result(seq,token,state)
                self.history.append(Delta(position,chunk,event))
                self.last=event
            except BaseException:
                self.active=False
                raise
            return event,visited,pairs
    def contents(self,at):
        with self.lock:
            if not self.active or type(at)is not Decision:raise Conflict('missing identity')
            if self.origin()!=self.base:raise Conflict('changed starting contents')
            if at is self.initial:return self.start
            if at.serial<=0 or at.serial>len(self.history)or self.history[at.serial-1].decision is not at:
                raise Conflict('invalid snapshot')
            files=list(self.start);mark=self.base
            for i in range(at.serial):
                update=self.history[i]
                mark=sha256(mark+(i+1).to_bytes(8,'big')+update.position.to_bytes(8,'big')+stamp(update.chunk)+bytes([update.decision.state])).digest()
                if self.result(i+1,mark,update.decision.state)!=update.decision:raise Conflict('bad snapshot history')
                files[update.position]=update.chunk
            if mark!=at.tag:raise Conflict('different identity')
            return tuple(files)
    @classmethod
    def reopen(cls,kernel,chunks,scope,events,expected,method):
        # Caller holds an integrity root separate from the event payloads.
        fresh=cls(kernel,chunks,scope,method)
        for entry in events:
            record,_,_=fresh.change(fresh.last,entry.position,entry.chunk)
            if record!=entry.decision:raise Conflict('inconsistent log')
        if fresh.last!=expected:raise Conflict('foreign or truncated log')
        return fresh
    def audit(self,expected):
        with self.lock:
            try:return self._inspect(expected)
            except Exception:
                self.active=False
                raise
    def _inspect(self,expected):
        with self.lock:
            if not self.active or self.last!=expected:raise Conflict('lost commitment')
            if self.origin()!=self.base:raise Conflict('changed starting contents')
            # Recover exact bytes from the original and the accepted transitions, then
            # validate the acceleration structure separately from historical claims.
            data=list(self.start)
            mark=self.base
            if self.initial!=self.result(0,mark,self.initial.state):raise Conflict('initial result')
            old=self.initial
            for i,e in enumerate(self.history,1):
                data[e.position]=e.chunk
                state=e.decision.state
                token=sha256(mark+i.to_bytes(8,'big')+e.position.to_bytes(8,'big')+stamp(e.chunk)+bytes([state])).digest()
                if self.result(i,token,state)!=e.decision:raise Conflict('altered event')
                old=e.decision;mark=token
            if old!=expected:raise Conflict('bad terminal')
            self.index.check(data)
            if self.index.answer()!=expected.state:raise Conflict('different summary answer')
            if self.kernel.advance(b''.join(data))!=expected.state:raise Conflict('different current source')
            return True

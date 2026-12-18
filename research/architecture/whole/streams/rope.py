"""Versioned associative summaries and an independent boundary checkpoint strategy."""
from dataclasses import dataclass
from hashlib import sha256
from threading import Lock
from concurrent.futures import ThreadPoolExecutor

CHUNK=4096
def digest(prefix,*parts):
    h=sha256(prefix)
    for v in parts:
        h.update(len(v).to_bytes(8,'big'));h.update(v)
    return h.digest()

@dataclass(frozen=True,slots=True)
class Region:
    code:bytes
    mark:bytes
    action:bytes
    height:int
    count:int
    size:int
    value:bytes|None=None
    left:'Region|None'=None
    right:'Region|None'=None

def height(v):return v.height if v else 0
def spans(data):
    if type(data)is not bytes:raise TypeError('only immutable bytes')
    return [data[j:j+CHUNK]for j in range(0,len(data),CHUNK)]or[b'']
def serialize(root):
    if root.value is not None:yield root.value
    else:
        yield from serialize(root.left)
        yield from serialize(root.right)
def materialize(root):return b''.join(serialize(root))

class Regions:
    def __init__(self,kernel,environment):
        if type(environment)is not bytes or not environment:raise ValueError('missing scope')
        self.kernel=kernel
        self.code=digest(b'program',environment,kernel.fingerprint.encode(),kernel.trace['binary'].encode())
    def match(self,root):
        if root is None or root.code!=self.code:raise ValueError('scope changed')
    def leaf(self,chunk):
        action=self.kernel.transform(chunk)
        return Region(self.code,digest(b'leaf',self.code,chunk,action),action,1,1,len(chunk),chunk)
    def branch(self,l,r):
        if l is None:
            if r is not None:self.match(r)
            return r
        if r is None:
            self.match(l)
            return l
        self.match(l);self.match(r)
        a=bytes(r.action[s]for s in l.action)
        return Region(self.code,digest(b'join',self.code,l.mark,r.mark,a),a,max(l.height,r.height)+1,
                      l.count+r.count,l.size+r.size,None,l,r)
    def compact(self,leaves):
        if not leaves:return self.leaf(b'')
        def construct(i,j):
            if j-i==1:return leaves[i]
            p=(i+j)//2
            return self.branch(construct(i,p),construct(p,j))
        return construct(0,len(leaves))
    def create(self,chunks,workers=1):
        if workers==1:return self.compact([self.leaf(x)for x in chunks])
        if workers!=2:raise ValueError('only two worker test')
        with ThreadPoolExecutor(max_workers=workers)as pool:return self.compact(list(pool.map(self.leaf,chunks)))
    def answer(self,root):
        self.match(root)
        return self.kernel.model.accepting[root.action[0]]
    def suffix(self,root):
        self.match(root)
        return self.kernel.model.completions[root.action[0]]
    def change(self,root,index,value):
        self.match(root)
        if type(index)is not int or not 0<=index<root.count:raise ValueError('invalid block')
        replacement=self.leaf(value)
        def update(x,i):
            if x.value is not None:return replacement
            if i<x.left.count:return self.branch(update(x.left,i),x.right)
            return self.branch(x.left,update(x.right,i-x.left.count))
        return update(root,index)
    def parallel(self,root,edits,workers=1):
        self.match(root)
        positions={}
        for i,v in edits:
            if type(i)is not int or i in positions or not 0<=i<root.count:raise ValueError('overlap or range')
            positions[i]=v
        indexes=sorted(positions)
        if workers==1:leaves=[self.leaf(positions[i])for i in indexes]
        elif workers==2:
            with ThreadPoolExecutor(max_workers=2)as pool:leaves=list(pool.map(self.leaf,[positions[i]for i in indexes]))
        else:raise ValueError('worker count')
        from bisect import bisect_left
        def run(x,offset,a,b):
            if a>=b:return x
            if x.value is not None:
                assert a==b-1 and indexes[a]==offset
                return leaves[a]
            k=offset+x.left.count
            split=bisect_left(indexes,k,a,b)
            return self.branch(run(x.left,offset,a,split),run(x.right,k,split,b))
        return run(root,0,0,len(indexes))
    def balance(self,l,r):
        if height(l)>height(r)+1:
            if height(l.left)>=height(l.right):
                return self.branch(l.left,self.branch(l.right,r))
            mid=l.right
            return self.branch(self.branch(l.left,mid.left),self.branch(mid.right,r))
        if height(r)>height(l)+1:
            if height(r.right)>=height(r.left):
                return self.branch(self.branch(l,r.left),r.right)
            mid=r.left
            return self.branch(self.branch(l,mid.left),self.branch(mid.right,r.right))
        return self.branch(l,r)
    def join(self,l,r):
        if l is None or r is None:return self.branch(l,r)
        if l.height>r.height+1:return self.balance(l.left,self.join(l.right,r))
        if r.height>l.height+1:return self.balance(self.join(l,r.left),r.right)
        return self.branch(l,r)
    def split(self,root,k):
        if k==0:return None,root
        if k==root.size:return root,None
        if root.value is not None:return self.leaf(root.value[:k]),self.leaf(root.value[k:])
        if k<root.left.size:
            a,b=self.split(root.left,k)
            return a,self.join(b,root.right)
        a,b=self.split(root.right,k-root.left.size)
        return self.join(root.left,a),b
    def splice(self,root,start,erase,insert):
        self.match(root)
        if type(start)is not int or type(erase)is not int or type(insert)is not bytes or min(start,erase)<0 or start+erase>root.size:
            raise ValueError('invalid edit interval')
        left,remainder=self.split(root,start)
        tail=self.split(remainder,erase)[1] if erase else remainder
        middle=self.create(spans(insert)) if insert else None
        return self.join(self.join(left,middle),tail) or self.leaf(b'')
    def audit(self,root):
        """Check structure and identity. The independent graph and native scans are separate."""
        self.match(root)
        if root.value is not None:
            expect=self.leaf(root.value)
        else:
            if not root.left or not root.right:raise ValueError('missing child')
            self.audit(root.left);self.audit(root.right)
            if abs(root.left.height-root.right.height)>1:raise ValueError('unbalanced tree')
            expect=self.branch(root.left,root.right)
        if expect!=root:raise ValueError('inconsistent summary')
        return True

class Boundaries:
    """One actually traversed boundary per block. No immutable history or content hashes."""
    def __init__(self,kernel,chunks):
        self.kernel=kernel
        self.chunks=list(chunks)
        self.states=[0]
        for x in chunks:self.states.append(kernel.advance(x,self.states[-1]))
    def update(self,index,value):
        self.chunks[index]=value
        seen=0
        for i in range(index,len(self.chunks)):
            chunk=self.chunks[i]
            now=self.kernel.advance(chunk,self.states[i])
            seen+=len(chunk)
            if self.states[i+1]==now:break
            self.states[i+1]=now
        return self.kernel.model.accepting[self.states[-1]],seen
    def end(self):return self.states[-1]

@dataclass(frozen=True,slots=True)
class Snapshot:
    order:int
    root:Region
    task:bytes
    stamp:bytes

@dataclass(frozen=True,slots=True)
class Branch:
    base:Snapshot
    root:Region

class Sandbox:
    """In-memory study only. No path, operating system handle or external effect."""
    def __init__(self,reg,root,task):
        if type(task)is not bytes or not task:raise ValueError('unknown task')
        reg.audit(root)
        self.views=reg
        self.lock=Lock()
        self.head=Snapshot(0,root,task,digest(b'or',root.mark,task))
        self.issued={}
    def snapshot(self):
        with self.lock:return self.head
    def prepare(self,earlier,edits):
        with self.lock:
            if earlier is not self.head:return None
            world=self.views
        root=world.parallel(earlier.root,edits)
        proposal=Branch(earlier,root)
        with self.lock:
            if earlier is not self.head:return None
            self.issued[id(proposal)]=proposal
            return proposal
    def cancel(self,p):
        with self.lock:return self.issued.pop(id(p),None)is p and p is not None
    def _record(self,root,task):
        self.issued.clear()
        rev=digest(b'next',self.head.stamp,root.mark,task)
        self.head=Snapshot(self.head.order+1,root,task,rev)
        return self.head
    def apply_in_copy(self,p):
        with self.lock:
            if p is None or self.issued.pop(id(p),None)is not p or p.base is not self.head:return False
            if not self.views.answer(p.root):return False
            self._record(p.root,self.head.task)
            return True
    def change_task(self,task):
        if type(task)is not bytes or not task:raise ValueError('empty task')
        with self.lock:return self._record(self.head.root,task)
    def reload(self,reg):
        with self.lock:
            root=reg.create(list(serialize(self.head.root)))
            self.views=reg
            return self._record(root,self.head.task)

"""Single writer. Never persist an entitlement or evict an event to make room."""
from store import Memory,Missing,digest,encode
from collections import OrderedDict
import json,zlib

class Checkpoints(Memory):
    def __init__(self,path,create=False,interval=32,compressed=True):
        if interval<1:raise ValueError('invalid interval')
        self.interval,self.compressed=interval,compressed
        self.parents={}
        self.depth={None:0}
        self.by_name={}
        self.repairs=0
        self.starting=True
        super().__init__(path,create)
        self.starting=False
        if create:
            with self.db:
                self.db.execute('create table layout(step,compressed)')
                self.db.execute('insert into layout values (?,?)',(interval,int(compressed)))
        else:
            self.interval,self.compressed=self.db.execute('select * from layout').fetchone()
        self.cache=OrderedDict(self.cache)
    def _index(self,h,parent,writes):
        self.parents[h]=parent
        self.depth[h]=self.depth[parent]+1
        for name,ref in writes.items():self.by_name.setdefault(name,{})[h]=ref
    def _pin(self,h,refs):
        self.cache.pop(h,None)
        self.cache[h]=refs
        while len(self.cache)>2:del self.cache[next(iter(self.cache))]
    def _is_checkpoint(self,depth):return depth==1 or depth%self.interval==0
    def _pack(self,refs):
        data=encode(refs)
        return zlib.compress(data,1) if self.compressed else data
    def _snapshot(self,head,parent,refs):
        if self._is_checkpoint(self.depth[parent]+1):
            self.db.execute('insert into snapshots values(?,?)',(head,self._pack(refs)))
    def _committed(self,head,parent,refs,writes):
        self._index(head,parent,writes)
        self._pin(head,refs.copy())
    def _validate_chain(self,head):
        parent=None
        refs={}
        for h,_,_,writes in self.events(head):
            if h not in self.parents:self._index(h,parent,writes)
            refs.update(writes)
            parent=h
        return refs
    def _cell(self,h,name):
        if h and h not in self.parents:raise Missing('reopen to read a later revision')
        entries=self.by_name.get(name,{})
        while h:
            if h in entries:return entries[h]
            h=self.parents[h]
        raise Missing(name)
    def get(self,head,name):
        # Resolve one address without reconstructing the file map.
        return json.loads(self.bytes(self._cell(head,name)))
    def _restore(self,h):
        # Validate a derived checkpoint against the authenticated event index.
        row=self.db.execute('select content from snapshots where id=?',(h,)).fetchone()
        if row:
            try:
                raw=zlib.decompress(row[0]) if self.compressed else row[0]
                refs=json.loads(raw)
                if isinstance(refs,dict):
                    expected={}
                    for k in self.by_name:
                        try:expected[k]=self._cell(h,k)
                        except Missing:pass
                    if refs==expected:return refs
            except (ValueError,zlib.error,TypeError):pass
        refs=self.load(h,full=True)
        self.db.execute('insert or replace into snapshots values(?,?)',(h,self._pack(refs)))
        self.repairs+=1
        return refs
    def load(self,head,full=False):
        if not head:return {}
        if full:return super().load(head,True)
        if self.starting:
            refs=self._validate_chain(head)
            self._pin(head,refs)
            return refs.copy()
        if head in self.cache:
            self.cache.move_to_end(head)
            return self.cache[head].copy()
        if head not in self.parents:raise Missing(head)
        pending=[]
        h=head
        while not self._is_checkpoint(self.depth[h]):
            row=self.db.execute('select parent,branch,reason,writes from events where id=?',(h,)).fetchone()
            if not row:raise Missing(h)
            p,b,r,w=row
            delta=json.loads(w)
            if digest(encode([p,b,r,delta]))!=h:raise Missing(h)
            pending.append(delta)
            h=p
        was_open=self.db.in_transaction
        refs=self._restore(h)
        if not was_open and self.db.in_transaction:self.db.commit()
        for delta in reversed(pending):refs.update(delta)
        self._pin(head,refs)
        return refs.copy()

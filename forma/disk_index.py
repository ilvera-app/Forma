"""Read-only persistent behavioral index. No training answers or case metadata in the database."""
import sqlite3,struct,json
from pathlib import Path
from .paths import canonical,require
from .sparse_routes import Sparse


def persist(model,path):
    path=Path(path)
    require(not path.exists(),"Already exists")
    db=sqlite3.connect(path)
    try:
        with db:
            db.execute("create table metadata(data blob)")
            db.execute("insert into metadata values(?)",(canonical(dict(prefix=model.prefix,suffix=model.suffix,
                catalog=model.catalog,budget=model.budget,n=len(model.archive))),))
            db.execute("create table programs(id integer primary key, code blob)")
            db.executemany("insert into programs values (?,?)",
                ((i,bytes(v for row in t for v in row)) for i,t in enumerate(model.archive)))
            db.execute("create table routes(slot integer, key blob, ids blob, primary key(slot,key)) without rowid")
            db.executemany("insert into routes values (?,?,?)",((j,k,struct.pack('<%dI'%len(v),*v))
                    for j,h in enumerate(model.buckets) for k,v in h.items()))
    finally:db.close()


class Programs:
    def __init__(self,db,n):self.db,self.n=db,n
    def __len__(self):return self.n
    def __getitem__(self,i):
        require(type(i)is int and 0<=i<self.n,"Unknown entry")
        blob=self.db.execute("select code from programs where id=?",(i,)).fetchone()[0]
        require(len(blob)==64,"Invalid machine")
        return [list(blob[j:j+4])for j in range(0,64,4)]


class Routes:
    def __init__(self,db,slot):self.db,self.slot=db,slot
    def get(self,k,default):
        r=self.db.execute("select ids from routes where slot=? and key=?",(self.slot,k)).fetchone()
        if not r:return default
        return struct.unpack('<%dI'%(len(r[0])//4),r[0])


class DiskIndex(Sparse):
    def __init__(self,path):
        self.db=sqlite3.connect(Path(path).resolve().as_uri()+"?mode=ro",uri=True)
        meta=json.loads(self.db.execute("select data from metadata").fetchone()[0])
        self.prefix=meta["prefix"]
        self.suffix=meta["suffix"]
        self.budget=meta["budget"]
        self.catalog=meta["catalog"]
        self.mode="learned"
        self.archive=Programs(self.db,meta["n"])
        self.buckets=[Routes(self.db,j)for j in range(len(self.catalog))]

    def close(self):self.db.close()

    def retrieve(self,observe):
        cache={}
        def sample(x):
            x=tuple(x)
            require(all(type(a)is int and 0<=a<4 for a in x),"Invalid symbol")
            if x not in cache:
                y=observe(x)
                require(type(y)is int and 0<=y<8,"Expected a small discrete observation")
                cache[x]=y
            return cache[x]
        initial=[sample(x+s)for x in self.prefix for s in self.suffix]
        packet=self.answer(initial,lambda paths:[sample(x)for x in paths])
        require(len(cache)==packet["observations"]<=512,"Wrong observation count")
        if packet["index"] is not None:packet["delta"]=self.archive[packet["index"]]
        return packet

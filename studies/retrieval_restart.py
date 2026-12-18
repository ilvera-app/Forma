"""Rebuild from the pre-evaluation library, excluding all task labels, then replay sealed predictions."""
import time,zlib,json
from forma.paths import *
from forma.disk_index import DiskIndex,persist,Sparse
from . import scaling_owner as owner
OUT=owner.OUT


def run():
    data=json.loads(zlib.decompress((OUT/"tasks.z").read_bytes()))
    path=OUT/"learned.sqlite"
    if not path.exists():
        model=Sparse(data["archive"],data["prefix"],data["suffix"],"learned")
        persist(model,path)
        del model
    lock=read(OUT/"lock.json")
    require(sha(OUT/"learned.json")==lock["learned"],"Changed evidence")
    baseline=read(OUT/"learned.json")["rows"]
    start=time.perf_counter_ns()
    model=DiskIndex(path)
    latency=time.perf_counter_ns()-start
    total=0
    count=0
    try:
        for q,p in zip(data["jobs"],baseline,strict=True):
            m=owner.target(data,q)
            t=time.perf_counter_ns()
            v=model.retrieve(lambda x:owner.measure(m,x))
            total+=time.perf_counter_ns()-t
            require(all(key(v[k])==key(val)for k,val in p.items()if k not in ("ns","wall")),"Changed lookup")
            if v.get("delta"):
                require(v["delta"]==data["archive"][v["index"]],"Different procedure")
                count+=1
    finally:model.close()
    result=dict(cases=len(baseline),exact=count,size=path.stat().st_size,db=sha(path),source=sha(HOME/"forma/disk_index.py"),
                test=sha(__file__))
    seal(OUT/"restart.json",result)
    print(result,latency/1e6,total/1e9)


if __name__=="__main__":run()

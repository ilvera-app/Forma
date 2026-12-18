"""Separate learner process. The evaluation requests contain no hidden call IDs."""
import sys,time,zlib,json,gc
from forma.associative_index import Associations
from forma.paths import canonical


def recv():return json.loads(zlib.decompress(sys.stdin.buffer.read(int(sys.stdin.buffer.readline()))))


def send(x):
    blob=zlib.compress(canonical(x),3)
    sys.stdout.buffer.write(str(len(blob)).encode()+b"\n"+blob)
    sys.stdout.buffer.flush()


if __name__=="__main__":
    data=recv()
    start=time.perf_counter_ns()
    model=Associations(data["docs"])
    method=data["method"]
    if method!="lexical":
        model.ingest(data["train"])
        model.train(data["cal"])
        model.ingest(data["cal"])
        if method!="frozen":model.ingest(data["late"])
    model.compile(method)
    if method=="scan":model.vectorize()
    stats=dict(build=time.perf_counter_ns()-start,kept=model.nedges,possible=model.available,
               count=model.size,categories=len(model.calibration))
    model.edges.clear()
    del data
    gc.collect()
    send(stats)
    queries=recv()
    rows=[]
    for q in queries:
        start=time.perf_counter_ns()
        ids,touched,cost=model.query(q)
        elapsed=time.perf_counter_ns()-start
        rows.append([ids,touched,cost,elapsed])
    send(rows)

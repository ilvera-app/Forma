"""Replay each query with a counted archive, interleaving arms to reduce scheduling bias."""
import time,random,json,zlib
from collections import Counter
from statistics import median
from forma.paths import *
from forma.sparse_routes import Sparse
from forma.certified_index import witnesses,cover
from . import scaling_owner as owner
OUT=owner.OUT


class Counted:
    def __init__(self,archive):
        self.items=archive
        self.used=set()

    def __len__(self):return len(self.items)

    def __getitem__(self,i):
        require(type(i)is int,"Bulk access during inference")
        self.used.add(i)
        return self.items[i]


def main():
    before=read(OUT/"before.json")
    require(before["tasks"]==sha(OUT/"tasks.z") and before["sources"]==owner.sources(),"Changed source")
    data=json.loads(zlib.decompress((OUT/"tasks.z").read_bytes()))
    lock=read(OUT/"lock.json")
    rng=random.Random(921371)
    order=list(owner.ARMS)
    rng.shuffle(order)
    models={}
    packets={}
    stats={}
    for arm in order:
        file=OUT/f"{arm}.json"
        require(sha(file)==lock[arm],"Changed forecasts")
        packets[arm]=read(file)
        t=data["archive"][:owner.N//2] if arm=="frozen" else data["archive"]
        idx=Sparse(t,data["prefix"],data["suffix"],arm)
        require(key(idx.suffix)==key(packets[arm]["setup"]["suffix"]) and
                idx.catalog==packets[arm]["setup"]["projections"],"Changed model")
        idx.archive=Counted(t)
        models[arm]=idx
        stats[arm]=dict(build_s=idx.stats["build"]/1e9,postings=idx.stats["postings"],verified=0,max_reads=0,
                 read_ids=0,probes=0,distinct_keys=idx.stats.get("buckets"),examples=len(data["jobs"]))
        print(arm,round(stats[arm]["build_s"],2),flush=True)
    time_log={a:[] for a in order}
    for j,r in enumerate(data["jobs"]):
        rng.shuffle(order)
        m=owner.target(data,r)
        for arm in order:
            idx=models[arm]
            truth=packets[arm]["rows"][j]
            initial=[tuple(x+y)for x in data["prefix"]for y in idx.suffix]
            values=[owner.measure(m,x)for x in initial]
            idx.archive.used.clear()
            def ask(xs):return [owner.measure(m,x)for x in xs]
            start=time.perf_counter_ns()
            v=idx.answer(values,ask)
            time_log[arm].append(time.perf_counter_ns()-start)
            require(all(key(item)==key(truth[k])for k,item in v.items() if k!="ns"),"Replay mismatch")
            require(len(idx.archive.used)==v["verified"]<=v["touched"],"Hidden archive reads")
            stat=stats[arm]
            stat["read_ids"]+=len(idx.archive.used)
            stat["max_reads"]=max(stat["max_reads"],len(idx.archive.used))
            stat["probes"]+=v["observations"]
            if v["index"] is not None:
                t=data["archive"][v["index"]]
                obs=dict(zip(initial,values))
                obs.update(v["probes"])
                tests=witnesses(t,v["output"])
                require(tests and len(obs)<=512 and set(cover(t,tests))<=set(obs),"Missing certificate")
                from forma.behavior_index import access
                reps=access(t)
                require(len(m["delta"])<=len({tuple(obs[rep+w]for w in tests)for rep in reps.values()})==16,
                        "Insufficiently distinct access states")
                for q,rep in reps.items():
                    for a,other in enumerate(t[q]):
                        require(all(obs[rep+(a,)+w]==obs[reps[other]+w]for w in tests),"Bad transition certificate")
                require(all(owner.measure(m,x)==y for x,y in obs.items()),"Mismeasured probe")
                stat["verified"]+=1
    for a,c in stats.items():
        c.update(query_s=sum(time_log[a])/1e9,median_us=median(time_log[a])/1e3)
        print(a,c)
    seal(OUT/"replay.json",dict(stats=stats,log=time_log,source=sha(__file__),lock=sha(OUT/"lock.json")))


if __name__=="__main__":main()

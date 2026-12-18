"""Post-selection latency audit. Interleave modes in a single warm process, with immutable public packets."""
from studies.horizon_trials import *
from forma.horizon_policy import Policy
from forma.operations import Retriever
import warnings


def main():
    ready()
    warnings.simplefilter("ignore")
    selected=sorted(enumerate(population("repair")),key=lambda it:key(["serial-replay",it[1]["id"]]))[:180]
    before=read(RESULT/"repair-lock.json")
    order=random.Random(31071)
    jobs=[]
    for i,t in selected:
        modes=["trained","wide","fixed"]
        order.shuffle(modes)
        jobs.append(dict(i=i,packet=job(t,"repair"),examples=visible(t),modes=modes))
    seal(RESULT/"speed-plan.json",dict(source=sha(__file__),posthoc=True,packets=key(jobs),selection=sha(RESULT/"lock.json")))
    agent=Retriever(read(PRIOR)["index"],Policy(WEIGHTS))
    agent.solve(dict(name="twice",brief="double",masked="def twice(x):\n return x + 2",hole=0,kind="binary"),
                [[[1],2],[[2],4],[[3],6]],"adaptive")
    ledger=[]
    for p in jobs:
        i=p["i"]
        t={}
        f=STORE/"repair"/f"{i:04}.json"
        require(before[str(i)]==sha(f),"Changed response")
        for a in p["modes"]:
            start=time.perf_counter_ns()
            response=agent.solve(p["packet"],p["examples"],"adaptive"if a=="trained"else a)
            t[a]=dict(ns=time.perf_counter_ns()-start,work=response["work"],proposal=key(response["code"]))
        ledger.append(dict(index=i,modes=t))
        if len(ledger)%30==0:print(len(ledger),flush=True)
    file=STORE/"latency.json"
    h=seal(file,ledger)
    totals={}
    for a in ("trained","wide","fixed"):
        seconds=np.array([v["modes"][a]["ns"]for v in ledger])/1e9
        n=sum(row["modes"][a]["proposal"]==key(read(STORE/"repair"/("%04d.json"%row["index"]))["results"][a]["code"])for row in ledger)
        totals[a]=dict(n=len(ledger),same=n,p50=float(np.median(seconds)),p95=float(np.percentile(seconds,95)),
                    seconds=float(seconds.sum()),work=sum(x["modes"][a]["work"]for x in ledger))
    seal(RESULT/"supplement-speed.json",dict(totals=totals,source=sha(__file__),receipt=h))
    print(totals)


if __name__=="__main__":main()

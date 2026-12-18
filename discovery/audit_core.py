"""Post-hoc sensitivity and uncertainty checks. No fitting."""
from .check_trial import TARGET,STORE,instance,design
from .core_trial import *
from .device import tests,assess
from .reason import plans

def main():
    report=read(OUT/"lifetime"/"results.json")
    rng=np.random.default_rng(763461)
    ids=rng.integers(32,size=(10000,32))
    def scores(arm,metric):
        v=np.zeros(32)
        for t in report["ledger"]:
            if t["arm"]==arm:v[t["index"]]+=t["stats"][metric]
        return v
    def interval(x):return np.quantile(x,[.025,.975]).tolist()
    results={}
    for arm in ["cold","frozen"]:
        a=scores("online","calls")
        b=scores(arm,"calls")
        d=scores("online","solved")-scores(arm,"solved")
        results[arm]=dict(savings=1-a.sum()/b.sum(),ci=interval(1-a[ids].sum(1)/b[ids].sum(1)),
             saved_on=int((a<b).sum()),success_delta=d.mean()/64,delta_ci=interval(d[ids].mean(1)/64))
    print(results,flush=True)
    stats=Counter()
    pin=design()
    files=read(TARGET/"lock.json")
    for i,seed in enumerate(pin["seeds"]):
        name=f"exception/{i:03}.json"
        f=STORE/name
        require(sha(f)==files[name],"changed proposals")
        a=read(f)["reply"]["cautious"]
        if not any(a["paths"]):continue
        model=unpack(a["model"])
        m=instance(seed,"exception")[4]
        stats["models"]+=1
        stats["wrong_cells"]+=int((model!=m).sum())
        stats["cells"]+=m.size
        # A larger random sample of goals on these exact locked models.
        rng2=random.Random(seed+81012)
        for _ in range(12):
            goals,opt=tests(rng2,m,8)
            paths=plans(model,goals)
            for s in assess(m,goals,opt,paths):stats.update(s)
    print(stats)
    seal(OUT/"audit.json",dict(lifetime=results,additional_exception_goals=stats))

if __name__=="__main__":main()

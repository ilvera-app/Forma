"""Post-study paired intervals. The resampling unit is the device, never an individual goal."""
from .core_trial import *

def main():
    intervals={}
    for folder,comp in [(OUT,[("full","short"),("full","scratch")]),
            (OUT/"revision",[("revised","full"),("revised","balanced"),("revised","scratch")])]:
        r=read(folder/"results.json")
        require(r["lock"]==sha(folder/"predictions.json"),"changed trial")
        for style in STYLES:
            for a,b in comp:
                def vector(arm):
                    rows={q["index"]:q["stats"]["solved"]/q["stats"]["goals"]for q in r["ledger"]if
                          q["mode"]==arm and q["style"]==style and q["b"]==24}
                    return np.array([rows[i]for i in range(64)])
                d=vector(a)-vector(b)
                rng=np.random.default_rng(10827)
                sampled=d[rng.integers(64,size=(10000,64))].mean(1)
                name=style+"/"+a+"-"+b
                intervals[name]=dict(delta=float(d.mean()),interval=np.quantile(sampled,[.025,.975]).tolist(),
                   wins=int((d>0).sum()),losses=int((d<0).sum()))
                if style in ("same","drift"):print(name,intervals[name])
    seal(OUT/"intervals.json",intervals)
if __name__=="__main__":main()

"""Post-diagnosis confidence audit only. No official score."""
from .grounded_run import *
from discovery.review_repair import review

def case(job):
    warnings.simplefilter("ignore")
    name,i,digest=job
    f=OUT/name/f"issue-{i}.json"
    require(sha(f)==digest,"prediction")
    prior=read(f)
    if not any(r["edit"]for r in prior["arms"].values()):return None
    row=read(P/(PANELS[name]+"public.json"))[i]
    ans=review(project(row),prior["pkt"],prior)
    return dict(name=name,i=i,**ans)
if __name__=="__main__":
    lock=read(ROOT/"v2-lock.json")
    require(design()==lock["protocol"],"protocol")
    cases=[(name,i,h)for name,hashes in lock["panels"].items()for i,h in enumerate(hashes)]
    with ProcessPoolExecutor(2)as pool:rows=[x for x in pool.map(case,cases)if x]
    print([(r["name"],r["i"],r["status"],r.get("probes"))for r in rows])
    seal(ROOT/"review.json",dict(version=sha(HOME/"discovery/review_repair.py"),rows=rows))

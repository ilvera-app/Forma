"""Seal the evaluation populations, independent access interface, controls and implementation."""
from .horizon_assess import *
from .horizon_trials import population,arms,PRIOR,visible,job,ARMS,FILES
from .horizon_locations import requests,sample,LOCAL
from forma.horizon_sense import clean_source,body_key,site_features
from forma.operations import parse
from datetime import datetime,timezone
import warnings


def references():
    paths=list(FILES.values())+[PRIOR,LOCAL/"requests.json",ROOT/"projects/sources.json",
            OUT/"PROTOCOL.md",OUT/"data.json",OUT/"teaching.json",OUT/"bridge.json",OUT/"requests.json",
            OUT/"paths.json",STATE/"common/memory.json",STATE/"common/fit.json",STATE/"common/survival.npz",
            HOME/"studies/operation_audit.py",HOME/"studies/operation_prior.py"]
    paths+=list(LOCAL.glob("*.tree.json"))+list(LOCAL.glob("*.index.json"))
    paths+=[DATA/(x+".manifest")for x in ("train","validation","test")]
    return {f.relative_to(HOME).as_posix():sha(f)for f in paths}


def audit():
    warnings.simplefilter("ignore")
    info={}
    original=read(DATA/"train.manifest")
    train=set(original["bodies"])
    repos=set(original["repos"])
    for split in ("test","validation"):
        x=read(DATA/(split+".manifest"))
        require(not train.intersection(x["bodies"]) and not repos.intersection(x["repos"]),"Train/test overlap")
    practice=read(STATE/"common/fit.json")
    digest=lambda rows:key(sorted(key([x,y])for x,y in rows))
    previous={digest(v)for v in practice.values()}
    old={digest([r[:2]for r in t["rows"]])for t in read(ROOT/"adaptive/tasks.json")["tasks"]}
    prior=set(x.lower()for x in read(PRIOR)["packages"])
    for kind in ARMS:
        tasks=population(kind)
        c=Counter()
        candidates=[]
        for i,t in enumerate(tasks):
            c["n"]+=1
            c[t["group"]]+=1
            c["known_examples"]+=int(digest(t["rows"]) in previous)
            c["pilot_examples"]+=int(digest(t["rows"])in old)
            c["prior_package"]+=int(t["package"].lower().split("/")[-1] in prior)
            c["train_repo"]+=int(t["package"].lower() in repos)
            if "raw"in t:
                c["train_body"]+=int(body_key(parse(t["raw"],t["hole"])[1])in train)
            if kind=="repair":
                require(site_features(*parse(t["raw"],t["hole"])[1:])==site_features(*parse(t["masked"],t["hole"])[1:]),
                       "Operation context exposes hidden token")
            inputs=visible(t)
            c["public"]+=len(inputs)
            c["hidden"]+=len(t["rows"])-len(inputs)
            c.update("arm_"+a for a in arms(t,kind))
            candidates.append(key([job(t,kind),inputs]))
        info[kind]=dict(counts=c,public=key(candidates),tasks=key(tasks))
    rows=requests()
    ids=[r["id"]for r in sample(rows)]
    info["projects"]=dict(all=len(rows),chosen=ids)
    info["repos"]=dict(code=len(repos),issues=len({r["repo"]for r in rows}),
          overlap=sorted({r["repo"].lower()for r in rows}&repos))
    return info


def freeze():
    plan=dict(utc=datetime.now(timezone.utc).isoformat(),source=implementation(),inputs=references(),population=audit(),
        run=RUN,seconds=18000,threads=3,interval=600,
        policy="Pick maximum predeclared validation composite, earliest tied checkpoint. Score all predictions.",
        programs="First 2 to 8 distinct observations, remaining disjoint. Replay all, plus generated contrasts on reference functions.",
        diagnosis="Two random substitutions on 48 per source, one on 48 others. No supplied edit count or fault locations.",
        project="At most eight hash-selected requests per repo, 80 second process cap. No patch credit without project regression evidence.",
        packages="Replace one routine body with first argument. Remove tests and docstrings. Supply only public examples as tests. Replay changed function.",
        controls="Original engine, adaptive and trained on matched tasks. Masked sites use syntax family. Identity and unmodified controls. Shuffled and absent briefs.",
        stats="Report paired gain/loss, package-clustered 95% resampling intervals (seed 91027, 5000 draws) and independent task denominators.",
        catalog="Fit a logistic ranker on 6000 validation queries outside the checkpoint retrieval subset. Freeze before test indexing. Compare first pass, bounded expansion and full lexical and neural search.",
        labels="Local benchmark. Do not select or tune using any final results. No promotion on component performance.")
    seal(OUT/"review-plan.json",plan)
    print({k:v["counts"]for k,v in plan["population"].items()if "counts"in v})


if __name__=="__main__":
    if sys.argv[1]=="freeze":freeze()
    else:print({k:v["counts"]for k,v in audit().items()if "counts"in v})

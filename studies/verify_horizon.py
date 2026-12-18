"""Audit reports and sealed response files without training or predicting."""
from studies.horizon_freeze import *
from studies.horizon_assess import lock,ready
from datetime import datetime,timezone


def verify():
    ready()
    lock()
    totals=Counter()
    def report(name):return read(RESULT/(name+".json"))
    def check(p,h):
        require(sha(p)==h,"Changed "+str(p))
        totals["checked"]+=1
    require(not report("suite")["errors"],"Incomplete suite")
    for p,h in report("comparison")["evidence"].items():check(RESULT/p,h)
    for k in ("creation","diagnosis","repair"):
        hashes=report(k+"-lock")
        for i,h in hashes.items():check(STORE/k/f"{int(i):04}.json",h)
        for v in report(k)["totals"]["all"].values():
            require(v["n"]==sum(v.get(a,0)for a in ("pass","wrong","hold","error","patch_error")),"Nonexhaustive")
        for i,h in report("ablation-lock")[k].items():check(STORE/"ablation"/k/f"{int(i):04}.json",h)
    for fname,h in report("endpoint-lock").items():check(STORE/"endpoint"/fname,h)
    for i,h in report("projects-lock").items():check(STORE/"projects"/f"{int(i):04}.json",h)
    for i,h in enumerate(report("packages-lock")):check(STORE/"packages"/f"{i:04}.json",h)
    for i,h in report("supplement-stress")["logs"].items():check(STORE/"stress"/f"{int(i):04}.json",h)
    for repo,h in report("ranking-lock").items():check(STORE/"ranking"/(repo.split("/")[-1]+".json"),h)
    for i,row in enumerate(sample(requests())):
        check(STORE/"original-field"/f"{i:04}.json",report("supplement-original-projects")["rows"][row["id"]]["response"])
    check(STORE/"catalog.json",report("catalog")["frozen"])
    check(STORE/"catalog-audit.npz",report("supplement-catalog")["digest"])
    check(STORE/"semantic.npz",report("semantic")["predictions"])
    check(STORE/"latency.json",report("supplement-speed")["receipt"])
    for q in report("supplement-timeouts")["rows"]:
        ix=next(i for i,row in enumerate(sample(requests()))if row["id"]==q["id"])
        check(STORE/"extension"/("%04d-%s.json"%(ix,q["arm"])),q["result"])
    for k,v in report("supplement-endpoints").items():require(v["replicated"]==len(v["ledger"]),"Mismatch on replay")
    for k,v in report("supplement-speed")["totals"].items():require(v["same"]==v["n"],"Speed run changed predictions")
    for name in ("catalog_audit","trajectory_audit","disjoint_audit","falsify_horizon","release_challenge",
                 "field_control","timeout_review","speed_review","endpoints","evidence_control"):
        tag=dict(catalog_audit="supplement-catalog",trajectory_audit="supplement-trajectory",disjoint_audit="supplement-novelty",
                 falsify_horizon="supplement-stress",release_challenge="supplement-releases",field_control="supplement-original-projects",
                 timeout_review="supplement-timeouts",speed_review="supplement-speed",endpoints="endpoint-plan",
                 evidence_control="ablation-plan")[name]
        check(HOME/"studies"/(name+".py"),report(tag)["protocol"if name=="endpoints"else "source"])
    stamp=dict(totals=totals,protocol=sha(OUT/"review-plan.json"),model=sha(WEIGHTS),comparison=sha(RESULT/"comparison.json"),
               source=sha(__file__),supplemental=True)
    seal(OUT/"verification.json",stamp)
    print(totals)


if __name__=="__main__":verify()

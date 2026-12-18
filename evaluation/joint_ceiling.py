"""Post-lock diagnostic only. Retain counts, never export successful action IDs to learners."""
from .joint_type_audit import audit
from .joint_human import *
def ceiling(i):
    result=read(F/"bank2"/f"{i}.json")
    public=read(F/"public.json")[i]
    src,actions=catalogue(public)
    passing=[patch(src,[actions[j]])for j,r in enumerate(result["answers"])if r and r[1]and r[0]and all(r[0])]
    if not passing:return dict(i=i,n=0,valid=0,unknown=0)
    private=read(F/"private.json")[i]
    group=[src]+passing
    tests=audit(group,public["entry_point"],public["example_test"],private)
    if not tests:return dict(i=i,n=len(passing),valid=0,unknown=len(passing))
    actual=raw(group,private,public["entry_point"])
    visible=raw(group,public["example_test"],public["entry_point"])
    n=unknown=0
    for j in range(1,len(group)):
        if actual[j]is None or actual[0]is None or visible[j]is None:
            unknown+=1
            continue
        if not (actual[j]and not actual[0]and visible[j]and all(map(passed,tests[j]))):continue
        exposed=set(call for case in [tests[0][0],tests[j][0]]for chunk in case[1]for call in chunk)
        b=tests[0][1]
        if any(not ok and calls and set(calls).isdisjoint(exposed)for ok,calls in zip(b[0],b[1])):n+=1
    return dict(i=i,n=len(passing),valid=n,unknown=unknown)
if __name__=="__main__":
    pin()
    require((R/"scores.json").exists()and (R/"audit.json").exists(),"not sealed")
    with ProcessPoolExecutor(4)as pool:rows=list(pool.map(ceiling,range(164)))
    summary=dict(visible=sum(bool(r["n"])for r in rows),ambiguous=sum(r["n"]>1 for r in rows),
                 supported=sum(r["valid"]>0 for r in rows),mixed=sum(0<r["valid"]<r["n"]for r in rows),
                 unknown=sum(r["unknown"]for r in rows))
    print(summary)
    seal(R/"ceiling.json",dict(summary=summary,rows=rows))

"""Independent grading, never send outcomes to prediction."""
from .growth_run import *
from .growth_cases import get
from discovery.field_think import vary
from discovery.field_grade import batch
from collections import Counter
import itertools
def inputs(row,public):
    p=public["test"]
    visible={(q["test"]["setup"],q["test"]["expr"])for q in public["controls"]}
    visible.add((p["setup"],p["expr"]))
    suite=[p]+[q["test"]for q in public["controls"]]
    modes=["given"]+["preserve"]*len(public["controls"])
    def add(items,kind,n):
        for t in items:
            k=(t["setup"],t["expr"])
            if k in visible:continue
            visible.add(k)
            suite.append(t)
            modes.append(kind)
            n-=1
            if n==0:break
    add(row["added"],"developer",32)
    add(row["before"],"original",16)
    if p["op"]=="equal":add(vary(p),"variation",24)
    return suite,modes
def score(job):
    warnings.simplefilter("ignore")
    i,digest=job
    pred=P/"proposals"/f"{i}.json"
    require(sha(pred)==digest,"lock")
    answers=read(pred)
    f=P/"public"/f"{i}.bin"
    require(sha(f)==answers["public"],"public")
    data=json.loads(zlib.decompress(f.read_bytes()))
    case=get(read(D/"harvest.json")["jobs"][i])
    out=dict(i=i,repo=case["repo"],commit=case["commit"],base=case["parent"],n=answers["n"])
    for a in ARMS:
        proposal=answers["results"][a]
        require(proposal["charged"]<=LIMIT,"budget")
        out[a]=dict(proposed=int(bool(proposal["edit"])),direct=0,developer=0,behavior=0,strict=0)
    if not any(out[a]["proposed"]for a in ARMS):return out
    before=case["source"]
    after=before|case["changes"]
    suite,modes=inputs(case,data)
    def run(files,edit=None):
        return batch(files,suite,edit)
    a=run(before)
    b=run(after)
    p=suite[0]
    controls=[]
    developer=[]
    variation=[]
    changed=set(case["impl"])
    def touches(t):return t and any(k in changed for k,n in t.get("hit",[]))
    for j in range(1,len(suite)):
        if not (touches(a[j])and touches(b[j])and normalize(a[j])and normalize(b[j])):continue
        if normalize(a[j])==normalize(b[j])and b[j]["phase"]=="value":controls.append(j)
        elif modes[j]=="developer"and judge(suite[j],a[j])=="fail"and judge(suite[j],b[j])=="pass":developer.append(j)
        elif modes[j]=="variation"and b[j]["phase"]=="value"and normalize(a[j])!=normalize(b[j]):variation.append(j)
    out.update(controls=len(controls),added=len(developer),variations=len(variation))
    cache={}
    for arm in ARMS:
        edit=answers["results"][arm]["edit"]
        if not edit:continue
        if key(edit)not in cache:
            y=run(before,edit)
            repeated=batch(before,[p],edit)[0]
            direct=bool(edit[0]in changed and judge(p,a[0])=="fail"and judge(p,b[0])=="pass"and
                   normalize(y[0])==normalize(b[0])==normalize(repeated)and normalize(y[0]))
            preserved=all(normalize(y[j])==normalize(b[j])for j in controls)
            newok=all(normalize(y[j])==normalize(b[j])for j in developer)
            additional=all(normalize(y[j])==normalize(b[j])for j in variation)
            supported=direct and preserved and newok and additional
            dev=supported and bool(developer)
            var=supported and len(variation)>=2 and len(controls)>=2
            cache[key(edit)]=dict(proposed=1,direct=int(direct),developer=int(dev),behavior=int(var),strict=int(dev or var),
                                   preserved=int(preserved),all_extra=int(newok),all_variants=int(additional))
        out[arm]=cache[key(edit)]
    return out
if __name__=="__main__":
    p=design()
    lock=read(D/"lock.json")
    require(lock["protocol"]==sha(D/"protocol.json"),"protocol")
    with ProcessPoolExecutor(4)as pool:rows=list(pool.map(score,zip(p["jobs"],lock["outputs"],strict=True)))
    summary={a:{k:sum(r[a][k]for r in rows)for k in ["proposed","direct","developer","behavior","strict"]}for a in ARMS}
    print(len(rows),summary)
    seal(D/"scores.json",dict(summary=summary,rows=rows))

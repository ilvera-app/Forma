"""Development follow-up. Score newly sealed proposals with the same test extraction."""
from .grounded_grade import *
from discovery.shared_boundary import check
from forma.paths import atomic
import difflib
if __name__=="__main__":
    warnings.simplefilter("ignore")
    lock=read(ROOT/"v2-lock.json")
    require(design()==lock["protocol"],"protocol")
    decisions=[]
    for i,h in enumerate(lock["panels"]["replay"]):
        f=OUT/f"replay/issue-{i}.json"
        require(sha(f)==h,"lock")
        pkt=read(f)["pkt"]
        if "test"not in pkt:continue
        row=read(P/"public.json")[i]
        files=project(row)
        t=check(files,row["brief"],pkt)
        if t["proposal"]:
            print(i,t,flush=True)
            decisions.append(dict(i=i,**t))
            path,a,b,txt=t["proposal"]["edit"]
            src=files[path]
            delta="".join(difflib.unified_diff(src.splitlines(True),(src[:a]+txt+src[b:]).splitlines(True),fromfile="a/"+path,tofile="b/"+path))
            atomic(ROOT/f"shared-{i}.patch",delta.encode())
    h=seal(ROOT/"shared-dev.json",dict(version=sha(HOME/"discovery/shared_boundary.py"),decisions=decisions))
    scores=[]
    for d in decisions:
        i=d["i"]
        meta=read(P/"owner.json")[i]
        pkt=read(OUT/f"replay/issue-{i}.json")["pkt"]
        before=project(meta)
        after=snapshot(meta["repo"],meta["fixed"])
        changed=sorted(k for k in set(before)|set(after)if before.get(k)!=after.get(k))
        p=pkt["test"]
        suite=[p]+[c["test"]for c in pkt["controls"]]
        cut=len(suite)
        seen={(q["setup"],q["expr"])for q in suite+list(expanded(before,changed))}
        for q in expanded(after,changed):
            tag=(q["setup"],q["expr"])
            if tag in seen:continue
            seen.add(tag)
            suite.append(q)
            if len(suite)-cut>=40:break
        end=len(suite)
        suite.extend(q for q in itertools.islice(vary(p),20)if (q["setup"],q["expr"])not in seen)
        with context():
            a=batch(before,suite)
            b=batch(after,suite)
            c=batch(before,suite,d["proposal"]["edit"])
        def touched(r):return r and any(path in changed for path,n in r["hit"])
        reg=[j for j in range(cut,end)if judge(suite[j],a[j])=="fail"and judge(suite[j],b[j])=="pass"and touched(a[j])and touched(b[j])]
        controls=[j for j in range(1,len(suite))if normalize(a[j])and normalize(a[j])==normalize(b[j])and touched(a[j])and b[j]["phase"]=="value"]
        stats=dict(i=i,direct=bool(normalize(b[0])and normalize(c[0])==normalize(b[0])!=normalize(a[0])),
             regression=len(reg),matched=sum(normalize(c[j])==normalize(b[j])for j in reg),
             controls=len(controls),kept=sum(normalize(c[j])==normalize(b[j])for j in controls))
        print(stats)
        scores.append(stats)
    seal(ROOT/"shared-evidence.json",dict(lock=h,scores=scores))

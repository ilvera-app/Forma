"""Delayed evidence, direct continuity or a set of competing earlier explanations."""
from __future__ import annotations

from collections import Counter
import itertools,random,sys,time

from forma.concepts import Term,execute,same
from forma.continuity import competitors
from forma.history import version
from forma.imagine import Situation
from forma.joint import Joint
from forma.paths import require,sha,seal,key,STATE,HOME,read
from forma.quality import default_models,plan
from forma.targets import guest,Unit
from forma.transfer import Library

LOCAL=STATE/"reopen"
OUT=HOME/"results/reopen"
WORKERS=4
POLICY=HOME/"studies/REOPEN.md"
BUDGET=320
MODES=("fresh","favorite","group")


def setup():
    rng=random.Random(855611)
    domain=list(itertools.product(range(-7,8),repeat=2))
    names=("sum","difference","reversed","product","minimum","maximum")
    ops=(lambda x,y:x+y,lambda x,y:x-y,lambda x,y:y-x,lambda x,y:x*y,min,max)
    wraps=(lambda x,y,s:s,lambda x,y,s:-s,lambda x,y,s:abs(s),lambda x,y,s:s+1,
           lambda x,y,s:s*s,lambda x,y,s:max(0,s),lambda x,y,s:s+x,lambda x,y,s:s-y)
    public=[];sealed={}
    for i,func in enumerate(ops):
        for j,wrap in enumerate(wraps):
            for k in range(4):
                first_r=[[t for t in domain if t[0]>t[1]>=0],
                         [t for t in domain if 0<=t[0]<=t[1]],
                         [t for t in domain if min(t)<0 and max(t)<=0],domain][k]
                start=rng.sample(first_r,3)
                more=rng.sample([t for t in domain if t not in start],8)
                rest=[t for t in domain if t not in start+more]
                def pick(cases):return [[list(v),wrap(*v,func(*v))]for v in cases]
                cid=key([names[i],j,k,start,more])
                public.append(dict(id=cid,first=pick(start),more=pick(more)))
                sealed[cid]=dict(family=names[i],shape=j,context=k,tests=pick(rest))
    rng.shuffle(public)
    require(len(sealed)==len(public)==192,"Bad split")
    seal(LOCAL/"observed.json",public)
    seal(LOCAL/"later.json",sealed)
    print(seal(OUT/"start.json",spec()))


def spec():
    return dict(model=version()["local"],protocol=sha(POLICY),script=sha(__file__),budget=BUDGET,
              observed=sha(LOCAL/"observed.json"),challenge=sha(LOCAL/"later.json"),
              study="anonymous relation proposals with direct example revision, not the whole partner")


def unit(t,rows):
    return Unit("estimate",("x","y"),t,[v[0]for v in rows])


def predict(worker):
    fixed=read(OUT/"start.json")
    require(spec()==fixed,"Study changed")
    m=Joint()
    models=default_models()[0],m.branch("survive")
    library=Library(name="whole-concepts")
    subjects=read(LOCAL/"observed.json")
    def act(rows,prior=None,others=()):
        before=time.perf_counter()
        sit=Situation(rows)
        recalled,_=library.suggest(m,sit)
        if prior:recalled=[prior.code]+[c for c in recalled if key(c)!=prior.identity]
        result,_=plan(m,sit,"",None,recalled=recalled,budget=BUDGET,prior=prior,models=models,others=others)
        require(result.evaluated<=BUDGET,"Search exceeded budget")
        choices=result.matches[:6]
        revision=result.rounds[0] if result.rounds and result.rounds[0].get("mode")=="revisit" else {}
        return dict(options=[v.t.code for v in choices],used=result.evaluated,cost=time.perf_counter()-before,
                    revisited=revision.get("revisited_rivals",[]))
    rng=random.Random(94+worker)
    for k in range(worker,len(subjects),WORKERS):
        subject=subjects[k]
        path=LOCAL/("predictions/"+str(k)+".json")
        if path.exists():
            require(read(path)["stamp"]==key(fixed),"Different prediction");continue
        attempt=act(subject["first"])
        terms=[Term.read(q)for q in attempt["options"]]
        receipt=None;prior=None;others=[]
        if terms:
            observed,receipt=guest().evaluate([unit(z,subject["first"])for z in terms])
            require(receipt["state"]=="ran","Earlier review failed")
            admitted=[z for z,y in zip(terms,observed,strict=True) if key(y)==key([v[1]for v in subject["first"]])]
            if admitted:prior,*others=admitted
        results={}
        modes=list(MODES)
        rng.shuffle(modes)
        for tag in modes:
            rows=subject["first"]+subject["more"]
            outcome=act(rows,prior if tag!="fresh"else None,others if tag=="group"else ())
            results[tag]=outcome
        seal(path,dict(stamp=key(fixed),subject=subject["id"],attempt=attempt,receipt=receipt,
                    prior=prior.code if prior else None,others=[v.code for v in others],predictions=results))
        if (k//WORKERS)%10==0:print(worker,k,flush=True)
    require(fixed==spec(),"Run changed")


def commit():
    fixed=read(OUT/"start.json")
    require(fixed==spec(),"Run changed")
    items={}
    for k,subj in enumerate(read(LOCAL/"observed.json")):
        path=LOCAL/("predictions/"+str(k)+".json")
        q=read(path)
        require(q["subject"]==subj["id"] and q["stamp"]==key(fixed),"Wrong submission")
        items[str(k)]=sha(path)
    print(seal(OUT/"submission.json",dict(stamp=key(fixed),items=items)))


def grade():
    pin=read(OUT/"submission.json")
    require(pin["stamp"]==key(spec()),"Model changed")
    later=read(LOCAL/"later.json")
    counts=Counter()
    total={m:Counter()for m in MODES}
    seen=[];units={}
    for k,item in enumerate(read(LOCAL/"observed.json")):
        path=LOCAL/("predictions/"+str(k)+".json")
        require(sha(path)==pin["items"][str(k)],"Changed prediction")
        r=read(path)
        detail=later[item["id"]]
        label="no earlier result"
        if r["prior"] is not None:
            v=Term.read(r["prior"])
            new=execute(v,[w[0]for w in item["more"]])
            label="confirmed" if key(new)==key([w[1]for w in item["more"]]) else "refuted"
        counts[label]+=1
        counts["with rivals"]+=bool(r["others"])
        counts["reopened"]+=bool(r["predictions"]["group"]["revisited"])
        row=dict(subject=item["id"],group=label,family=detail["family"],context=detail["context"],results={})
        for m,t in r["predictions"].items():
            total[m]["uses"]+=t["used"]
            total[m]["seconds"]+=t["cost"]
            program=None
            if t["options"]:
                best=Term.read(t["options"][0])
                u=unit(best,item["first"]+item["more"]+detail["tests"])
                units[u.receipt()]=u
                program=u.receipt()
                total[m]["submitted"]+=1
                total[m]["retained"]+=int(key(best.code)==key(r["prior"]))
            row["results"][m]=dict(unit=program,correct=False)
        seen.append(row)
    data={};proof=[]
    keys=list(units)
    for k in range(0,len(keys),8):
        batch=keys[k:k+8]
        y,receipt=guest().evaluate([units[q]for q in batch])
        require(receipt["state"]=="ran","Missing execution")
        proof.append(receipt);data.update(zip(batch,y,strict=True))
    for item,row in zip(read(LOCAL/"observed.json"),seen,strict=True):
        expected=[w[1]for w in item["first"]+item["more"]+later[item["id"]]["tests"]]
        for tag,out in row["results"].items():
            ok=key(data.get(out["unit"]))==key(expected)
            out["correct"]=ok
            total[tag]["correct"]+=ok
            total[tag][row["group"]]+=ok
        current=row["results"]["group"]["correct"];former=row["results"]["favorite"]["correct"]
        counts["gains"]+=current and not former
        counts["losses"]+=former and not current
        counts["different"]+=row["results"]["group"]["unit"]!=row["results"]["favorite"]["unit"]
    print(counts,total)
    print(seal(OUT/"results.json",dict(pin=sha(OUT/"submission.json"),counts=counts,methods=total,rows=seen,proof=proof)))


if __name__=="__main__":
    if sys.argv[1]=="predict":predict(int(sys.argv[2]))
    else:{"setup":setup,"commit":commit,"grade":grade}[sys.argv[1]]()

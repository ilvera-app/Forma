"""Supplementary experiment on untouched development tables. Generate plans using only table data."""
from .reversal import *
EXP=FOLDER/"imagine"
CACHE=BANK/"imagine"
def prepare():
    tables,train=source("train")
    ids=sorted(t for t in tables if split(t)>=8 and tables[t]["rows"] and len(tables[t]["header"])>=2)
    human=read(BANK/"human-train.json")
    speaker=speaker_bank()
    support=[(t["table_id"],t["question"],t["sql"])for t in verified(tables,[e for e in train if split(e["table_id"])<5])]
    rng=random.Random(22216)
    rng.shuffle(support)
    shapes=[form(p) for tid,s,p in human if speaker.get(form(p))]
    raw=[]
    unique=set()
    for _ in range(52000):
        tid=rng.choice(ids)
        t=tables[tid]
        agg,ops=rng.choice(shapes)
        if len(ops)>=len(t["header"]):continue
        sel,*columns=rng.sample(range(len(t["header"])),1+len(ops))
        row=rng.choice(t["rows"])
        if any(c>=len(row)for c in columns):continue
        plan=dict(sel=sel,agg=agg,conds=[[c,k,row[c]]for c,k in zip(columns,ops)])
        if (tid,signature(plan))in unique:continue
        try:result=run(t,plan)
        except (ValueError,TypeError,IndexError):continue
        if result is None:continue
        unique.add((tid,signature(plan)))
        phrases=utterances(t,plan,speaker,8)
        if phrases:raw.append((tid,rng.choice(phrases),plan))
    judge=fit_reader(tables,human)
    guesses=listen(judge,tables,[(tid,s)for tid,s,p in raw])
    kept=[r for r,g in zip(raw,guesses,strict=True)if signature(r[2])==signature(g)]
    n=min(len(kept),len(human))
    arms=dict(seed=human,autonomous=kept[:n],augment=human+kept[:n],reuse=human+support[:n])
    files={k:seal(CACHE/(k+".json"),v)for k,v in arms.items()}
    seal(EXP/"design.json",dict(files=files,n=n,created=len(raw),accepted=len(kept),seed=len(human),
           tables=len(ids),sources=sources(),script=sha(__file__),benchmark="dev"))
    print(n,len(raw),len(kept))

def forecast(arm):
    pin=read(EXP/"design.json")
    file=CACHE/(arm+".json")
    require(pin["files"][arm]==sha(file) and pin["script"]==sha(__file__)and pin["sources"]==sources(),"changed")
    tables,_=source("train")
    model=fit_reader(tables,read(file))
    test,rows=source("dev")
    require(not set(tables)&set(test),"same table")
    prompts=[(x["table_id"],x["question"])for x in rows]
    guesses=listen(model,test,prompts)
    seal(CACHE/(arm+"-out.json"),dict(prompts=key(prompts),answers=guesses))

def assess():
    pin=read(EXP/"design.json")
    files={k:sha(CACHE/(k+"-out.json"))for k in pin["files"]}
    seal(EXP/"lock.json",files)
    tables,rows=source("dev")
    report={}
    for arm in files:
        r=read(CACHE/(arm+"-out.json"))
        require(r["prompts"]==key([(x["table_id"],x["question"])for x in rows]),"prompts changed")
        score=Counter()
        for x,g in zip(rows,r["answers"],strict=True):
            score["n"]+=1
            score["exact"]+=int(signature(x["sql"])==signature(g))
        report[arm]=score
    seal(EXP/"scores.json",report)
    print(report)
if __name__=="__main__":
    with threadpool_limits(limits=1):
        a=sys.argv[1]
        if a=="prep":prepare()
        elif a=="grade":assess()
        else:forecast(a)

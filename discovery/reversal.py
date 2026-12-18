"""Can learning to speak teach a reader? Three separate training populations and unseen human questions."""
from .language import *
import warnings,time
import numpy as np
from threadpoolctl import threadpool_limits

BANK=ROOT/"language"
ARMS=["human","reverse","verified","mixed","scrambled"]
def sources():return {s:sha(HOME/"discovery"/s)for s in ("language.py","reversal.py")}

def prep():
    tables,items=source("train")
    good=list(verified(tables,items))
    partitions=[[r for r in good if split(r["table_id"])in ids]for ids in [range(5),range(5,8),range(8,10)]]
    grounding,judge,examples=partitions
    for a,b in itertools.combinations(partitions,2):
        require(not {r["table_id"]for r in a}&{r["table_id"]for r in b},"Shared table")
    speaker,n=learn(tables,grounding)
    seal(BANK/"speaker.json",[[k,v]for k,v in speaker.items()])
    original=[(q["table_id"],q["question"],q["sql"])for q in judge]
    gold=[(q["table_id"],q["sql"])for q in examples]
    raw=[]
    rng=random.Random(31014)
    for i,(tid,p)in enumerate(gold):
        generated=utterances(tables[tid],p,speaker,8)
        rng.shuffle(generated)
        for text in generated[:4]:raw.append((i,tid,text,p))
    print("prepared",len(good),n,len(raw),flush=True)
    reader=fit_reader(tables,original)
    predictions=listen(reader,tables,[(tid,text)for _,tid,text,p in raw])
    accepted=[]
    identities=set()
    stats=Counter()
    for (i,tid,text,p),dec in zip(raw,predictions,strict=True):
        ok=signature(p)==signature(dec)
        if ok:
            accepted.append((tid,text,p))
            identities.add(i)
        stats["agreed"]+=int(ok)
        if not ok and run(tables[tid],dec)==run(tables[tid],p):stats["accidental_execution"]+=1
    # Compare equal sample counts before and after the verification filter.
    full=[(tid,text,p)for i,tid,text,p in raw]
    rng.shuffle(full);rng.shuffle(accepted)
    cap=min(len(accepted),len(original))
    limited=accepted[:cap]
    rng.shuffle(original)
    scramble=[p for tid,text,p in limited]
    # Shuffle sentences, never point to a nonexistent column.
    sentences=[text for tid,text,p in limited]
    rng.shuffle(sentences)
    runs=dict(human=original[:cap],reverse=full[:cap],verified=limited,mixed=original[:cap]+limited,
              scrambled=[(v[0],s,v[2])for v,s in zip(limited,sentences)])
    files={k:seal(BANK/(k+"-train.json"),v)for k,v in runs.items()}
    packet=dict(training_total=len(items),checked=len(good),template_examples=n,partitions=list(map(len,partitions)),
           generated=len(raw),accepted=len(accepted),accepted_programs=len(identities),cap=cap,
           templates=sum(len(v)for v in speaker.values()),metrics=stats,source=sources(),
           files=files,speaker=sha(BANK/"speaker.json"),archive=ARCHIVE)
    seal(FOLDER/"plan.json",packet)
    print("filtered",len(accepted),len(identities),cap,stats,flush=True)


def speaker_bank():
    return {(k[0],tuple(k[1])):v for k,v in read(BANK/"speaker.json")}


def predict(arm):
    pin=read(FOLDER/"plan.json")
    require(pin["source"]==sources()and pin["speaker"]==sha(BANK/"speaker.json"),"Changed speaker or trial")
    f=BANK/(arm+"-train.json")
    require(pin["files"][arm]==sha(f),"Training changed")
    fit=read(f)
    tables,_=source("train")
    start=time.perf_counter()
    reader=fit_reader(tables,fit)
    print(arm,"fit",round(time.perf_counter()-start,1),flush=True)
    unseen,questions=source("test")
    require(not set(tables)&set(unseen),"New tables required")
    # The reader receives only questions and table contents. No original program, not even its arity.
    prompts=[(x["table_id"],x["question"])for x in questions]
    answers=listen(reader,unseen,prompts)
    seal(BANK/(arm+"-answers.json"),dict(arm=arm,prompts=key(prompts),answers=answers,plan=sha(FOLDER/"plan.json")))
    print(arm,"sealed",len(answers),round(time.perf_counter()-start,1),flush=True)
    if arm not in ("verified","human"):return
    # Self-language diagnostic, independent of and subsequent to human prediction.
    speaker=speaker_bank()
    generated=[]
    for i,q in enumerate(questions):
        tid=q["table_id"]
        options=utterances(unseen[tid],q["sql"],speaker,3)
        for text in options:generated.append((i,tid,text))
    got=listen(reader,unseen,[(tid,text)for i,tid,text in generated])
    seal(BANK/(arm+"-self.json"),dict(ids=[i for i,_,_ in generated],answers=got))
    print(arm,"self",len(got),flush=True)


def grade():
    pin=read(FOLDER/"plan.json")
    require(pin["source"]==sources(),"Trial changed")
    files={a:sha(BANK/(a+"-answers.json"))for a in ARMS}
    seal(FOLDER/"predictions.json",files)
    tables,items=source("test")
    train,seen=source("train")
    known={key(token(r["question"]))for r in seen}
    speaker=speaker_bank()
    flags=[]
    for q in items:
        p=q["sql"]
        table=tables[q["table_id"]]
        verified0=run(table,p)is not None
        temp=template(table,q)
        common=bool(temp and any(tuple(w)==temp for w,n in speaker.get(form(p),[])))
        flags.append((verified0,common,key(token(q["question"]))in known))
    totals={}
    decisions={}
    paired={}
    for arm in ARMS:
        path=BANK/(arm+"-answers.json")
        require(sha(path)==files[arm],"Unsealed prediction")
        r=read(path)
        require(r["prompts"]==key([(x["table_id"],x["question"])for x in items])and r["plan"]==sha(FOLDER/"plan.json"),"Prompt changed")
        stats=defaultdict(Counter)
        scores=[]
        for i,(x,guess)in enumerate(zip(items,r["answers"],strict=True)):
            p=x["sql"];g=signature(guess);y=signature(p)
            t=tables[x["table_id"]]
            v,common,overlap=flags[i]
            exact=y==g
            scores.append(exact)
            groups=["all",("multiple"if len(y[2])>1 else "single"),("motif"if common else "different_wording")]
            if v:groups.append("executable")
            if not overlap:groups.append("unseen_text")
            if not common and v and not overlap:groups.append("strict")
            a=run(t,p);b=run(t,guess)
            for k in groups:
                c=stats[k]
                c["n"]+=1
                c["exact"]+=int(exact)
                c["select"]+=int(y[0]==g[0])
                c["aggregate"]+=int(y[1]==g[1])
                c["conditions"]+=int(y[2]==g[2])
                c["execution"]+=int(v and a==b)
                c["eligible_execution"]+=int(v)
                c["accidental"]+=int(v and not exact and a==b)
        totals[arm]=dict(stats)
        decisions[arm]=np.asarray(scores,dtype=int)
        if arm in ("human","verified"):
            own=read(BANK/(arm+"-self.json"))
            c=Counter();groups=defaultdict(list)
            for j,g in zip(own["ids"],own["answers"],strict=True):
                ok=signature(g)==signature(items[j]["sql"])
                c["n"]+=1;c["exact"]+=int(ok)
                groups[j].append(ok)
            c["intents"]=len(groups)
            c["all_three"]=sum(len(v)==3 and all(v)for v in groups.values())
            totals[arm]["self"]=c
        print(arm,stats["all"],flush=True)
    names,ix=np.unique([x["table_id"]for x in items],return_inverse=True)
    weights=np.bincount(ix)
    for curr,baseline in (("mixed","human"),("verified","reverse"),("verified","human")):
        d=decisions[curr]-decisions[baseline]
        z=np.bincount(ix,weights=d)
        rng=np.random.default_rng(9523)
        ids=rng.integers(len(weights),size=(1500,len(weights)))
        sample=z[ids].sum(1)/weights[ids].sum(1)
        paired[curr+"_"+baseline]=dict(delta=float(d.mean()),interval=np.quantile(sample,[.025,.975]).tolist(),
               wins=int((d>0).sum()),losses=int((d<0).sum()))
    seal(FOLDER/"results.json",dict(totals=totals,paired=paired,tables=len(names),lock=sha(FOLDER/"predictions.json")))
    print(paired)


if __name__=="__main__":
    warnings.simplefilter("ignore")
    with threadpool_limits(limits=1):
        a=sys.argv[1]
        if a=="prep":prep()
        elif a=="grade":grade()
        else:predict(a)

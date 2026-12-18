"""Score requested direction separately from learned appeal and personal adaptation."""
from __future__ import annotations

from collections import Counter,defaultdict
import itertools,sys,time
from pathlib import Path
import numpy as np

from forma import direction,perception
from forma.direction import Taste,AXES,together
from forma.paths import MODELS,HOME,WHOLE,STATE,STUDY,read,sha,key,require,seal,save,atomic,canonical,digest
from forma.joint import Joint
from forma.review import Artifact,consider
from forma.perception import Population
from forma.mind import pack

DATA=WHOLE/"preference"/"raw"
PLAN=Path(__file__).with_name("BRIEFS.md")
REPORT=HOME/"results"/"direction"
FILE=STATE/"appearance"/"commissions.json"


def assets():
    eye=STUDY/"raw"/"visual-design.npz"
    semantic=STUDY/"raw"/"alignment.npz"
    require(sha(eye)==read(STUDY/"visual-design.json")["cache"]and
            sha(semantic)==read(STUDY/"alignment.json")["arrays"],"Different stimuli")
    with np.load(eye,allow_pickle=False)as data:
        details={str(k):(v,z,t)for k,v,z,t in zip(data["ids"],data["signals"],data["rgb"],data["hashes"],strict=True)}
    with np.load(semantic,allow_pickle=False)as data:
        prompts={str(k):x[1]for k,x in zip(data["prompts"],data["text"],strict=True)}
        images={}
        files={}
        for k,v,h in zip(data["ids"],data["visual"],data["hashes"],strict=True):
            z,thumb,ref=details[str(k)]
            require(h==ref,"Mixed image identity")
            images[str(k)]=direction.features(z,thumb,v)
            files[str(k)]=str(h)
    return images,prompts,files


def refs(split):
    rows=read(DATA/(split+"-cases.json"))
    groups={}
    for i,r in enumerate(rows):
        choices=tuple(r["choices"])
        grp=groups.setdefault(choices,dict(prompt=r["prompt"],cluster=r["cluster"],axes=defaultdict(list)))
        require(r["prompt"]==grp["prompt"]and grp["cluster"]==r["cluster"],"Wrong audience or order")
        grp["axes"][r["axis"]].append(i)
    return rows,groups


def training():
    _,groups=refs("fit")
    grades=read(DATA/"fit-grades.json")
    appearance,prompts,files=assets()
    observed=[]
    truth=[]
    for ids,t in groups.items():
        score=np.full((4,len(AXES)),np.nan)
        for label,indices in t["axes"].items():
            values=[grades[i]for i in indices]
            require(all(sorted(v)==[1,2,3,4]for v in values),"Incomplete comparison")
            score[:,AXES.index(label)]=2.5-np.mean(values,axis=0)
        observed.append(together([appearance[i]for i in ids],prompts[t["prompt"]]))
        truth.append(score)
    params=direction.fit(observed,truth)
    path=MODELS/"direction.npz"
    pack(path,**params)
    report=dict(weights=sha(path),cases=sha(DATA/"fit-cases.json"),grades=sha(DATA/"fit-grades.json"),
                script=sha(__file__),version=sha(direction.__file__),protocol=sha(PLAN),
                training_pairs=len(grades)*6,scenes=len(groups),pictures=len({q for i in groups for q in i}),
                clusters=len({v["cluster"]for v in groups.values()}))
    save(path.with_suffix(".json"),report)
    print("fit",report["scenes"],report["training_pairs"],flush=True)


def profile():
    return dict(procedure=sha(__file__),scorer=sha(direction.__file__),train=sha(MODELS/"direction.json"),
                control=sha(perception.__file__),intended=sha(PLAN),archive=sha(DATA/"test-cases.json"))


def views(group,top,alternative):
    full=top.assess(group)
    blind=top.assess(dict(group,brief=alternative))
    return dict(visual=full["appearance"],joint=full["composition"],other=blind["composition"],
                clip={k:full["agreement"]for k in AXES},clip_other={k:blind["agreement"]for k in AXES})


def predict():
    expected=profile()
    cases,groups=refs("test")
    initial,train=refs("fit")
    appearance,prompts,files=assets()
    known={q["cluster"]for q in train.values()}
    require(not known&{v["cluster"]for v in groups.values()},"Train item repeated")
    used={files[q]for row in train for q in row}
    duplicate={files[q]for row in groups for q in row}&used
    top=Taste()
    panel=Population("visual")
    brain=Joint()
    previous=read(DATA/"test-forecasts.json")["predictions"]
    mapping=read(DATA/"assets.json")
    answers=[None]*len(cases)
    reverse=0.
    parity=0.
    shifted=0.
    prompts_=sorted({v["prompt"]for v in groups.values()},key=key)
    require(len(prompts_)>2,"No other briefs")
    for j,(ids,record)in enumerate(groups.items()):
        text=record["prompt"]
        current=prompts[text]
        other=prompts[prompts_[(prompts_.index(text)+1)%len(prompts_)]]
        group=together([appearance[q]for q in ids],current)
        future=views(group,top,other)
        swapped=views(together([appearance[q]for q in reversed(ids)],current),top,other)
        for k in future:
            for a in AXES:
                v=np.array(future[k][a])
                z=np.array(swapped[k][a][::-1])
                reverse=max(reverse,float(abs(v-z).max()))
        pictures=[]
        for q in ids:
            raw=(DATA/mapping[q]["image"]).read_bytes()
            require(digest(raw)==files[q],"Wrong pixels")
            pictures.append(Artifact("viewport",raw))
        _,profile_=consider(brain,panel,pictures,text,"transfer")
        if not j:
            # Compare actual local inference with previously recorded float features.
            new=top.observe([v.raw for v in pictures],text)
            for a in AXES:
                diff=abs(np.array(new["composition"][a])-np.array(future["joint"][a])).max()
                parity=max(parity,float(diff))
            print("parity",parity,flush=True)
        for axis,indices in record["axes"].items():
            for i in indices:
                require(cases[i]["axis"]==axis and cases[i]["choices"]==list(ids),"Wrong output scope")
                answers[i]={k:pred[axis] for k,pred in future.items()}
                answers[i].update(population=profile_["estimate"],
                             **{k:previous[i][k]for k in ("remember","popular","convention")})
        if j%10==0:print("predicted",j,flush=True)
    require(all(answers)and reverse<1.e-5 and parity<.001,"Cannot reproduce the input view")
    require(expected==profile(),"Changed model under test")
    atomic(FILE,canonical(answers))
    seal(REPORT/"prediction.json",dict(version=profile(),pin=sha(FILE),groups=len(groups),decisions=len(answers),
         reverse=reverse,parity=parity,duplicate_images=len(duplicate),earlier=sha(DATA/"test-forecasts.json")))



def grade():
    evidence=read(REPORT/"prediction.json")
    require(evidence["version"]==profile()and evidence["pin"]==sha(FILE),"Missing decisions")
    cases,_=refs("test")
    guesses=read(FILE)
    truth=read(DATA/"test-grades.json")
    rng=np.random.default_rng(2160)
    pairs=list(itertools.combinations(range(4),2))
    inventory={}
    for axis in AXES:
        ids=[i for i,r in enumerate(cases)if r["axis"]==axis]
        clusters={v:j for j,v in enumerate(sorted({cases[i]["cluster"]for i in ids}))}
        idx=rng.integers(len(clusters),size=(4000,len(clusters)))
        scores={}
        by={}
        for name in sorted(guesses[0]):
            values=np.zeros(len(clusters))
            sizes=np.zeros(len(clusters))
            for i in ids:
                rank=truth[i]
                require(sorted(rank)==[1,2,3,4],"Missing opinion")
                predicted=guesses[i][name]
                j=clusters[cases[i]["cluster"]]
                for a,b in pairs:
                    margin=predicted[a]-predicted[b]
                    values[j]+=.5 if abs(margin)<1.e-7 else int((margin>0)==(rank[a]<rank[b]))
                    sizes[j]+=1
            by[name]=values/sizes
            scores[name]=dict(correct=float(values.sum()),agreement=float(values.sum()/sizes.sum()),
               interval=np.quantile(by[name][idx].mean(1),[.025,.975]).tolist())
        comparisons={}
        for k in ("visual","other","popular","population","remember"):
            delta=by["joint"]-by[k]
            comparisons[k]=dict(advantage=float(delta.mean()),interval=np.quantile(delta[idx].mean(1),[.025,.975]).tolist())
        inventory[axis]=dict(cases=len(ids),pairs=len(ids)*6,grades=scores,comparisons=comparisons)
        print(axis,len(ids)*6,{k:scores[k]["correct"]for k in ("joint","visual","other","popular","population","remember")})
    save(REPORT/"results.json",dict(records=inventory,commitment=sha(REPORT/"prediction.json"),
         grades=sha(DATA/"test-grades.json"),scope="already exposed human rankings, aggregate reaction only"))


if __name__=="__main__":
    for job in sys.argv[1:]:
        {"train":training,"predict":predict,"grade":grade}[job]()

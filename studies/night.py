"""Continuous, recoverable whole-model practice. This process never opens the external judge."""
from __future__ import annotations

from collections import Counter,defaultdict
import argparse,contextlib,ctypes,datetime,math,os,random,sys,time
from pathlib import Path
import numpy as np
from forma import coach
from forma.concepts import Term,arg,value,Outside,execute
from forma.imagine import Situation,moves,realize
from forma.experience import boards
from forma.joint import Joint,QUESTIONS,CROSS,LOCAL,translated
from forma.paths import HOME,STATE,MODELS,read,sha,key,save,seal,require,component_name,atomic

ROOT=STATE/"practice-run"
OUT=HOME/"results/training"
CONTRACT=HOME/"studies/CONTINUOUS.md"
PARENT=MODELS/"whole.npz"
TRACKS=("student","random")
BATCH=24
SEED=220631
STEP=44


def utc():
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")


@contextlib.contextmanager
def working():
    # Keep a plugged-in machine available only for this process. No screen
    # requirement or change to the user's power plan. Release on every exit.
    if os.name!="nt":
        yield;return
    dll=ctypes.windll.kernel32
    dll.SetThreadExecutionState.argtypes=[ctypes.c_uint32]
    dll.SetThreadExecutionState.restype=ctypes.c_uint32
    active=False
    def renew():
        nonlocal active
        status=(ctypes.c_ubyte*12)()
        if dll.GetSystemPowerStatus(ctypes.byref(status)):
            ac=status[0]==1
            if ac!=active:
                ok=dll.SetThreadExecutionState(0x80000001 if ac else 0x80000000)
                if ok:active=ac
    try:
        renew()
        yield renew
    finally:
        if active:dll.SetThreadExecutionState(0x80000000)


def generated(seed,count):
    """Unseen synthetic situations exclusively from a local RNG and the action calculus."""
    rng=random.Random(seed)
    result=defaultdict(list)
    evidence=[];errors=Counter()
    for i in range(count):
        try:
            def integer():return rng.randint(-12,14)
            def seq():return [integer()for _ in range(rng.randint(0,7))]
            def text():return "".join(rng.choices("bbzAA 9xyz",k=rng.randrange(8)))
            tags=rng.choice(((integer,integer),(integer,integer,integer),(seq,integer),
                             (seq,seq),(text,text),(text,integer),(integer,)))
            rows=[tuple(f()for f in tags)for j in range(10)]
            blank=Situation([(x,0)for x in rows])
            pool=[p for t in blank.atoms()if(p:=blank.observe(t))]
            seen={p.fingerprint for p in pool}
            for depth in range(rng.choice((1,2,2,3))):
                choices=list(moves(pool))
                rng.shuffle(choices)
                chosen=None
                for spec in choices[:180]:
                    p=realize(pool,spec,blank.target)
                    if p and p.t.uses and p.fingerprint not in seen and len({key(v)for v in p.values})>1:
                        chosen=(p,spec);break
                if not chosen:break
                p,spec=chosen
                seen.add(p.fingerprint)
                if depth or rng.random()<.54:
                    task=Situation(list(zip(rows,p.values,strict=True)))
                    context=[task.observe(q.t)for q in pool]
                    if any(q is None for q in context):break
                    origin=key([seed,i,depth,task.source,p.t.identity])
                    for r in boards(task,context,spec,"practice/"+origin,"simulation/"+origin,rng,.65):
                        result[r.kind].append(r)
                    evidence.append(origin)
                pool.append(p)
        except (ValueError,TypeError,IndexError,ArithmeticError)as e:
            errors[type(e).__name__]+=1
    summary=dict(lessons={q:len(v)for q,v in result.items()},count=sum(map(len,result.values())),
               situations=len(evidence),source=key(evidence),errors=dict(errors),seed=seed)
    return result,summary


def split(training):
    # Split by stable owner across questions, including repeated examples.
    def hidden(g):return int(key(["practice-check",g])[:8],16)%9==0
    learn={q:[r for r in rows if not hidden(r.group)]for q,rows in training.items()}
    progress={q:[r for r in rows if hidden(r.group)]for q,rows in training.items()}
    groups=lambda z:{r.group for rows in z.values()for r in rows}
    a,b=groups(learn),groups(progress)
    require(not a&b and all(learn.values())and all(progress.values()),"Bad internal partition")
    return learn,progress,dict(learning=key(sorted(a)),monitor=key(sorted(b)),
        learning_groups=len(a),monitor_groups=len(b),learning_sets=sum(map(len,learn.values())),
        monitor_sets=sum(map(len,progress.values())),overlap=0)


class Network:
    def __init__(self,parent,rate):
        import torch
        self.parent=parent
        keys=[translated(q)+k for q in QUESTIONS for k in LOCAL]+["global."+k for k in CROSS]
        self.params={k:torch.nn.Parameter(torch.from_numpy(parent.w[k].copy())) for k in keys}
        self.optimizer=torch.optim.AdamW(self.params.values(),lr=rate,weight_decay=.004)
        self.losses=defaultdict(list)

    def forward(self,q,x,mask):
        import torch
        pre=translated(q)
        p=self.params
        a={k:p["global."+k]for k in CROSS}
        z=torch.tanh(x@p[pre+"sensory"]+p[pre+"offset"])
        mean=(z*mask[:,:,None]).sum(1,keepdim=True)/mask.sum(1)[:,None,None]
        peak=z.masked_fill(~mask[:,:,None],-torch.inf).amax(1,keepdim=True)
        weights=(z@a["relevance"]).masked_fill(~mask,-1.e6).softmax(1)
        pooled=weights[:,None]@z
        base=z@a["self"]+(z*mean)@a["context"]
        combined=mean@a["average"]+peak@a["peak"]+pooled@a["attended"]
        y=torch.tanh(base+combined+a["shift"])+z
        return torch.tanh(y@a["refine"]+a["final"])@a["answer"]+a["prior"]

    def update(self,q,x,mask,y,teacher):
        import torch
        import torch.nn.functional as F
        logits=self.forward(q,x,mask)
        n=mask.sum(1)
        prob=logits.sigmoid()
        cost=F.binary_cross_entropy_with_logits(logits,y,reduction="none")
        accuracy=((prob-y)**2*mask).sum(1)/n
        event=(cost*mask).sum(1)/n
        normalized=logits.masked_fill(~mask,-1.e6)
        total=y.sum(1)
        ranking=-(normalized.log_softmax(1)*y).sum(1)/total.clamp(min=1)*((total>0)&(total<n))
        loss=.64*event+.72*accuracy+.23*ranking
        if teacher:
            with torch.no_grad():
                gap=y.max(1).values-y.gather(1,normalized.argmax(1)[:,None]).squeeze(1)
                unsure=(4*prob*(1-prob)*mask).sum(1)/n
                weights=1.+teacher*(.24*gap+.13*unsure+.4*accuracy.clamp(max=.25))
                loss_scale=weights/weights.mean()
            loss=loss*loss_scale
        loss=loss.mean()
        self.optimizer.zero_grad(set_to_none=True)
        loss.backward()
        torch.nn.utils.clip_grad_norm_(list(self.params.values()),2.,error_if_nonfinite=True)
        self.optimizer.step()
        self.losses[q].append(float(loss.detach()))

    def export(self):
        w=dict(self.parent.w)
        w.update({k:v.detach().numpy().copy()for k,v in self.params.items()})
        return Joint(weights=w)


def pack(samples,model,q):
    weights=np.array([r.scale for r in samples],dtype=float)
    c=np.cumsum(weights);c/=c[-1]
    h=model.maps[q]
    rows=[np.clip((r.x-h["mean"])*h["inverse"],-6,6)for r in samples]
    return (rows,[r.y for r in samples],c)


def draw(bank,extras,q,rng):
    import torch
    selected=[]
    for p,r in rng.random((BATCH,2)):
        x,y,c=extras[q]if q in extras and p<.27 else bank[q]
        j=min(len(c)-1,int(np.searchsorted(c,r)))
        selected.append((x[j],y[j]))
    width=max(len(v[1])for v in selected)
    raw=np.zeros((BATCH,width,selected[0][0].shape[1]),dtype="f")
    output=np.zeros((BATCH,width),dtype="f")
    mask=np.zeros(output.shape,dtype=bool)
    for i,(x,y)in enumerate(selected):
        mask[i,:len(y)]=True
        output[i,:len(y)]=y
        raw[i,:len(y)]=x
    return tuple(torch.from_numpy(a)for a in (raw,mask,output))


def evaluate(network,pool):
    scores=defaultdict(lambda:defaultdict(list))
    for q,items in pool.items():
        for r in items:
            p=network.read(q,r.x)
            scores[coach.question(q,r)][r.group].append(float(np.mean((p.p-r.y)**2)))
    require(len(scores)==14,"Monitor missing an area")
    return {k:float(np.mean([np.mean(row)for row in v.values()])) for k,v in scores.items()}


def metric(result,base):
    dif=[result[k]-base[k]for k in base]
    return float(np.mean(dif)+.15*max(0.,max(dif)))


def produce(net,monitor,path,base):
    import torch
    model=net.export()
    errors=[]
    for q,group in monitor.items():
        x=group[0].x
        c=model.maps[q]
        z=torch.from_numpy(((x-c["mean"])*c["inverse"]).clip(-6,6))
        with torch.no_grad():
            reference=net.forward(q,z[None],torch.ones((1,len(z)),dtype=torch.bool))[0].numpy()
        errors.append(float(np.max(abs(reference-model.read(q,x).logits))))
    require(max(errors)<.00025,"Torch and native model differ")
    model.save(path)
    checked=Joint(path)
    values=evaluate(checked,monitor)
    return dict(name=path.name,hash=checked.identity,check=values,loss=metric(values,base),
        parity=max(errors),cost={q:float(np.mean(v))for q,v in net.losses.items()})


def fingerprint(net):
    """Compare tensor values, not the incidental storage addresses in an archive."""
    from hashlib import sha256
    h=sha256()
    states=net.optimizer.state_dict()
    h.update(key(states["param_groups"]).encode())
    steps=[]
    for i,(name,p)in enumerate(net.params.items()):
        h.update(name.encode())
        h.update(p.detach().numpy().tobytes())
        for field,v in sorted(states["state"].get(i,{}).items()):
            h.update(field.encode())
            h.update(v.detach().numpy().tobytes())
            if field=="step":steps.append(int(v.item()))
    return dict(digest=h.hexdigest(),steps=steps)


def checkpoint_bytes(state):
    import io,torch
    data=io.BytesIO()
    torch.save(state,data)
    return data.getvalue()


def restore(blob,expected,nets,pin,number):
    import torch,io,hashlib
    require(hashlib.sha256(blob).hexdigest()==expected,"Changed checkpoint")
    c=torch.load(io.BytesIO(blob),map_location="cpu",weights_only=True)
    require(c["pin"]==pin and c["block"]==number,"Wrong checkpoint")
    for tag,net in nets.items():
        w=c["models"][tag]
        require(list(net.params)==list(w),"Changed parameter order")
        with torch.no_grad():
            for n,p in net.params.items():p.copy_(w[n])
        net.optimizer.load_state_dict(c["optimizers"][tag])
        require(fingerprint(net)==c["proof"][tag],"Optimizer mismatch")
    torch.set_rng_state(c["torch"])
    return c


def state_of(nets,pin,i,rng,teacher):
    import torch
    return dict(pin=pin,block=i,rng=rng.bit_generator.state,torch=torch.get_rng_state(),
          teacher=teacher,proof={k:fingerprint(n)for k,n in nets.items()},
          models={k:{name:p.detach()for name,p in n.params.items()}for k,n in nets.items()},
          optimizers={k:n.optimizer.state_dict()for k,n in nets.items()})


def signature(c):
    return key([c["proof"],c["rng"],c["teacher"],c["torch"].tolist()])


def train(name,pilot=False,*,until=None,blocks=6):
    """Continue an immutable chain. The external judge never controls training state."""
    import torch,hashlib
    from time import monotonic
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    torch.use_deterministic_algorithms(True)
    torch.manual_seed(SEED)
    target=ROOT/component_name(name)
    out=OUT/name
    target.mkdir(parents=True,exist_ok=True)
    out.mkdir(parents=True,exist_ok=True)
    require(1<=blocks<=10000,"Invalid block count")
    last=blocks if until is None else until
    require(1<=last<=blocks,"Invalid stopping boundary")
    require(not (out/"finished.json").exists(),"Finished run is immutable")
    model=Joint(PARENT)
    require(model.identity==read(MODELS/"whole.json")["model"],"Parent weights changed")
    training,receipts=coach.inventory()
    learn,monitor,separation=split(training)
    steps=2 if pilot else STEP
    header=dict(parent=model.identity,pilot=pilot,blocks=blocks,threads=1,torch=str(torch.__version__),
         family=list(QUESTIONS),backend="CPU",batch=BATCH,seed=SEED,steps=steps,train_inputs=receipts,
         separation=separation,source_areas={q:len(els)for q,els in training.items()},
         code=sha(__file__),contract=sha(CONTRACT),modules={f.name:sha(f)for f in sorted((HOME/"forma").glob("*.py"))})
    pin=seal(out/"frozen.json",header)
    progress=out/"progress.json"
    baseline=evaluate(model,monitor)
    prepared={q:pack(v,model,q)for q,v in learn.items()}
    rng=np.random.default_rng(SEED)
    teacher={q:1. for q in QUESTIONS}
    nets={tag:Network(model,.000055)for tag in TRACKS}
    session=os.getpid()
    if progress.exists():
        state=read(progress)
        require(state["pin"]==pin and baseline==state["baseline"],"Changed evidence")
        source=state["latest"]
        c=restore((target/source["file"]).read_bytes(),source["checkpoint"],nets,pin,state["block"])
        rng.bit_generator.state=c["rng"]
        teacher=c["teacher"]
        require(signature(c)==source["after"],"Broken chain")
        require(last>state["block"]or last==state["block"]==blocks,"Stop already reached")
        state["resumes"]+=1
    else:
        state=dict(pin=pin,started=utc(),elapsed=0.,block=0,best={},baseline=baseline,updates=0,comparisons=0,
                   generated=0,stage="training",resumes=0)
    for i in range(state["block"]+1,last+1):
        start=monotonic()
        before=signature(state_of(nets,pin,i-1,rng,teacher))
        require(i==1 or before==state["latest"]["after"],"Training reset detected")
        seed=int(rng.integers(1,2**31))
        new,details=generated(seed,6 if pilot else 44)
        extra={q:pack(samples,model,q)for q,samples in new.items()if samples}
        cases=0
        for net in nets.values():net.losses.clear()
        source_teacher=dict(teacher)
        for j in range(steps):
            for q in rng.permutation(QUESTIONS):
                q=str(q)
                batch=draw(prepared,extra,q,rng)
                for tag,n in nets.items():
                    n.update(q,*batch,teacher[q] if tag=="student"else 0.)
                cases+=int(batch[1].sum())
        outputs={t:produce(nets[t],monitor,target/f"{t}-{i:05d}.npz",baseline)for t in TRACKS}
        # Use feedback on training batches only. Monitor and judge cannot change the path.
        for q in teacher:
            a,b=(outputs[k]["cost"][q]for k in TRACKS)
            teacher[q]=float(np.clip(.72*teacher[q]+.28*(.45+min(a,1.)+.5*(a-b)),.25,1.35))
        c=state_of(nets,pin,i,rng,teacher)
        count=steps*len(QUESTIONS)
        for t in TRACKS:
            require(set(c["proof"][t]["steps"]) =={i*steps,i*count},"AdamW step discontinuity")
        blob=checkpoint_bytes(c)
        checksum=hashlib.sha256(blob).hexdigest()
        filename=f"state-{i:05d}-{checksum[:16]}.pt"
        atomic(target/filename,blob)
        require(sha(target/filename)==checksum,"Checkpoint was not committed")
        log=dict(block=i,process=session,before=before,after=signature(c),checkpoint=checksum,file=filename,
            parent={t:state["latest"]["outputs"][t]["hash"]if i>1 else model.identity for t in TRACKS},
            teacher=source_teacher,next_teacher=teacher,generated=details,updates_per_track=count,
            comparisons_per_track=cases,examples_per_track=count*BATCH,outputs=outputs,
            global_steps=max(c["proof"]["student"]["steps"]),wall=monotonic()-start,at=utc(),seed=seed)
        state["block"]=i;state["updates"]+=count;state["generated"]+=details["count"]
        state["elapsed"]+=log["wall"];state["comparisons"]+=cases
        state["latest"]=log;state["ledger"]=key([state.get("ledger"),log])
        save(out/"blocks"/f"{i:05d}.json",log)
        save(progress,state)
        print(name,i,state["updates"],source_teacher["compose"],log["after"][:12],flush=True)
    if last<blocks:return
    versions={"old":model.identity}
    require(sha(PARENT)==model.identity,"Active file changed")
    atomic(out/"old.npz",PARENT.read_bytes())
    for tag in TRACKS:
        info=state["latest"]["outputs"][tag]
        f=out/f"{tag}.npz"
        atomic(f,(target/info["name"]).read_bytes())
        require(sha(f)==info["hash"],"Weight export mismatch")
        versions[tag]=sha(f)
    state.update(stage="finished",finished=utc(),versions=versions)
    save(progress,state)
    print(seal(out/"finished.json",state),flush=True)


if __name__=="__main__":
    opts=argparse.ArgumentParser()
    opts.add_argument("name")
    opts.add_argument("--pilot",action="store_true")
    opts.add_argument("--until",type=int)
    opts.add_argument("--blocks",type=int,default=6)
    args=opts.parse_args()
    train(args.name,args.pilot,until=args.until,blocks=args.blocks)

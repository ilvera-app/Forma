"""Persistent single-writer runtime for the tested neural models. No evaluator imports."""
from pathlib import Path
import copy
import torch
from forma.paths import read,save,sha,require,STATE,HOME
from .active_continuity import Memory,fit_memory
from .transfer_memory import Transfer
from .tensor_process import TensorProcess
from .exact_phase import PhaseCode

DATA=STATE/"continuity-v2"
REPORT=HOME/"results/continuity-v2"

def learning_packet(records):
    """Anonymous padded tapes. A presence bit distinguishes an absent event from all negatives."""
    rows=[]
    for x,a,y in records:
        require(x.ndim==3 and y.shape==x.shape and x.size(2)==6 and a.shape[:2]==x.shape[:2]
                and a.ndim==4 and a.size(3)==4 and 3<=a.size(2)<=6,"expected signed multistep observations")
        require(all(bool((v.abs()==1).all())for v in (x,a,y)),"invalid observation")
        tape=x.new_full((*a.shape[:2],6,5),-1)
        tape[:,:,:a.size(2),:4]=a
        tape[:,:,:a.size(2),4]=1
        rows.append((torch.cat([x,tape.flatten(2)],2),y))
    u,v=[torch.cat(items,1)for items in zip(*rows)]
    # Guard probes and public context are always distinct, even with repeated measurements.
    x,z=[],[]
    for inputs,outputs in zip(u,v):
        unique,inverse=inputs.unique(dim=0,return_inverse=True)
        if len(unique)<40:continue
        pos=torch.arange(len(inputs))
        first=pos.new_full((len(unique),),len(inputs))
        first.scatter_reduce_(0,inverse,pos,"amin")
        require(torch.equal(outputs[first[inverse]],outputs),"contradictory deterministic observations")
        ids=first.sort().values[:40]
        x.append(inputs[ids])
        z.append(outputs[ids])
    if not x:return None
    x,z=torch.stack(x),torch.stack(z)
    return x[:,:32],z[:,:32],x[:,32:],z[:,32:]

class Continuing:
    """One local stream. The manifest commits the shared weights and isolated worlds together."""
    def __init__(self,path):
        self.path=Path(path)
        self.index=self.path/"current.json"
        if self.index.exists():
            self.meta=read(self.index)
            file=self.path/self.meta["checkpoint"]
            expected=self.meta["sha"]
        else:
            self.meta=dict(revision=0,worlds={})
            file=DATA/"projected/step-11.pt"
            expected=read(REPORT/"projected/log.json")[-1]["version"]
        require(sha(file)==expected,"shared checkpoint changed")
        self.shared=Transfer.load(file).connect(DATA/"transport/2200.pt",read(REPORT/"transport/2200.json")["sha"])
        f=DATA/"tensor/8.pt"
        require(sha(f)==read(REPORT/"tensor/8.json")["sha"],"temporal checkpoint changed")
        self.tensor=TensorProcess().eval()
        self.tensor.load_state_dict(torch.load(f,weights_only=True,map_location="cpu")["net"])

    @torch.no_grad()
    def choose(self,x,z,r,q,*,candidate=False):
        preds=self.shared.policy(x,z,r,q)[0]
        return preds["live" if candidate else "previous"][0].argmax(1)

    def commit(self,learner,world=None):
        next_meta=copy.deepcopy(self.meta)
        j=next_meta["revision"]+1
        if world is not None:
            name,memory=world
            f=self.path/f"process-{j}.pt"
            memory.save(f)
            next_meta["worlds"][name]=dict(file=f.name,sha=sha(f))
        f=self.path/f"shared-{j}.pt"
        learner.save(f)
        next_meta.update(revision=j,sha=sha(f),checkpoint=f.name)
        save(self.index,next_meta)
        self.meta=next_meta
        self.shared=learner

    def observe(self,packets,guard):
        """Learn from a stream of externally verified contexts, with separately reserved checks."""
        learner=copy.deepcopy(self.shared)
        result=learner.advance(packets,guard)
        self.commit(learner)
        return result

    def study(self,name,n,measure,matched):
        """Receive anonymous episodes, forecast locally and pass observations into shared replay."""
        require(type(name)is str and name and name not in self.meta["worlds"],"use a fresh experience name")
        require(type(n)is int and n>0,"empty study")
        initial=[]
        def sensor(ids,l,h):
            data=measure(ids,l,h)
            if l==0:initial.extend(data)
            return data
        def links(ids,extra):
            data=matched(ids,extra)
            if not extra:initial.extend(data)
            return data
        memory,log=fit_memory(self.shared.net.base.update,self.tensor,n,sensor,links)
        learner=copy.deepcopy(self.shared)
        packet=learning_packet(initial)
        result=None
        if packet is not None and len(packet[0])>=2:
            cut=max(1,len(packet[0])//4)
            result=learner.advance([tuple(t[cut:]for t in packet)],tuple(t[:cut]for t in packet))
        self.commit(learner,(name,memory))
        return dict(cost=memory.spent.tolist(),routing=log,shared_update=result)

    def recall(self,name,*,integer_phase=False):
        entry=self.meta["worlds"][name]
        f=self.path/entry["file"]
        require(sha(f)==entry["sha"],"process memory changed")
        m=Memory.load(f)
        return compile_phases(m)if integer_phase else m

class IntegerForecast:
    def __init__(self,layer):
        self.code=PhaseCode(layer)
    def __call__(self,x,a):
        return self.code.forecast(x,a)

def compile_phases(memory):
    """Compile a read-only forecast view. Certification is a separate offline experiment."""
    m=copy.copy(memory)
    m.temporal=[(ids,IntegerForecast(phase))for ids,phase in memory.temporal]
    return m

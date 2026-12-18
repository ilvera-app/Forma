"""Vectorize adaptation of independent memories sharing the same observation shape."""
from .experience_store import ExperienceStore,signed,require,torch,initialize,seed_from,consolidate,Lifted

class ParallelWorlds(ExperienceStore):
    def update_many(self,collection,steps=128,seed=13008):
        """Map system keys to batches. Same schema, batch sizes and duration counts per call."""
        require(collection and type(steps)is int and steps>=0,"empty collection or invalid steps")
        pending={}
        layouts=set()
        existing=set()
        for name,batches in collection.items():
            require(type(name)is str and name,"key")
            prior=self.worlds.get(name)
            existing.add(prior is not None)
            old={}if prior is None else dict(prior["evidence"])
            shape=None if prior is None else prior["shape"]
            added=0
            for x,a,y in batches:
                x,a,y=signed(x,2),signed(a,3),signed(y,2)
                require(len(x)==len(a)and x.shape==y.shape and a.size(1)>=2,"invalid episode")
                dims=x.size(1),a.size(2)
                require(shape is None or shape==dims,"changed schema")
                shape=dims
                t=a.size(1)
                samples=(x.clone(),a.clone(),y.clone())
                old[t]=tuple(torch.cat([l,r])for l,r in zip(old[t],samples))if t in old else samples
                added+=len(x)
            require(added>0,"empty update")
            layout=tuple(sorted((t,len(row[0]))for t,row in old.items()))
            layouts.add((shape,layout))
            pending[name]=dict(shape=shape,count=sum(n for t,n in layout),evidence=old)
        require(len(layouts)==1 and len(existing)==1,"batch only equivalent layouts and visit histories")
        (s,d),layout=next(iter(layouts))
        episodes=[tuple(torch.stack(values)for values in zip(*(p["evidence"][t]for p in pending.values())))for t,n in layout]
        with torch.random.fork_rng(devices=[]):
            if existing=={False}:
                parts=sum(n for t,n in layout)//32
                if parts and sum(n for t,n in layout)%32==0 and all(n%parts==0 for t,n in layout):
                    w=initialize(self.shared.update,episodes)
                else:
                    with torch.no_grad():w=self.shared.update.adapt(episodes)
                torch.manual_seed(seed)
                net=seed_from(w,s,d)
                # Same random initialization per system. Batch order cannot supply a task identity.
                with torch.no_grad():
                    for layer in (net.bias,net.out):layer.w.copy_(layer.w[:1].clone().expand_as(layer.w))
            else:
                net=Lifted(len(pending),s,d)
                state=net.state_dict()
                for param in state:
                    if param!="pair":state[param]=torch.cat([self.worlds[name]["state"][param]for name in pending])
                net.load_state_dict(state)
            if steps:consolidate(net,episodes,steps,lambda *a:None,8954)
            require(all(bool(v.isfinite().all())for v in net.parameters()),"failed adaptation")
        for i,p in enumerate(pending.values()):
            p["state"]={k:(v if k=="pair"else v[i:i+1]).clone()for k,v in net.state_dict().items()}
        self.worlds.update(pending)
        return {k:p["count"]for k,p in pending.items()}

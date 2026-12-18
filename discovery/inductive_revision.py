"""Post-development extension. Reuse the frozen density, with an additional
way of finding the same transformation feature when observations are lossy."""
from .inductive_runtime import Mind,STATES,torch,np,require
from .partial_order import infer

class PartialMind(Mind):
    @torch.no_grad()
    def batch(self,x,z,r,q):
        x,z,r,q=(np.array(t,order="C",copy=True)for t in (x,z,r,q))
        require(x.shape[1:]==(32,12)and z.shape==(len(x),32,8)and
                r.shape==(len(x),32,2)and q.shape==(len(x),8,12),"dimensions")
        data=self.builder.build(x,z,r,q)
        term,mask,meta,goals,old=data
        before=self.heads["decision"](*data)[:2] if self.controls else None
        added=[]
        for i in range(len(x)):
            pred=None if meta[i,0,4]>0 or meta[i,0,8]>0 else infer(x[i],z[i],q[i])
            added.append(int(pred is not None))
            if pred is None:continue
            logv=torch.tensor(pred@STATES.T,dtype=term.dtype)
            logv-=logv.amax(1,keepdim=True)
            term[i,:,:,5]=logv
            meta[i,:,4]=1
            # Unknown cost and support of the partial code are left at zero.
            p=logv.softmax(1)
            meta[i,:,20]=p.amax(1)
            # Recover natural parameters from log probability differences
            # for the frozen reference state model.
            grid=torch.tensor(STATES,dtype=term.dtype)
            theta=2*term[i,:,:,0]@grid/len(grid)
            meta[i,:,26]=((p@grid)*torch.tanh(theta/2)).mean(1)
            meta[i,:,32]=(p*mask[i]).sum(1)
        arms=self.infer(data)
        if before is not None:arms["unrevised"]=before
        results=[]
        for i in range(len(x)):
            answers={}
            for name,(rank,energy)in arms.items():
                choice=int(rank[i].argmax())
                states=STATES[energy[i].argmax(1).numpy()]
                answers[name]=(choice,states,rank[i].sigmoid().numpy())
            results.append((answers,meta[i,0,[4,8]].int().tolist()+[added[i]]))
        return results

if __name__=="__main__":
    from pathlib import Path
    import sys,json
    torch.set_num_threads(1)
    print(json.dumps(PartialMind().choose(**json.loads(Path(sys.argv[1]).read_bytes())),indent=2))

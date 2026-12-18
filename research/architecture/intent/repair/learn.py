"""Only training examples enter the learner. All saved weights stay local to this trial."""
from data import ROOT,digest,cache,torch
from relations import Binder,tensorize,F
import time,sys
def fit(seed):
    torch.manual_seed(seed)
    torch.set_num_threads(4)
    examples,vec=cache()
    add,more,ids,sha=torch.load(ROOT/'vectors.tmp',map_location='cpu',weights_only=True)
    assert sha==digest(ROOT/'data.py')
    examples=[examples[i] for i in ids]+add
    vec=[vec[i] for i in ids]+more
    text,item,owner,y=tensorize(examples,vec,1)
    del vec,more
    model=Binder()
    opt=torch.optim.AdamW(model.parameters(),lr=.002)
    weights=torch.tensor([1.,3.,3.])
    for epoch in range(9):
        start=time.time()
        hits=0
        if epoch==7:opt.param_groups[0]['lr']=.0006
        for b in torch.randperm(len(item)).split(128):
            w=int(item[b,:,1].sum(1).max())
            x=text[owner[b],:w]
            out=model(x,item[b,:w])
            loss=F.cross_entropy(out.transpose(1,2),y[b,:w],weight=weights)
            opt.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(),3)
            opt.step()
            hits+=int(((out.argmax(-1)==y[b,:w])|(y[b,:w]==-100)).all(1).sum())
        print(seed,epoch,round(hits/len(item),4),round(time.time()-start,1),flush=True)
    torch.save(model.state_dict(),ROOT/f'model-{seed}.pt')

if __name__=='__main__':fit(int(sys.argv[1]))

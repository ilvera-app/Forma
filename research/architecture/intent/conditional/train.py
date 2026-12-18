from architecture import *
from teaching import episodes
import json, hashlib


def train():
    rows=[tuple(x) for x in json.loads((I/'linked/cross-training.json').read_text())]
    assert len(rows)==5053
    original=len(rows)
    rows=list(dict.fromkeys(rows+list(episodes())))
    keys={}
    for label,text in rows:
        toks=tuple(words(text))
        if toks in keys and keys[toks]!=label:raise ValueError('conflicting training evidence')
        keys[toks]=label
    content=json.dumps(rows,ensure_ascii=True,indent=1)
    (D/'training.json').write_text(content)
    digest=hashlib.sha256(content.encode()).hexdigest()
    print('count',len(rows),digest,flush=True)
    cache=D/'text.cache'
    if cache.exists():
        saved,vec=torch.load(cache,map_location='cpu',weights_only=True)
        assert saved==digest
    else:
        vec=minibatch(Encoder(),[words(text) for _,text in rows])
        torch.save((digest,vec),cache)
    x,mask=pack(vec)
    del vec
    y=torch.tensor([SCOPE.index(k) for k,_ in rows])
    out={}
    for name in ('conditional','flat','original'):
        out[name]=[]
        n=original if name=='original' else len(rows)
        for seed in range(3):
            torch.manual_seed(11095+seed)
            order=torch.Generator().manual_seed(4158+seed)
            net=Context(name)
            opt=torch.optim.AdamW(net.parameters(),lr=.0022)
            for epoch in range(7):
                if epoch==5:opt.param_groups[0]['lr']=.0006
                for chunk in torch.randperm(n,generator=order).split(192):
                    width=int(mask[chunk].sum(1).max())
                    z=net(x[chunk,:width],mask[chunk,:width])
                    loss=net.loss(z,y[chunk])
                    opt.zero_grad()
                    loss.backward()
                    torch.nn.utils.clip_grad_norm_(net.parameters(),2)
                    opt.step()
            print(name,seed,round(float(loss.detach()),5),flush=True)
            out[name].append(net.eval().state_dict())
    with (D/'context.pt').open('xb') as f:torch.save(out,f)


if __name__=='__main__':train()

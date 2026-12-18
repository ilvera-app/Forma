from forecast import *
from lessons import lessons
import json, hashlib


def fit():
    assert __debug__
    small, full = lessons()
    seen = {}
    for tag, text in full:
        key = tuple(words(text))
        assert not key in seen or seen[key] == tag
        seen[key] = tag
    assert small == full[:len(small)]
    (D/'training.json').write_text(json.dumps(full,indent=1))
    print("training only",len(full),len(small),flush=True)
    cache = D/'lessons.cache'
    fingerprint = hashlib.sha256((D/'training.json').read_bytes()+(D.parent/'assurance/features.py').read_bytes()).hexdigest()
    if cache.exists():
        digest, vectors = torch.load(cache, weights_only=True)
        assert digest == fingerprint
    else:
        vectors = minibatch(Encoder(),[words(text) for _,text in full])
        torch.save((fingerprint,vectors),cache)
    x, mask = batch(vectors)
    y = torch.tensor([LABELS.index(k) for k,_ in full])
    states = {}
    for variant in ('joint','individual','direct','joint-original'):
        states[variant]=[]
        size = len(small) if '-' in variant else len(full)
        for seed in range(3):
            torch.manual_seed(77390+seed)
            order = torch.Generator().manual_seed(77890+seed)
            model = Forecast(variant.split('-')[0])
            opt = torch.optim.AdamW(model.parameters(),lr=.003)
            for epoch in range(13):
                if epoch == 10:
                    opt.param_groups[0]['lr'] = .0007
                for ix in torch.randperm(size,generator=order).split(128):
                    width = int(mask[ix].sum(1).max())
                    logits = model(x[ix,:width],mask[ix,:width])
                    loss = model.loss(logits, y[ix])
                    opt.zero_grad()
                    loss.backward()
                    torch.nn.utils.clip_grad_norm_(model.parameters(),3)
                    opt.step()
            states[variant].append(model.eval().state_dict())
            print(variant,seed,round(float(loss.detach()),5),flush=True)
    torch.save(states,D/'forecasts.pt')


if __name__ == '__main__':
    fit()

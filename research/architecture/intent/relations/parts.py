from outside import src
from features import *
from collections import Counter
import json,subprocess,random,re
from torch import nn
from torch.nn import functional as F

def cohorts():
    raw=subprocess.check_output(['curl.exe','-fsSL','--max-time','60',src])
    assert hashlib.sha256(raw).hexdigest()==json.loads((D/'outside.json').read_text())['digest']
    data=json.loads(raw)
    count=Counter();train=[]
    for text,key in data['train']:
        if count[key]<8:train.append((text,key))
        count[key]+=1
    test=data['test']
    order=list(range(len(test)))
    random.Random(4407).shuffle(order)
    for i,j in enumerate(order):
        if test[i][1]==test[j][1]:
            k=next(k for k in range(len(order)) if test[order[k]][1]!=test[i][1] and test[k][1]!=test[j][1])
            order[i],order[k]=order[k],order[i]
    pairs=[[test[i],test[j]] for i,j in enumerate(order)]
    rng=random.Random(7411)
    groups=sorted(set(k for _,k in test))
    rng.shuffle(groups)
    blocks=[[] for _ in range(1500)]
    # Distribute each class over 30 different triples. Every record appears once.
    for j,key in enumerate(groups):
        cohort=[t for t in test if t[1]==key]
        rng.shuffle(cohort)
        for i,t in enumerate(cohort):blocks[(30*j+i)%1500].append(t)
    rng.shuffle(blocks)
    return train,test,pairs,blocks

def combine(parts,connectors):
    tokens=[];labels=[]
    for j,(text,key) in enumerate(parts):
        if j:
            sep=connectors[j-1].split()
            tokens.extend(sep);labels.extend([2]*len(sep))
        words=text.split()
        tokens.extend(words);labels.extend([1]+[0]*(len(words)-1))
    return tokens,labels

class Boundaries(nn.Module):
    def __init__(self):
        super().__init__()
        self.net=nn.Sequential(nn.Conv1d(384,80,3,padding=1),nn.GELU(),nn.Dropout(.18),
            nn.Conv1d(80,48,3,padding=1),nn.GELU(),nn.Conv1d(48,3,1))
    def forward(self,x):return self.net(x.transpose(1,2)*19.6).transpose(1,2)

def boundaries(enc,train):
    rng=random.Random(510)
    torch.manual_seed(510)
    mixed=[combine([t],[]) for t in train]
    for _ in range(1800):
        parts=rng.sample(train,rng.choice([2,3]))
        mixed.append(combine(parts,[rng.choice(['and','then','also',',','.','']) for _ in parts[1:]]))
    v=enc.embed([t for t,_ in mixed])
    x=nn.utils.rnn.pad_sequence([h[:,1].float() for h in v],batch_first=True)
    y=nn.utils.rnn.pad_sequence([torch.tensor(l) for _,l in mixed],batch_first=True,padding_value=-100)
    model=Boundaries()
    opt=torch.optim.AdamW(model.parameters(),lr=.002)
    for epoch in range(7):
        for b in torch.randperm(len(x)).split(64):
            w=(y[b]>=0).sum(1).max()
            loss=F.cross_entropy(model(x[b,:w]).transpose(1,2),y[b,:w])
            opt.zero_grad()
            loss.backward()
            opt.step()
    torch.save(model.state_dict(),D/'boundaries.pt')
    return model.eval()

@torch.no_grad()
def extract(enc,model,turns):
    vecs=enc.embed(turns)
    result=[]
    for i in range(0,len(vecs),128):
        b=vecs[i:i+128]
        x=nn.utils.rnn.pad_sequence([v[:,1].float() for v in b],batch_first=True)
        for ws,row in zip(turns[i:i+128],model(x).argmax(-1).tolist()):
            parts=[];current=[]
            for w,label in zip(ws,row):
                if label and current:
                    parts.append(' '.join(current))
                    current=[]
                if label!=2:current.append(w)
            if current:parts.append(' '.join(current))
            result.append(parts)
    return result

@torch.inference_mode()
def mean(enc,texts):
    out=[]
    order=sorted(range(len(texts)),key=lambda i:len(texts[i]))
    for i in range(0,len(order),96):
        batch=enc.t([texts[z] for z in order[i:i+96]],padding=True,return_tensors='pt')
        result=enc.m(**batch).last_hidden_state
        out.append(F.normalize((result*batch.attention_mask[:,:,None]).sum(1)))
    return torch.cat(out)[np.argsort(order)]

def main():
    train,test,pairs,triples=cohorts()
    enc=Encoder()
    model=boundaries(enc,train)
    names=sorted({k for _,k in train})
    reps=mean(enc,[t for t,_ in train])
    centers=F.normalize(torch.stack([reps[[i for i,(_,k) in enumerate(train) if k==name]].mean(0) for name in names]))
    report={'overlap':len({t for t,_ in test}&{t for t,_ in train})}
    cache={}
    for name,cases,seps in [('single',[[r] for r in test],[]),('pairs',pairs,['and']),('triples',triples,['plus','as well as'])]:
        turns=[combine(case,seps)[0] for case in cases]
        full=[' '.join(t) for t in turns]
        print('starting',name,flush=True)
        learned=extract(enc,model,turns)
        methods=dict(learned=learned,split_and=[[p.strip() for p in re.split(r'\band\b',t) if p.strip()] for t in full],
                    given=[[t for t,k in row] for row in cases])
        need=set(full)
        for seq in methods.values():need.update(p for parts in seq for p in parts)
        new=sorted(need-cache.keys())
        if new:
            ranks=(mean(enc,new)@centers.T).topk(3).indices.tolist()
            cache.update({text:[names[j] for j in rank] for text,rank in zip(new,ranks)})
        gold=[{k for t,k in row} for row in cases]
        score={'count':len(cases),'full_top_k':sum(set(cache[t][:len(g)])==g for t,g in zip(full,gold)),
               'count_right':sum(len(p)==len(g) for p,g in zip(learned,gold))}
        for method,proposals in methods.items():
            score[method]=sum({cache[p][0] for p in parts}==g for parts,g in zip(proposals,gold))
        print(name,score,flush=True)
        report[name]=score
        (D/'parts.json').write_text(json.dumps(report,indent=2))
    report['passed']=all(report[k]['learned']-report[k]['full_top_k']>=.15*report[k]['count'] for k in ['pairs','triples']) and report['single']['learned']>=report['single']['full_top_k']-135
    (D/'parts.json').write_text(json.dumps(report,indent=2))
if __name__=='__main__':main()

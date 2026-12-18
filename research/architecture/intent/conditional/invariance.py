"""Invariant linked decisions under irrelevant changes to the discourse context."""
from architecture import *
from teaching import episodes
import hashlib,random,json
from collections import defaultdict


def targets():
    rng=random.Random(165632)
    pick=rng.choice
    for _ in range(240):
        noun=pick(['plan','claim','entry','order','bill','receipt','proposal','survey','document'])
        who=pick(['operator','delegate','author','owner','sender','writer','contributor'])
        time=pick(['time','clock','date','timestamp','precise hour'])
        actor=pick(['account','user ID','identity','name','signature','login'])
        common=pick(['Please check this. ','For the record, ','One more thing. ','','I need a clear answer. '])
        yield 'personal',common+pick([
            f'Does the {who} field on the {noun} refer to me?',
            f'If the {actor} does not match mine this {noun} is useless.',
            f'Were the details under my {actor}?',
            f'Any {time} is allowed if this is my own {noun}.',
            f'Check the {actor} was mine, even if the {time} was different.',
            f'It need only show my {actor}. No constraint on {time}.',
            f'The {time} does not matter here. What I must know is whether I did it.',
            f'I only accept my own {noun} from any point in time.',
            f'Can I tell from the {noun} that the {who} was me?'])
        yield 'timed',common+pick([
            f'Are the {time} and my {actor} both correct?',
            f'Both the {time} and the {actor} must match mine.',
            f'Does the {time} of the {noun} match what is shown for me?',
            f'I need proof of my {actor} with exactly that {time}.',
            f'Please match my {noun} to the requested {time}.',
            f'The {who} must be me and the {time} has to match.'])
        yield 'shared',common+pick([
            f'The {actor} of the {who} makes no difference.',
            f'I have no requirements about {time} or {actor}.',
            f'Disregard {time} and {actor}, any {noun} will do.',
            f'The {who} is of no relevance.',
            f'The {noun} counts irrespective of {who}.',
            f'Anybody may be the {who}, even a newcomer.',
            f'It is not important to me what the {actor} says.',
            f'No need to check either the {who} or the {time}.'])
        yield 'clarify',common+pick([
            f'What did the {who} mean by "my {noun}"?',
            f'Who is the {who} supposed to be?',
            f'Can the {who} be someone else?',
            f'Was the {noun} processed?',
            f'I have to make a decision about the {time}.',
            f'Any word on the {noun} that I asked about?',
            f'Can you clarify whether we need my {actor} or just any {actor}?',
            f'Whose {actor} should we require?',
            f'Should I be checking the {time}?'])


def material():
    rows=list(dict.fromkeys([tuple(x) for x in json.loads((D/'training.json').read_text())]+list(targets())))
    topics=['order','project','colleague','team','department','consultant','manager','company','schedule',
            'office','task','invoice','budget','design','document','record','staff','assignment']
    extras=['This is for my {}.','My {} is waiting.','A week ago I asked about my {}.',
            'My {} had an issue yesterday.','I read what my {} said.','They are waiting on my {}.',
            'My {} raised the question.','I will be away from my {}.','I have until Friday to finish my {}.',
            'My {} has changed.','I have a meeting about the {}.','My {} has five minutes.',
            'We discussed the {} a month ago.','The {} belongs to my colleague.',
            'My {} is ready.','I will tell my {}.','Someone asked about my {}.','I work with a new {}.']
    r=random.Random(8384)
    for i,(tag,text) in enumerate(rows):
        extra=r.choice(extras).format(r.choice(topics))
        prefix=r.random()<.75
        yield tag,text,extra+' '+text if prefix else text+' '+extra,len(words(extra)) if prefix else 0


class Listener(nn.Module):
    def __init__(self):
        super().__init__()
        self.stem=nn.Sequential(nn.Dropout(.10),nn.Linear(384,80),nn.GELU())
        self.mix=nn.Conv1d(80,80,3,padding=1)
        self.focus=nn.Linear(80,6)
        self.features=nn.Sequential(nn.Dropout(.15),nn.Linear(80,72))
        self.decoder=nn.Linear(72,4)

    def forward(self,x,valid):
        v=self.stem(x.float()*19.6)*valid.unsqueeze(-1)
        v=v+F.gelu(self.mix(v.transpose(1,2)).transpose(1,2))
        w=self.focus(v).masked_fill(~valid[:,:,None],-torch.inf).softmax(1)
        value=self.features(v).view(*v.shape[:2],6,12)
        h=(value*w[:,:,:,None]).sum(1).flatten(1)
        return self.decoder(h),w


def vectorize():
    rows=list(material())
    data=json.dumps(rows,indent=1)
    (D/'pairs.json').write_text(data)
    texts=[words(x[1]) for x in rows]+[words(x[2]) for x in rows]
    print('paired rows',len(rows),flush=True)
    tag=hashlib.sha256(data.encode()).hexdigest()
    if (D/'pairs.cache').exists():
        old,x,mask=torch.load(D/'pairs.cache',weights_only=True)
        assert old==tag
    else:
        enc=Encoder()
        base,vec=torch.load(D/'text.cache',weights_only=True)
        original=json.loads((D/'training.json').read_text())
        assert [x[:2] for x in rows[:len(original)]]==list(map(tuple,original))
        assert base==hashlib.sha256(json.dumps(original,ensure_ascii=True,indent=1).encode()).hexdigest()
        vec.extend(minibatch(enc,texts[len(original):]))
        x,mask=pack(vec)
        torch.save((tag,x,mask),D/'pairs.cache')
    support=torch.zeros_like(mask[:len(rows)])
    for i,(_,a,b,start) in enumerate(rows):support[i,start:start+len(words(a))]=True
    y=torch.tensor([SCOPE.index(row[0]) for row in rows])
    return x,mask,support,y


def train():
    x,mask,support,y=vectorize()
    n=len(y)
    states={}
    for mode in ('paired','plain'):
        states[mode]=[]
        for seed in range(2):
            torch.manual_seed(7857+seed)
            net=Listener()
            opt=torch.optim.AdamW(net.parameters(),lr=.002)
            for epoch in range(6):
                if epoch==5:opt.param_groups[0]['lr']=.0006
                for idx in torch.randperm(n).split(128):
                    take=torch.cat((idx,idx+n))
                    width=int(mask[take].sum(1).max())
                    z,focus=net(x[take,:width],mask[take,:width])
                    loss=F.cross_entropy(z,y[idx].repeat(2))
                    if mode=='paired':
                        original,changed=z.softmax(1).chunk(2)
                        outside=~support[idx,:width,None]
                        budget=(focus[len(idx):]*outside).sum(1).mean()
                        loss=loss+.4*(original-changed).square().sum(1).mean()+.5*budget
                    opt.zero_grad()
                    loss.backward()
                    torch.nn.utils.clip_grad_norm_(net.parameters(),2)
                    opt.step()
            states[mode].append(net.state_dict())
            print(mode,seed,float(loss.detach()),flush=True)
    with (D/'paired.pt').open('xb') as f:torch.save(states,f)


if __name__=='__main__':train()

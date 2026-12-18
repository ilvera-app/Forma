"""Learn independent attention for four receipt scopes, preserving seed disagreement."""
from negotiation import variations,extra,Pool,torch,nn,ROOT,G,Encoder,words,F
from pathlib import Path
import random,json
LABEL=['personal','shared','timed','clarify']

def trainset():
    base=[tuple(s.split('|',1)) for s in (G/'training.txt').read_text().splitlines()]+list(extra())+list(variations())
    rng=random.Random(6523)
    # First-person prefixes are crossed with all classes, so the speaker is not always the actor.
    for q in ['I am writing a report. ','I have to update the calendar. ','My manager asked about progress. ',
              'I need an answer. ','Can you tell me something? ','I am following up for a colleague. ']:
        for label in LABEL:
            for _,s in rng.sample([a for a in base[:240] if a[0]==label],5):
                base.append((label,q+s))
    for obj,v in [('parcel','delivered'),('bill','paid'),('letter','mailed'),('survey','completed')]:
        for label,lines in {
          'clarify':['Can I update the checklist to show the @ was %?', 'Am I safe to assume it went through?',
                 'Should I tell my manager the @ is ready?', 'May I close this task?', 'Is the @ I asked about ready?',
                 'Is my understanding correct that the @ was %?', 'Can we consider the @ finished?', 'Is the @ I wanted there?',
                 'Did you find the @ for me?', 'I have a deadline. Was the @ %?'],
          'personal':['Is my account the one that % the @?', 'Does this @ carry my ID?', 'Does the @ show my email?',
                 'Is the @ signed by me?', 'Was it % under my login?', 'Is this @ linked to me?',
                 'Do the records give me credit for the @?', 'I know it was delayed. Did I do it?',
                 'It could be today or last week, but I want my @.', 'It can be at any hour. Was I responsible?'],
          'shared':['Check every account for the @.', 'The entire group counts. Was the @ %?',
                 'It may be mine or yours or someone else’s @.', 'Anyone is eligible, even if it is not mine.',
                 'Search all users for that @.', 'Does anyone have a matching @?',
                 'One of us is sufficient. Did a user do it?', 'Any source counts for this @.',
                 'It could be from me or from you. Both would do.', 'Did somebody, anybody, get the @ %?'],
          'timed':['Did I get my @ % at the exact moment on the slip?', 'Check my account along with that time.',
                 'I care about which second my @ was %.', 'I need the @ from my login at that particular time.',
                 'Does the time of my @ line up with that note?', 'My @ counts only at that instant.',
                 'It should be me, at the exact hour given.', 'Does my @ bear the same date and time?',
                 'I need my @ at that instant.', 'Can I report that I did it at the exact time on the form?']
        }.items():
            for s in lines:base.append((label,s.replace('@',obj).replace('%',v)))
    return list(dict.fromkeys(base))

def encode(vec):
    x=nn.utils.rnn.pad_sequence([v.flatten(1).float() for v in vec],batch_first=True)
    mask=torch.arange(x.shape[1])[None,:]<torch.tensor([len(z) for z in vec])[:,None]
    return x,mask

def train():
    data=trainset()
    enc=Encoder()
    x,mask=encode(enc.embed([words(s) for _,s in data]))
    y=torch.tensor([LABEL.index(k) for k,_ in data])
    torch.set_num_threads(2)
    result=[]
    for seed in range(900,905):
        torch.manual_seed(seed)
        m=Pool(x.shape[-1])
        opt=torch.optim.AdamW(m.parameters(),lr=.004)
        for epoch in range(20):
            for idx in torch.randperm(len(x)).split(64):
                loss=F.cross_entropy(m(x[idx],mask[idx]),y[idx],label_smoothing=.04)
                opt.zero_grad()
                loss.backward()
                opt.step()
        result.append(m.state_dict())
    torch.save(result,ROOT/'responsibility.pt')
    print('training examples',len(data))

@torch.inference_mode()
def predict(vec):
    x,mask=encode(vec)
    results=[]
    for weights in torch.load(ROOT/'responsibility.pt',weights_only=True,map_location='cpu'):
        m=Pool(x.shape[-1])
        m.load_state_dict(weights)
        results.append(m.eval()(x,mask))
    z=torch.stack(results)
    mean=z.mean(0).argmax(1)
    votes=(z.argmax(2)==mean).sum(0)
    return {name:[LABEL[a] if b>=min_votes else 'clarify' for a,b in zip(mean,votes)]
            for name,min_votes in [('mean',0),('four_votes',4),('unanimous',5)]}

if __name__=='__main__':train()

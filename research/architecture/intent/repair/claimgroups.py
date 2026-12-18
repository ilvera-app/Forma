"""Learn whether a scope is specified separately from what it requires.
Development data only. Uses previous feedback, no access to evaluation cases during fitting.
"""
from responsibility import *
import numpy as np

def paired_scopes():
    rng=random.Random(38491)
    data=trainset()
    examples=[]
    for obj,v in [('postcard','sent'),('reservation','booked'),('lesson','recorded'),('ticket','created'),
                  ('shipment','packed'),('document','signed'),('expense','logged'),('design','submitted')]:
        forms={
        'personal':['Did I @ the #?', 'Have I @ it?', 'Was it @ by me?',
            'Is that my #?', 'It needs to have my name against it.', 'Am I the one who @ the #?',
            'My own # is what I need.', 'What about my copy?', 'Am I credited for this?',
            'Check for my name.', 'Does it have me down as the owner?', 'Was it me, as opposed to them?',
            'The date is immaterial, but I need my own #.', 'Only my account counts.', 'I need it under my user ID.',
            'Any time will do as long as I @ the #.', 'My signature needs to be on it.',
            'I want to know whether I personally @ this #.', 'Is that # of mine in there?', 'This has to be mine.'],
        'shared':['All owners are allowed.', 'It can come from any of our accounts.', 'Was it @ by anybody?',
            'Whoever did it is fine.', 'Did anyone do it?', 'Any user can be the owner.',
            'It is okay if a colleague @ it.', 'Their copy would do just as well as my own.',
            'The # need not belong to me.', 'Someone on the team is enough.', 'I accept a # in any name.',
            'Did any of us get that # @?', 'Do not check who did it.', 'Mine and the others are equally good.',
            'Did someone do it?', 'Any username is allowed.', 'A coworker or a bot could have done it, either works.',
            'Everything counts, including copies belonging to other people.', 'Check for that # across the entire group.',
            'It could be yours or mine. Both count.'],
        'timed':['Is mine there at the specified date and time?', 'Match my # and its timestamp.',
            'Check my account to the second.', 'Does my copy have that exact date and time?',
            'Did I do it exactly then?', 'I need a match on my username and that timestamp.',
            'Only that second for my #.', 'Check the # I @ at the stated instant.',
            'Has my # got the time from the note?', 'Is the # mine and at the right moment?',
            'Compare my time with the one we agreed on.', 'My # has to be @ at that time.',
            'My name and that date and time are both required.', 'Did I get the # @ on the stated second?',
            'Please confirm mine at the requested time.', 'Both me and the recorded time matter.'],
        'clarify':['Can I update the board?', 'May I move this forward?', 'Is the # complete?',
            'I need to know if it worked.', 'I am waiting on a #. Is it there?',
            'How is the # looking?', 'Can you tell me what happened?', 'Can I assume success?',
            'Does this count?', 'Which accounts are acceptable?', 'I cannot decide whose # to accept.',
            'Has the # been @?', 'Is the # actually present?', 'Is this the one we need?',
            'Do I get to mark the task complete?', 'I am unclear if any account is okay.',
            'I am still deciding which copy will do.', 'Do we even need to check my username?',
            'Does this version qualify?', 'Are we good to go?', 'Was that @?', 'What about this #?',
            'Do I need it to be my own?', 'Should the time be included?', 'Does it exist?']}
        for label,sentences in forms.items():
            for s in sentences:
                # Correct irregular simple forms in the training renderer.
                plain=s.replace('Did I @','Did I '+dict(sent='send',booked='book',recorded='record',created='create',packed='pack',signed='sign',logged='log',submitted='submit')[v]).replace('#',obj).replace('@',v)
                prefix=rng.choice(['','Here is the situation. ','For the audit, ', 'One last check. ','I have a deadline. ','Can you help me? ',''])
                examples.append((label,prefix+plain))
    return list(dict.fromkeys(data+examples))

class Factors(nn.Module):
    def __init__(self):
        super().__init__()
        self.body=nn.Sequential(nn.Dropout(.18),nn.Linear(768,80),nn.GELU(),nn.Dropout(.2))
        self.att=nn.Linear(80,7)
        self.score=nn.Linear(80,7)
    def forward(self,x,valid):
        v=self.body(x*16)
        weights=self.att(v).masked_fill(~valid[:,:,None],-1e5).softmax(1)
        return (weights*self.score(v)).sum(1)

def train():
    data=paired_scopes()
    enc=Encoder()
    vectors=enc.embed([words(s) for _,s in data])
    x,mask=encode(vectors)
    y=torch.tensor([LABEL.index(k) for k,_ in data])
    # Explicit, specific owner, specific time. Do not assign role or time labels to ambiguous cases.
    bits=torch.stack([y!=3,y!=1,y==2],1).float()
    weights=torch.stack([torch.ones_like(y),y!=3,y!=3],1).float()
    torch.set_num_threads(2)
    result=[]
    for seed in range(5):
        torch.manual_seed(7151+seed)
        m=Factors()
        opt=torch.optim.AdamW(m.parameters(),lr=.004)
        for epoch in range(18):
            for idx in torch.randperm(len(x)).split(64):
                z=m(x[idx],mask[idx])
                bits_loss=F.binary_cross_entropy_with_logits(z[:,4:],bits[idx]*.96+.02,reduction='none')
                loss=F.cross_entropy(z[:,:4],y[idx],label_smoothing=.04)+(bits_loss*weights[idx]).mean()
                opt.zero_grad()
                loss.backward()
                opt.step()
        result.append(m.state_dict())
    torch.save(result,ROOT/'axes.pt')
    print(len(data),'records')

@torch.inference_mode()
def proposals(vectors):
    x,mask=encode(vectors)
    scores=[]
    for state in torch.load(ROOT/'axes.pt',weights_only=True,map_location='cpu'):
        m=Factors()
        m.load_state_dict(state)
        scores.append(m.eval()(x,mask))
    z=torch.stack(scores).mean(0)
    choice=z[:,:4].argmax(1)
    bits=z[:,4:].sigmoid()
    options={'direct':[], 'crosscheck':[]}
    for k,(clear,owner,timed) in zip(choice,bits):
        other='clarify' if clear<=.5 or (timed>.5 and owner<=.5) else 'timed' if timed>.5 else 'personal' if owner>.5 else 'shared'
        options['direct'].append(LABEL[k])
        options['crosscheck'].append(other if other==LABEL[k] else 'clarify')
    return options

if __name__=='__main__':train()

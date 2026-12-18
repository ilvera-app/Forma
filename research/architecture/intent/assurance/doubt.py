"""Learn when the criterion itself is unsettled. Never expand the scope of a request."""
from features import *
import scopes,random
def training_rows():
    domains=['runner','designer','photographer','engineer','writer','builder','editor','team member']
    topics=['invitation','expense','chart','invitation card','passport','appointment','report','review']
    undecided=[
       'I have not chosen whether a different @ is acceptable.',
       'It is unclear if the # has to be mine.',
       'We have yet to settle what counts as a successful #.',
       'I cannot tell whether we should allow a # from a second @.',
       'I do not know which @ we need to accept.',
       'We are still discussing whether someone else can provide the #.',
       'I need to make up my mind about whether any @ would do.',
       'There is a debate about whether the time on the # matters.',
       'I have not figured out whose # should qualify.',
       'Have we decided if all accounts should be included?',
       'Is it supposed to be my own #, or can it belong to another @?',
       'I am unsure whether to insist on a match to the second.',
       'Will a # from somebody else count?',
       'Would it work if another @ made the #?',
       'I am trying to decide between only my # and a # from anybody.',
       'We do not know the policy on accepting other people’s work.',
       'Should I look only for a # in my name?',
       'There is no agreement on whether I must be the @.',
       'It has not been determined which @ is eligible.',
       'Not sure if any account is okay.',
       'I need advice on who is eligible to submit the #.',
       'I have not resolved the question of whether an outside @ is allowed.',
       'Which one of us should be credited for the #?',
       'We have no decision yet on the exact time requirement.',
       'I wonder if a # by another @ would be acceptable.',
       'I cannot say if we should include #s under other accounts.',
       'We have not settled whether I need to be the @.',
       'Do we need to verify who made this #?']
    settled=[
       'I am not sure whether a different @ submitted it. Did anyone?',
       'I do not know whether I submitted this #. Did I?',
       'We do not know if the # was made by me.',
       'I cannot tell if this is my #. Can you?',
       'I am unsure whether I got the time exactly right. Check my #.',
       'I have not figured out if anyone has done this. All @s are acceptable.',
       'We have chosen to include #s from other people.',
       'I have decided that any @ is acceptable.',
       'I do not care whether a different @ made the #.',
       'Would you check for a # by anyone?',
       'A # from somebody else would qualify.',
       'It would work if another @ made the #.',
       'My # or a # from anybody, either one is fine.',
       'We do not need to verify who submitted it.',
       'The # is supposed to be mine. Is it?',
       'Anyone is eligible, including a different @.',
       'I want to know whether I am the @ who did it.',
       'I have not found the # I made. Can you check for it?',
       'Would you check whether my # has the correct timestamp?',
       'Can you tell if a # from any of us is there?',
       'Check if anybody else or I submitted the #. All count.',
       'What I have decided is that my own # is required.',
       'Whether or not the @ was me, the # will count.',
       'It does not matter to me which @ made it.',
       'The policy allows a # signed by any @.',
       'Does this # have my name against it?',
       'I am not certain if the # is in my account. Is it there?',
       'I still need to know whether somebody submitted one. All users count.']
    r=random.Random(286)
    rows=[]
    for j in range(len(topics)):
        for y,templates in enumerate((settled,undecided)):
            for s in templates:
                text=s.replace('@',domains[j]).replace('#',topics[j])
                rows.append((y,text))
                rows.append((y,r.choice(['For this job, ','As for the audit, ','One more question. ','Please consider this. '])+text))
    # Add clear questions as hard negatives, with no evaluation prompts.
    rows.extend((0,s) for _,s in r.sample([x for x in scopes.examples() if x[0]!='clarify'],300))
    return list(dict.fromkeys(rows))

class Doubt(nn.Module):
    def __init__(self):
        super().__init__()
        self.proj=nn.Sequential(nn.Dropout(.18),nn.Linear(384,48),nn.GELU(),nn.Dropout(.22))
        self.output=nn.Linear(48,2)
    def forward(self,x,valid):
        v=self.output(self.proj(x[:,:,384:]*17))
        att=v[:,:,0].masked_fill(~valid,-1e5).softmax(1)
        return (att*v[:,:,1]).sum(1)
def train():
    rows=training_rows()
    print(len(rows),flush=True)
    tokens=[words(s) for _,s in rows]
    assert len({tuple(t) for t in tokens})==len({(tuple(t),r[0]) for t,r in zip(tokens,rows)})
    x,mask=batch(embed(tokens))
    y=torch.tensor([k for k,s in rows]).float()
    weights=[]
    for seed in range(3):
        torch.manual_seed(430+seed)
        m=Doubt()
        opt=torch.optim.AdamW(m.parameters(),lr=.004)
        for epoch in range(14):
            for ix in torch.randperm(len(y)).split(96):
                loss=F.binary_cross_entropy_with_logits(m(x[ix],mask[ix]),y[ix]*.96+.02)
                opt.zero_grad()
                loss.backward()
                opt.step()
        weights.append(m.state_dict())
    torch.save(weights,D/'doubt.pt')
def load_doubt():
    models=[]
    for weights in torch.load(D/'doubt.pt',weights_only=True,map_location='cpu'):
        m=Doubt()
        m.load_state_dict(weights)
        models.append(m.eval())
    return models
@torch.inference_mode()
def uncertainty(models,vec):
    x,mask=batch(vec)
    return torch.stack([model(x,mask) for model in models]).mean(0).sigmoid().tolist()
if __name__=='__main__':train()

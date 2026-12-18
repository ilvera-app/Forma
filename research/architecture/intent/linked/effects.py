"""Candidate language interface. A shared event can have different signs on different items."""
from forecast import *
from constraints import ACTIONS
from features import unmark, tensorize
import json

# Supplied slots come from the old interface. No lexical lookup of actions.
ALIASES = ('alpha','beta','gamma')


def canonical(names,tokens):
    names = [name.casefold() for name in names]
    if len(set(names)) != len(names) or len(names)>len(ALIASES) or any(words(x)!=[x] for x in names):
        raise ValueError('unsupported name context')
    assigned = {}
    return [assigned.setdefault(w, ALIASES[len(assigned)] if w not in assigned else assigned[w])
            if w in names else w for w in tokens]


class Effects(nn.Module):
    def __init__(self):
        super().__init__()
        self.stem = nn.Sequential(nn.Dropout(.16),nn.Linear(384,64),nn.GELU())
        self.action = nn.Linear(64,len(ACTIONS)+1)
        self.roles = nn.Linear(9,24)
        self.reduce = nn.Linear(88,64)
        self.context = nn.ModuleList(nn.Conv1d(64,64,5,padding=2) for _ in range(3))
        self.polarity = nn.Linear(64,3)

    def forward(self, vectors, features):
        h = self.stem(vectors.float()*19.6)
        act = self.action(h)
        mask = features[:,:,1,None]
        state = self.reduce(torch.cat([h,self.roles(features)],2))*mask
        for layer in self.context:
            state = (state + F.gelu(layer(state.transpose(1,2)).transpose(1,2))) * mask
        return act, self.polarity(state)


def restore():
    net = Effects()
    net.load_state_dict(torch.load(D/'effects.pt',map_location='cpu',weights_only=True))
    return net.eval()


@torch.inference_mode()
def interpret(net,encoder,names,focus,text):
    if not names or not 0<=focus<len(names):
        raise ValueError('invalid focus')
    sequence=words(text)
    normalized=canonical(names,sequence)
    vec=encoder.embed([normalized])
    raw,f,owner,_=tensorize([(names,focus,text,None)],vec,1)
    act,roles=net(raw[owner],f)
    assert act.argmax(2).eq(act[0].argmax(1)).all()
    result=set()
    witnesses=[]
    for i,a in enumerate(act[0].argmax(1).tolist()):
        if a==0:
            continue
        signs=roles[:,i].argmax(1).tolist()
        witnesses.append(dict(operation=ACTIONS[a-1],source=i,targets=signs))
        for j,s in enumerate(signs):
            if s:
                result.add(str(j)+('!' if s==2 else '')+ACTIONS[a-1])
    conflicts=sorted(x for x in result if '!' in x and x.replace('!','') in result)
    return dict(proposal=sorted(result),conflicts=conflicts,events=witnesses,permission=None)

"""One advisory query, given task context but no evaluation data."""
from features import *
from train_scope import Explicit
from train_veto import Restriction,ACTIONS,arrays
if '--compact' not in sys.argv:raise RuntimeError('use --compact')
import live

def load_models():
    system=live.prepare()
    heads=[]
    for state in torch.load(D/'scope.pt',map_location='cpu',weights_only=True):
        m=Explicit()
        m.load_state_dict(state)
        heads.append(m.eval())
    veto=Restriction()
    veto.load_state_dict(torch.load(D/'veto.pt',map_location='cpu',weights_only=True))
    return system,heads,veto.eval()

class Shared:
    def __init__(self,encoded):self.encoded=encoded
    def embed(self,_):return self.encoded

@torch.inference_mode()
def query(bundle,turn):
    system,heads,veto=bundle
    names,focus,text=turn
    tokens=words(text)
    if not tokens:raise ValueError('empty request')
    if names and (len(names)!=len({s.casefold() for s in names}) or
                  not 0<=focus<len(names) or any(len(words(s))!=1 for s in names)):
        raise ValueError('ambiguous item context')
    vec=system[0].embed([tokens])
    base=live.query((Shared(vec),*system[1:]),turn)
    if not names:
        x,mask=batch(vec)
        logits=torch.stack([h(x,mask)[0] for h in heads])
        summary=logits.mean(0)
        direct=LABEL[int(summary[:4].argmax())]
        explicit=float(summary[4].sigmoid())
        # One-asymmetric-decision policy. Ask when evidence for a settled scope is weak.
        guarded=direct if explicit>=.75 and float(summary[:4].softmax(0).max())>=.60 else 'clarify'
        return dict(previous=base['interpretations'][0],direct=direct,primary=guarded,
                    explicit=round(explicit,6),authority=None)
    x,features,owner,_=arrays([(names,focus,text,None)],vec)
    prob=veto(x[owner],features).softmax(-1)
    witnesses=[]
    for j in range(len(names)):
        for t,code in enumerate(prob[j].argmax(1).tolist()):
            if code:
                witnesses.append(dict(edge=str(j)+'!'+ACTIONS[code-1],token=t,
                                      score=round(float(prob[j,t,code]),6)))
    new={z['edge'] for z in witnesses}
    earlier=set(base['interpretations'])
    direct={str(z['entity'])+'!'+z['action'] for z in base['details']['events']
            if z['kind']=='direct' and z['sign']==2}
    combined=earlier|new
    conflicts=sorted(s for s in combined if '!' in s and s.replace('!','') in combined)
    return dict(previous=sorted(earlier),naive=sorted(earlier|direct),independent=sorted(new),
                primary=sorted(combined),direct_witnesses=sorted(direct),evidence=witnesses,
                conflicts=conflicts,withheld=sorted(s.replace('!','') for s in conflicts),
                open=base['questions'],authority=None)

"""Advisory path. No access to test prompts, labels, or native grades."""
from forecast import *
from effects import interpret,restore,unmark
from revision import load_models, Verifier, propose, agreement, query
from doubt import load_doubt, uncertainty
from scope_ledger import restriction_review


def combine(prior,pre_veto,views):
    # A joint prediction of no support blocks a link. To reopen an
    # abstention, require agreement across data and another readout.
    joint=views['joint']
    winner=int(joint.argmax())
    if not winner:
        return 0
    if prior:
        return prior
    if (decide(joint)==winner==decide(views['joint-original'])
            and (winner==pre_veto or winner==decide(views['individual']))):
        return winner
    return 0


class Once:
    def __init__(self, encoder, turn):
        self.tokens = words(turn)
        self.value = encoder.embed([self.tokens])

    def embed(self, seq):
        assert seq==[self.tokens]
        return self.value


class Reader:
    def __init__(self):
        self.bundle=load_models()
        self.verify=Verifier()
        self.verify.load_state_dict(torch.load(I/'assurance/confirm.pt',map_location='cpu',weights_only=True))
        self.verify.eval()
        self.doubt=load_doubt()
        self.effects=restore()
        self.encoder=self.bundle[0][0]
        self.models=load(D/'forecasts.pt')

    def encoded(self,text):
        s=self.bundle
        v=Once(self.encoder,text)
        return ((v,*s[0][1:]),*s[1:]),v.value

    @torch.inference_mode()
    def receipts(self,text):
        shared,vec=self.encoded(text)
        direct=query(shared,(None,None,text))
        prior=agreement(direct)
        code=int(LINKS[LABELS.index(prior)])
        doubt=uncertainty(self.doubt,vec)[0]
        previous=0 if doubt>=.25 else code
        views={k:v[0] for k,v in predict(self.models,vec).items()}
        outputs={k:decide(p) for k,p in views.items()}
        outputs.update(previous=previous,paired=combine(previous,code,views))
        return dict(codes=outputs,prob={k:p.tolist() for k,p in views.items()},permission=None)

    @torch.inference_mode()
    def signed(self,names,focus,text):
        shared,_=self.encoded(text)
        original=restriction_review(propose(shared,self.verify,(names,focus,text)))
        new=interpret(self.effects,self.encoder,names,focus,text)
        old,newset=map(set,(original['proposal'],new['proposal']))
        disagreement=sorted(old ^ newset)
        possible=old|newset
        open_issues = original['unresolved']+new['conflicts']+disagreement
        return dict(previous=original,candidate=new,disagreement=disagreement,
                    possible=sorted(possible),review=bool(open_issues),permission=None)

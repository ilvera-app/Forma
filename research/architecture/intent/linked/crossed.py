"""Revised response training. Vary the status of the same hypothetical outcome."""
from forecast import *
from lessons import lessons
import random,json,hashlib


def cross():
    r=random.Random(65246)
    pick=r.choice
    for _ in range(260):
        job=p(r)
        peer=pick(['a contractor','someone else','a coworker','a different account','a volunteer',
                   'another user','a colleague','a team member','a guest','another employee'])
        noun=pick(['ticket','document','form','reservation','order','request','post','notice'])
        stem=pick(['A '+noun+' from '+peer,'A '+noun+' by '+peer,'An entry under the name of '+peer,
                   'Attribution to '+peer,'Work done by '+peer,'Using the '+noun+' from '+peer])
        for k,options in enumerate([
            [' is unacceptable.',' would be no use.',' is not enough for me.',' is no good here.',
             " won't do.",' is out of the question.',' cannot be accepted.',' does not count.'],
            [' is okay by me.',' is good enough.',' will count too.',' is acceptable to us.',
             ' is sufficient.',' works just as well as mine.',' is fine too.',' would also qualify.'],
            [' might work. What do you think?', ' is still under consideration.',
             ' could count, but we have yet to make up our minds.',' is up for debate.']]):
            yield ('personal','shared','clarify')[k],stem+pick(options)
        base=pick(['I want my '+noun,'Locate the '+noun+' I made','I need it credited to me',
                   "I'm checking for my entry",'Look for the work I did','Verify the one submitted by me'])
        yield 'personal',base+pick([', regardless of the hour.',', at any time.',', whatever the date.',
            ', even if the date differs.',', no matter when.',', even if it is late.',
            '. The timestamp can be different.','. Disregard the date and time.',
            '. I do not care about the timestamp.','. A different time is acceptable.'])
        yield 'timed',base+pick([' at the time I gave you.',', to the exact second.',
            '. Timing must be precise.','. The date and time must match as well.',
            '. It must be on the dot.','. It cannot be even one second off.',
            '. The clock reading must also agree.',' at that very instant.'])
        yield 'shared',pick(['It need not be my ','It needn’t be my ','I don’t require my own ',
                              "I don't insist on my own "])+noun+'.'
        stem=pick(['Did anyone','Did somebody','Did any of them','Did one of us','Did any of us',
                   'Did a member of the team','Could anybody','Has anyone ever'])
        yield 'shared',stem+' '+job+'?'
        yield 'personal',pick(['Can we confirm I was the one to ','Did I personally ',
                        'Are you sure I was the person to ','Was I the one to '])+job+'?'
        yield 'clarify',pick(['What happened after I asked someone to ','Did we get around to ',
             'Whose responsibility was it to ','Was it ever possible to ','Who was supposed to '])+job+'?'
        yield 'timed',pick(['Was I the person to ','Did I ','Did I personally '])+job+pick([
            ' at the exact time on the form?', ' at that very second?',
            ' at the specified time?', ' exactly then?', ' at the moment indicated?'])


def p(r):
    return r.choice(['deliver the parcel','publish this','sign off on the order','submit a proposal',
                     'post the response','write the article','save the record','file the report',
                     'complete the form','update the schedule','record the sale','log the refund'])


def fit():
    assert __debug__
    _,base=lessons()
    assert [list(x) for x in base]==json.loads((D/'training.json').read_text())
    rows=list(dict.fromkeys(base+list(cross())))
    keys={}
    for k,t in rows:
        toks=tuple(words(t))
        assert toks not in keys or keys[toks]==k
        keys[toks]=k
    (D/'cross-training.json').write_text(json.dumps(rows,indent=1))
    fingerprint,vec=torch.load(D/'lessons.cache',weights_only=True)
    assert fingerprint==hashlib.sha256((D/'training.json').read_bytes()+(I/'assurance/features.py').read_bytes()).hexdigest()
    print(len(base),len(rows),flush=True)
    vec.extend(minibatch(Encoder(),[words(t) for _,t in rows[len(base):]]))
    x,mask=batch(vec)
    y=torch.tensor([LABELS.index(k) for k,_ in rows])
    # Agreement on a changed field is informative only relative to the unchanged record.
    # Comparisons share the latent law. No role name is an input feature.
    relation=(BITS[:,1:]!=BITS[:,:1]).long()
    models=[]
    for seed in range(3):
        torch.manual_seed(98437+seed)
        m=Forecast('joint')
        opt=torch.optim.AdamW(m.parameters(),lr=.0026)
        for epoch in range(10):
            if epoch==8:opt.param_groups[0]['lr']=.0006
            for ix in torch.randperm(len(x)).split(128):
                width=int(mask[ix].sum(1).max())
                logits=m(x[ix,:width],mask[ix,:width])
                match=(relation[LINKS[y[ix]]][:,None,:]==relation[None,:,:])
                logp=logits.log_softmax(1)[:,:,None]
                effect=torch.logsumexp(logp.masked_fill(~match,-torch.inf),dim=1)
                loss=m.loss(logits,y[ix])-.45*effect.mean()
                opt.zero_grad()
                loss.backward()
                torch.nn.utils.clip_grad_norm_(m.parameters(),3)
                opt.step()
        models.append(m.state_dict())
        print('cross',seed,float(loss.detach()),flush=True)
    torch.save({'joint-cross':models},D/'cross.pt')


if __name__=='__main__':fit()

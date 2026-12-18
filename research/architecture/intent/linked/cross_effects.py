"""Rehearse the same operation as report, request or prohibition. Warm-start on training data."""
from train_effects import *
from effects import restore


def expanded():
    r=random.Random(9955)
    pick=r.choice
    for i in range(1250):
        names=r.sample('Redwood Walnut Sycamore Hawthorn Poplar Fernwood'.split(),3)
        f=r.randrange(3)
        a,b,c=r.sample(range(3),3)
        x,y,z=(names[j] for j in (a,b,c))
        k,other=r.sample(ACTIONS,2)
        templates={**VERBS,
          'speed':VERBS['speed']+['how <fast> is %','how <quickly> does % load','compare the <speed> of %'],
          'design':VERBS['design']+['inspect the <typography> of %','what do you think about the <layout> on %'],
          'test':VERBS['test']+['run the <checks> on %','check % for <regressions>','run the <suite> on %'],
          'backup':VERBS['backup']+['save a <copy> of %','make a spare <copy> of %','take % into <storage>'],
          'install':VERBS['install']+['<set> up %']}
        phrase=pick(templates[k])
        if i%4==0:
            s=phrase.replace('%',pick(['neither '+x+' nor '+y,x+' or '+y]))
            if 'neither' not in s:s=pick(['never ','nobody may ','do not '])+s
            yield names,f,s,[(k,{a:2,b:2})]
            yield names,f,phrase.replace('%',x+' and '+y),[(k,{a:1,b:1})]
        elif i%4==1:
            s=phrase.replace('%',x)
            sep=pick(['. ', ', then ', ' and ', ' but '])
            other_phrase=pick(VERBS[other]).replace('%',y)
            n=pick(['no one is allowed to ','nobody should ','never ','please do not '])
            yield names,f,n+s,[(k,{a:2})]
            yield names,f,s+sep+other_phrase,[(k,{a:1}),(other,{b:1})]
            yield names,f,s+sep+other_phrase+'. On '+z+' skip the first one.',[(k,{a:1,c:2}),(other,{b:1})]
            yield names,f,s+sep+other_phrase+'. On '+z+' skip the latter.',[(k,{a:1}),(other,{b:1,c:2})]
        elif i%4==2:
            who=pick([x,'this'])
            j=a if who==x else f
            no=pick(['leave % exactly as you <found> it','I want % left <unchanged>',
                     '% has to remain <unchanged>','% must stay <untouched>','just <inspect> %',
                     'no <writing> to %','leave % as it <is> today','keep % <intact>']).replace('%',who)
            yield names,f,no, [('edit',{j:2})]
            review=pick(['<read-only>','<inspection> only','no <changes> please'])
            task=pick(['run the <tests>','check for <bugs>','verify the <suite>'])
            yield names,f,task+'. '+review, [('test',{f:1}),('edit',{f:2})]
            yield names,f,review+'. '+task, [('edit',{f:2}),('test',{f:1})]
            yield names,f,'perform a <design> review. '+task+'. '+review, [('design',{f:1}),('test',{f:1}),('edit',{f:2})]
        else:
            s=phrase.replace('%',x)
            yield names,f,pick(['would you ','can you ','please ',''])+s,[(k,{a:1})]
            tail=pick(["don't do that on %",'not %','skip it for %','omit that on %']).replace('%',y)
            yield names,f,s+'. '+tail,[(k,{a:1,b:2})]
            yield names,f,pick(['I am quoting an old note. ','the old task was ','I once said ',
                                'last month they asked us to ','we already told them to '])+'"'+s.replace('<','').replace('>','')+'. '+tail+'"',[]
        if i%2==0:
            old=pick(['used to be read-only','was left alone yesterday','has already been restarted',
                      'was not changed last year','was translated earlier','was tested before lunch'])
            yield names,f,x+' '+old+'.',[]
        if i%3==0:
            yield names,f,pick(['I already tested ','Yesterday they translated ','I backed up ',
                                 'Thank you for rebooting '])+x+pick([' without editing ',' without changing ',' while leaving '])+y+' yesterday.',[]


def fit():
    assert __debug__
    original=list(lessons())
    extra=list(expanded())
    rows=original+extra
    (D/'cross-effects-training.json').write_text(json.dumps(rows,ensure_ascii=True))
    material=[canonical(names,unmark(t)[0]) for names,f,t,tags in rows]
    key,vec=torch.load(D/'events.cache',weights_only=True)
    assert key==hashlib.sha256(json.dumps(material[:len(original)]).encode()).hexdigest()
    print(len(original),len(extra),flush=True)
    vec.extend(minibatch(Encoder(),material[len(original):]))
    coded=[(names,f,text,[(k,0,[]) for k,_ in tags]) for names,f,text,tags in rows]
    x,features,owner,y=tensorize(coded,vec,1)
    task=torch.full((len(rows),y.shape[1]),-100,dtype=torch.long)
    start=0
    for i,(names,f,text,tags) in enumerate(rows):
        seq,positions=unmark(text)
        task[i,:len(seq)]=0
        for anchor,(action,bindings) in zip(positions,tags,strict=True):
            task[i,anchor]=ACTIONS.index(action)+1
            for j,s in bindings.items():y[start+j,anchor]=s
        start+=len(names)
    torch.manual_seed(5403)
    model=restore().train()
    opt=torch.optim.AdamW(model.parameters(),lr=.0009)
    old_ix=torch.where(owner<len(original))[0]
    new_ix=torch.where(owner>=len(original))[0]
    for epoch in range(5):
        if epoch==4:opt.param_groups[0]['lr']=.0003
        both=torch.cat([new_ix,old_ix[torch.randperm(len(old_ix))[:len(new_ix)]]])
        for ix in both[torch.randperm(len(both))].split(192):
            w=int(features[ix,:,1].sum(1).max())
            j=owner[ix]
            truth=task[j,:w]
            gold=y[ix,:w]
            act,sign=model(x[j,:w],features[ix,:w])
            op=F.cross_entropy(act.transpose(1,2),truth,weight=torch.tensor([1.]+[3.]*len(ACTIONS)))
            direction=F.cross_entropy(sign.transpose(1,2),gold,reduction='none')
            loss=op+(direction*(truth.gt(0).float()*5+1)).sum()/gold.ne(-100).sum()
            opt.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(),2)
            opt.step()
        print('cross effects',epoch,float(loss.detach()),flush=True)
    torch.save(model.state_dict(),D/'cross-effects.pt')

if __name__=='__main__':fit()

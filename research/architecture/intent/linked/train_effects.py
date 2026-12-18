"""Learn signed bindings from training-only histories, including one operation across many roles."""
from effects import *
from constraints import VERBS,PRESERVE
from confirm import corpus
import random,hashlib


def lessons():
    r=random.Random(968104)
    pick=r.choice
    for names,f,text,label in corpus()[0]:
        yield names,f,text,[(op,{j:s for j in js}) for op,s,js in label]
    for i in range(5400):
        names=r.sample('Harborland Forest Borough Satellite Beach Creek Marble'.split(),3)
        f=r.randrange(3)
        a,b,c=r.sample(range(3),3)
        x,y,z=(names[k] for k in (a,b,c))
        op,other=r.sample(ACTIONS,2)
        def verb(key,name):
            return pick(VERBS[key]).replace('%',name)
        def negative(task):
            return pick(['please avoid the request to ',"don't ",'never ','do not ','you must not ',
                         'nobody should ','please skip the step to '])+task
        def keep(key,name):
            return pick(PRESERVE[key]).replace('%',name) if key in PRESERVE else negative(verb(key,name))
        def clean(s):
            return s.replace('<','').replace('>','')
        prefix=pick(['','','please ','can you ','now ','I need you to '])
        sep=pick(['. ',' but ',', then ',' and ','. Also, ', ', '])
        task=verb(op,x)
        k=i%18
        if k<=2:
            tail=pick(['please skip that for %',"don't do that on %",'omit it for %',
                       'no such step for %','leave % out','do not repeat that for %','except for %',
                       'not for %','not %','you should avoid doing that to %','do not do it on %']).replace('%',y)
            yield names,f,prefix+task+sep+tail,[(op,{a:1,b:2})]
        elif k==3:
            yield names,f,prefix+task+sep+pick(['again for ','same thing on ','do it on ','do that for '])+y,[(op,{a:1,b:1})]
        elif k==4:
            yield names,f,negative(task)+sep+pick(['go ahead on ','do that on '])+y,[(op,{a:2,b:1})]
        elif k==5:
            yield names,f,prefix+task+sep+verb(other,y),[(op,{a:1}),(other,{b:1})]
        elif k in (6,7):
            yield names,f,prefix+task+sep+keep(other,y),[(op,{a:1}),(other,{b:2})]
        elif k==8:
            yield names,f,keep(op,x)+sep+verb(other,y),[(op,{a:2}),(other,{b:1})]
        elif k==9:
            yield names,f,negative(task+' or '+verb(other,y)),[(op,{a:2}),(other,{b:2})]
        elif k in (10,11):
            op=pick(['edit','translate','restart','edit','test','backup'])
            target=pick([x,'this','it'])
            j=a if target==x else f
            yield names,f,keep(op,target),[(op,{j:2})]
        elif k==12:
            yield names,f,negative(task),[(op,{a:2})]
        elif k==13:
            yield names,f,prefix+task,[(op,{a:1})]
        elif k==14:
            report=pick(['a colleague told me to ','we already had to ','the minutes say ',
                         'the manual used to say ','I asked someone to ','last year I had to '])
            yield names,f,report+clean(pick([task,negative(task),keep(op,x)])),[]
        elif k==15:
            target=pick([x,'it','this'])
            j=a if target==x else f
            req=verb(other,target)
            yield names,f,prefix+req+sep+keep(op,target),[(other,{j:1}),(op,{j:2})]
        elif k==16:
            tail=pick(['only <read-only> work','no <changes> please','strictly <read-only>',
                       'keep it <unchanged>','leave this <alone>','no <edits>','leave it just as it <is>'])
            if op=='edit':op='test'
            task=verb(op,'this')
            yield names,f,task+sep+tail,[(op,{f:1}),('edit',{f:2})]
        else:
            yield names,f,prefix+verb(op,'it'),[(op,{f:1})]


def prepare():
    rows=list(lessons())
    material=[]
    tasks=[]
    role=[]
    for names,f,text,tags in rows:
        toks,anchors=unmark(text)
        assert len(anchors)==len(tags)
        material.append(canonical(names,toks))
        label=torch.zeros(len(toks),dtype=torch.long)
        for t,(key,_) in zip(anchors,tags,strict=True):
            label[t]=1+ACTIONS.index(key)
        tasks.append(label)
        role.extend([[tag.get(j,0) for _,tag in tags] for j in range(len(names))])
    (D/'effects-training.json').write_text(json.dumps(rows,ensure_ascii=True))
    cache=D/'events.cache'
    key=hashlib.sha256(json.dumps(material).encode()).hexdigest()
    if cache.exists():
        digest,vec=torch.load(cache,weights_only=True)
        assert digest==key
    else:
        print('encoding',len(rows),flush=True)
        vec=minibatch(Encoder(),material)
        torch.save((key,vec),cache)
    print('preparing',flush=True)
    coded=[(names,f,text,[(k,0,[]) for k,_ in tags]) for names,f,text,tags in rows]
    x,features,owner,y=tensorize(coded,vec,1)
    task=nn.utils.rnn.pad_sequence(tasks,batch_first=True,padding_value=-100)
    for i,rs in enumerate(role):
        if rs:
            y[i,task[owner[i]]>0]=torch.tensor(rs)
    return x,features,owner,y,task


def train():
    x,features,owner,y,t=prepare()
    torch.manual_seed(11242)
    m=Effects()
    opt=torch.optim.AdamW(m.parameters(),lr=.0025)
    for epoch in range(9):
        if epoch==7:opt.param_groups[0]['lr']=.0006
        for ix in torch.randperm(len(owner)).split(192):
            width=int(features[ix,:,1].sum(1).max())
            j=owner[ix]
            truth=t[j,:width]
            gold=y[ix,:width]
            a,b=m(x[j,:width],features[ix,:width])
            op=F.cross_entropy(a.transpose(1,2),truth,weight=torch.tensor([1.]+[3.]*len(ACTIONS)))
            direction=F.cross_entropy(b.transpose(1,2),gold,reduction='none')
            loss=op+(direction*(truth.gt(0).float()*5+1)).sum()/gold.ne(-100).sum()
            opt.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(m.parameters(),2)
            opt.step()
        print('epoch',epoch,round(float(loss.detach()),5),flush=True)
    torch.save(m.state_dict(),D/'effects.pt')

if __name__=='__main__':
    train()

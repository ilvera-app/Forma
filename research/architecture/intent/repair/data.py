from pathlib import Path
import sys,random,re,hashlib,json
from collections import Counter
ROOT=Path(__file__).resolve().parent
R=ROOT.parent/'relations'
sys.path.insert(0,str(R))
from relations import Encoder,unmark,words,lexicon,torch,cache

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def regressions():
    data=[]
    for f,items in [('trial','Willow Copper Flint'),('transfer','Raven Lily Echo'),('mask','Pine Elm')]:
        for line in (R/(f+'.txt')).read_text().splitlines():
            group,j,gold,text=line.split('|')
            data.append((items.split()[:3 if group=='three' else 2],int(j),text,gold.split()))
    for name,task,q0,q1,*_ in json.loads((ROOT.parent/'check/situations.json').read_text()):
        data.extend([([name],0,q0,[]),([name],0,q1,[f'0{task}'])])
    return data

def paired():
    r=random.Random(3107)
    pick=r.choice
    pos=[x for x in lexicon() if x[1]=='+']
    history=['the previous operator had to %','my colleague wanted to %','we used to %','earlier I decided to %',
             'our job was to %','the spec said "%"','they tried to % yesterday','I was asked to % back then',
             'I heard somebody say "%"','the plan last month was to %','thanks for helping us to %',
             'someone else will %','no action needed from you. the message was "%"','I already arranged to %',
             'in that example they %','the old checklist included "%"','a client once wanted us to %']
    for i in range(2000):
        names=r.sample('Oak Lotus Mist Reed Acorn Stone Grove Ridge Summit Dune'.split(),pick([1,2,2,3]))
        focus=r.randrange(len(names))
        task,_,phrases=pick(pos)
        targets=[focus]
        named=i%2==0
        if named:targets=r.sample(range(len(names)),pick([1,1,1,len(names)]))
        who=' and '.join(names[t] for t in targets)
        if len(targets)==3 and r.random()<.7:who=who.replace(' and ',', ',1)
        p=pick(phrases)
        if named:
            if ' it' in p and r.random()<.8:p=p.replace(' it',' '+who)
            else:p+=pick([' for ',' on ',' in '])+who
        sign=1
        if r.random()<.27:
            sign=2
            p=pick(["don't ",'do not ','never ','please skip the request to ','no need to '])+p
        req=pick(['%','please %','% now','would you %?','could you %','I want you to %','% please','can you % for us?']).replace('%',p)
        old=pick(history).replace('%',re.sub('[<>]','',p))
        yield names,focus,old,[]
        if named:
            topic=pick(['performance','unit tests','build','typography','implementation','documentation','speed','appearance','compiler','layout','design','changes','code','tests','patch','runtime'])
            for prompt in r.sample(['I liked the % of @','our last meeting covered the % of @',
                'the % of @ used to be a concern','they have already checked the % of @',
                'the team is responsible for the % of @','that discussion about the % of @ was months ago',
                'according to the report the % of @ is fine','the % of @ came up in the notes',
                'did you know the % of @ was reviewed yesterday?','we handled the % of @ before release'],2):
                yield names,focus,prompt.replace('%',topic).replace('@',who),[]
        yield names,focus,req,[(task,sign,targets)]
        if i%2==0:
            alt,_,opts=pick([z for z in pos if z[0]!=task])
            text=pick(opts)
            j=r.randrange(len(names))
            if j!=focus or r.random()<.5:text+=' for '+names[j]
            yield names,focus,old+pick(['. now please ','. ','. instead ','. could you ',' but I want you to '])+text,[(alt,1,[j])]
    # Keep prohibitions and multiple scopes frequent.
    for _ in range(800):
        names=r.sample('Oak Lotus Mist Reed Acorn Stone Grove Ridge Summit Dune'.split(),2)
        focus=r.randrange(2)
        task,_,opts=pick(pos)
        a,b=r.sample([0,1],2)
        x=pick(opts).replace(' it','')+' '+names[a]
        y=pick(opts).replace(' it','')+' '+names[b]
        neg=pick(["don't ",'do not ','never '])
        left,right=(x,neg+y) if r.random()<.5 else (neg+y,x)
        labels=[(task,1,[a]),(task,2,[b])]
        if left!=x:labels.reverse()
        yield names,focus,left+pick([' but ','. ',', ',' and '])+right,labels

def prepare():
    source=list(paired())
    base,vec=cache()
    exclude={tuple(words(s)) for _,_,s,_ in regressions()}
    # Exclude exact overlap without using challenge targets.
    exclude.update(tuple(words(s.split('|')[-1])) for s in (ROOT/'challenge.txt').read_text().splitlines())
    def clean(ex):return tuple(unmark(ex[2])[0]) not in exclude
    samples=[ex for ex in source if clean(ex)]
    old=[i for i,x in enumerate(base) if clean(x)]
    print('removed',len(source)-len(samples),len(base)-len(old),flush=True)
    stats=Counter()
    for names,j,text,tags in samples+[base[i] for i in old]:
        tokens,at=unmark(text)
        assert len(at)==len(tags)
        stats[int(bool(set(tokens)&{n.lower() for n in names})),int(bool(tags))]+=1
    print(stats,flush=True)
    for n in [0,1]:
        assert min(stats[n,k] for k in [0,1])>=.2*sum(stats[n,k] for k in [0,1])
    enc=Encoder()
    vectors=enc.embed([unmark(x[2])[0] for x in samples])
    torch.save((samples,vectors,old,digest(ROOT/'data.py')),ROOT/'vectors.tmp')

if __name__=='__main__':prepare()

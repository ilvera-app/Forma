"""Training-only intervention. No changes to the inference model."""
from data import variants,generate,WIDTHS
import random

def mixed():
    rng=random.Random(84041)
    names=['Quartz','Maple']
    for n,item in enumerate(generate(12500,4041)):
        if n%2==0:
            yield item
            continue
        _,focus,_,before,_=item
        after=[r[:] for r in before]
        slots=rng.sample([(i,k) for i in range(2) for k in range(5)],rng.choice([1,1,2,2,3]))
        clauses=[]
        if rng.random()<.22:
            phrase=rng.choice(rng.choice(list(variants.values())))
            clauses.append(rng.choice(['my friend said','someone wrote','the example reads','the log shows','the user said'])+
                           ' "'+phrase+'" '+rng.choice(['','only a comment','yesterday']))
            if rng.random()<.35:slots=[]
        for i,k in slots:
            v=rng.choice([1,2,3,4,0,-1] if k==0 else [1,2,1,2,0])
            if rng.random()<.28 and k!=0:
                base=rng.choice(['test it','run the tests','check for bugs'] if k==1 else
                    ['benchmark it','check performance','measure speed'] if k==2 else
                    ['review the layout','look at the design','inspect the visuals'] if k==3 else
                    ['edit it','change it','rewrite the code','modify it','apply changes','patch it'])
                phrase=(rng.choice(["don't ","please don't ",'do not ','never ','you must not '])+base) if v==2 else base
                if v==0:v=1
            else:phrase=rng.choice(variants[k,v])
            phrase=phrase.replace('do not',"don't") if rng.random()<.5 else phrase
            if i!=focus or rng.random()<.62:
                target=names[i]
                if ' it' in phrase and rng.random()<.5:
                    phrase=phrase.replace(' it',' '+target,1)
                else:
                    phrase=rng.choice(['@ , %','for @ %','on @ , %','% on @','% for @','@ : %','% in @']).replace('@',target).replace('%',phrase)
            after[i][k]=(before[i][k] or 4) if v==-1 else v
            if rng.random()<.35:phrase=rng.choice(['can you ','please ','could you ','just ','then ','first '])+phrase
            clauses.append(phrase)
        text=clauses[0]+''.join(rng.choice([' . ',' and ',' , ',' but ',' then ',' ; '])+c for c in clauses[1:])
        if rng.random()<.5:text+=rng.choice([' .',' ?',' please',' now'])
        yield names,focus,text,before,after

if __name__=='__main__':
    from model import train,torch
    net,vocab=train(list(mixed()))
    torch.save(dict(state=net.state_dict(),vocab=vocab),'net2.pt')

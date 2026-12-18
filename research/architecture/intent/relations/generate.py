"""Training-only renderer with token-level supervision. Angle brackets never reach inference."""
import random,re
from pathlib import Path
D=Path(__file__).parent
ACTIONS=['test','speed','design','edit','docs','build']
def lexicon():
    rows=[]
    for line in (D/'lexicon.txt').read_text().splitlines():
        task,sign,*phrases=line.split('|')
        rows.append((task,sign,phrases))
    return rows

def training(n=6400):
    r=random.Random(4407)
    pick=r.choice
    rows=lexicon()
    samples=[]
    for _ in range(n):
        names=r.sample('Atlas Cedar Beacon Canvas Notes Gallery Studio Widget Falcon Delta'.split(),r.choice([2,2,2,3]))
        focus=r.randrange(len(names))
        labels=[]
        chunks=[]
        reserved=set()
        count=pick([1,1,2,2,2,3])
        if r.random()<.14:
            reported=pick(pick(rows)[2]).replace('<','').replace('>','')
            chunks.append(pick(['the comment says ','someone wrote ','a reviewer said ','a teammate suggested ','the log reads '])+'"'+reported+'"')
            if r.random()<.45:count=0
        if r.random()<.05:
            count=0
            chunks.append(pick(['this is just background','no tasks today','hello','we finished yesterday','thanks for the explanation','I will decide later','here are the notes','that is interesting','this is a question for the team','all done']))
        for idx in range(count):
            if idx and r.random()<.28:
                targets=last
            elif r.random()<.18:
                targets=r.sample(range(len(names)),2)
            else:
                targets=[pick(range(len(names)))]
            last=targets
            available=[row for row in rows if all((t,row[0]) not in reserved for t in targets)]
            task,sign,options=pick(available)
            reserved.update((t,task) for t in targets)
            phrase=pick(options)
            if sign=='+' and r.random()<.32:
                sign='-'
                phrase=pick(['do not ',"don't ",'never ','avoid having to ','please skip the step to ','no need to ','you must not ','please do not ','I do not want you to ','without having to '])+phrase
            if r.random()<.35:
                phrase=pick(['please ','can you ','could you ','I need you to ','also ','just ','now ','instead ','first ','pls '])+phrase
            if len(targets)>1 or targets[0]!=focus or r.random()<.51:
                target=' and '.join(names[t] for t in targets)
                if ' it' in phrase and r.random()<.47:
                    phrase=phrase.replace(' it',' '+target,1)
                else:
                    phrase=pick(['for @ , %','@ : %','% on @','on @ %','% for @','% in @','@ needs %','regarding @ , %','@ , %']).replace('@',target).replace('%',phrase)
            chunks.append(phrase)
            labels.append((task,1 if sign=='+' else 2,targets))
        text=chunks[0]+''.join(pick([' and ',' but ',' then ',' , ',' ; ',' . ',' , also ',' while you '])+s for s in chunks[1:])
        if r.random()<.65:text+=pick(['.','?','!',' please'])
        samples.append((names,focus,text,labels))
    return samples

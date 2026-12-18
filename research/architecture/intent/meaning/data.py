"""Supervised simulator. Inference imports the numerical interface, never the phrases."""
import random
from pathlib import Path
from interface import WIDTHS

phrases={
 (0,1):'check if I committed it|was it saved by me|is this my commit|did I make this change|am I the author|was that mine|look for my own submission|was I the one who saved it|ignore the date and check my authorship|forget the time just check it was me|I only care if I made the patch|drop the timestamp requirement and check me',
 (0,2):'did anyone save this|any author counts|check for a commit from anyone|anybody on the team is fine|I do not care who saved it|ignore the author|no need to check my name|someone else can have committed it|the owner is irrelevant|any account works|do not limit it to me|it does not have to be mine',
 (0,3):'check my commit at the exact time|did I save it at that timestamp|my change must match the time too|was I the author at that second|verify both me and the date|was that mine at this moment|my own edit at precisely that time|check my identity and timestamp|did I commit it exactly then|match the time and my name',
 (0,4):'I am unsure whose save to use|unclear which author matters|I have not decided whose version counts|the owner is unknown|ask me whose commit',
 (0,0):'cancel the receipt check|stop looking for the commit|forget the save question|drop the authorship check',
 (0,-1):'did it save|did it land|is the change in|has this been saved|check whether it was committed|was that recorded|can you confirm the save|what about the commit|did it work|did the submission go through',
 (1,1):'run the tests|check for bugs|test it|run regression checks|try the test suite|test the change|check correctness|verify the tests pass|run tests again|look for regressions',
 (1,2):'do not test it|skip tests|avoid testing|no tests please|leave the tests alone|never run the suite|do not check for bugs',
 (1,0):'cancel the test request|forget about testing|drop the testing task',
 (2,1):'measure speed|check performance|benchmark it|measure the runtime|check how fast it is|profile latency|time the execution|measure the loading time|check for slowdowns',
 (2,2):'skip the benchmark|no performance checks|do not measure speed|avoid profiling|do not time it|leave performance alone',
 (2,0):'drop the speed task|cancel the benchmark request|forget the performance request',
 (3,1):'review the design|check the layout|inspect the visuals|look at the colors|review typography|assess the visual design|check spacing|look at the frontend',
 (3,2):'skip the visual review|do not review the design|avoid the layout check|no design review|leave the visuals alone',
 (3,0):'cancel the design task|drop the layout request|forget about the visuals',
 (4,1):'edit the code|make changes|fix the bug|update it|apply the patch|modify it|change the implementation|rewrite it',
 (4,2):'do not edit it|leave it untouched|no changes allowed|keep it read only|do not change anything|never modify the code|leave it alone|no edits|do not touch it|keep it unchanged',
 (4,0):'cancel the edit request|withdraw the change request|drop the edit task',
}
variants={k:v.split('|') for k,v in phrases.items()}
for line in Path(__file__).with_name('training.txt').read_text().splitlines():
    name,s=line.split('|')
    variants[0,dict(personal=1,shared=2,timed=3,clarify=-1)[name]].append(s)

def generate(n,seed,stress=False):
    rng=random.Random(seed)
    names=['Quartz','Maple'] if not stress else ['Orchid','Violet']
    for _ in range(n):
        focus=rng.randrange(2)
        before=[[rng.randrange(w) if rng.random()<.48 else 0 for w in WIDTHS] for _ in names]
        after=[row[:] for row in before]
        slots=rng.sample([(i,k) for i in range(2) for k in range(5)],4 if stress else rng.choice([1,1,2,2,3]))
        clauses=[]
        for i,k in slots:
            v=rng.choice(([1,2,3,4,0,-1,-1] if k==0 else [1,1,2,2,0]))
            phrase=rng.choice(variants[k,v])
            if rng.random()<.28:phrase=rng.choice(['actually ','now ','instead ','please ','could you '])+phrase
            if i!=focus or rng.random()<.56:
                phrase=rng.choice(['for @ , ','@ : ','on @ ','@ needs ','in @ please ']).replace('@',names[i])+phrase
            after[i][k]=(before[i][k] or 4) if v==-1 else v
            clauses.append(phrase)
        if not stress and rng.random()<.15:
            unrelated=rng.choice(rng.choice(list(variants.values())))
            clauses.insert(0,rng.choice(['they said ','a teammate wrote ','the note says '])+'"'+unrelated+'"')
        turn=clauses[0]+''.join(rng.choice([' and ',' ; ',' , also ',' but ',' then ',' . '])+c for c in clauses[1:])
        yield names,focus,turn,before,after

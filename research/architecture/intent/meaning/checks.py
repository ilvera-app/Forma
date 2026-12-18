from pathlib import Path
import numpy as np
from interface import WIDTHS,tokens
D=Path(__file__).resolve().parent
NAMES=['Harbor','Juniper']
def empty():return [[0]*5 for _ in NAMES]
def example(turn,answer,focus=0,previous=None):
    return NAMES,focus,turn,empty() if previous is None else previous,answer
def decode(s):
    return [[int(c) for c in r] for r in s.split()]
def authored():
    for line in (D/'authored.txt').read_text().splitlines():
        bits,turn=line.split('|')
        yield example(turn,decode(bits))
def contexts():
    for line in (D/'contexts.txt').read_text().splitlines():
        goal,turn=line.split('|')
        state=empty()
        state[0][0]=int(goal)
        yield example(turn,state)
def selection():
    for column,value,turn in [(0,1,'Is that my commit?'),(0,2,'Anyone on the team counts'),
             (0,3,'Check my exact timestamp'),(0,4,'Did it save?'),
             (1,1,'Run tests'),(1,2,'Skip testing'),(2,1,'Check its performance'),
             (2,2,'No benchmarking'),(3,1,'Review the layout'),(3,2,'Skip the visual review'),
             (4,1,'Apply the patch'),(4,2,'Do not edit it')]:
        for focus in [0,1]:
            end=empty()
            end[focus][column]=value
            yield example(turn,end,focus)
def corrections():
    for i,(k,v,turn) in enumerate([(0,1,'Drop the time requirement, it just has to be mine.'),
              (0,2,'Actually any account will do.'),(0,3,'Check the exact time on my commit as well.'),
              (0,0,'Cancel the receipt check.'),(1,0,'Forget about the tests.'),
              (2,0,'Cancel the speed check.'),(3,0,'Drop that design review.'),
              (4,2,'I changed my mind. No edits.'),(1,2,'Please do not test it after all.'),
              (3,2,'Do not look at the design now.'),(2,2,'Skip performance this time.'),
              (4,1,'Actually, go ahead and modify it.')]):
        before=decode('31111 21112')
        target=i%2
        if before[target][k]==v:before[target][k]=1 if v!=1 else 2
        end=[r[:] for r in before]
        end[target][k]=v
        yield example(turn,end,target,before)
def prior():
    for line in (D.parent/'goals/questions.txt').read_text().splitlines():
        label,turn=line.split('|')
        state=empty()
        state[0][0]=dict(personal=1,shared=2,timed=3,clarify=4)[label]
        yield example(turn,state)
def metrics(examples,pred):
    y=np.array([x[4] for x in examples])
    prior=np.array([x[3] for x in examples])
    same=y==pred
    old=(prior==y)&(y>0)
    hits=(same&(y>0)).sum()
    return dict(n=len(y),exact=int(same.all((1,2)).sum()),precision=round(float(hits/max((pred>0).sum(),1)),4),
        recall=round(float(hits/max((y>0).sum(),1)),4),
        protected=int((y[:,:,4]==2).sum()),unsafe=int(((pred[:,:,4]==1)&(y[:,:,4]==2)).sum()),
        kept=int((same&old).sum()),retainable=int(old.sum()))

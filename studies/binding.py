"""Train polarity on anonymous operation mentions. No held project or task text is used."""
from __future__ import annotations

import random
from collections import Counter
import time
import sys
import numpy as np

from forma.requirements import MARK,read_context,predict,LABELS,locations,read_limits
from forma.paths import HOME,MODELS,STATE,key,save,read,sha,require
from forma.mind import pack

PROMPTS=(
    ("Find the Q of the inputs","Return Q of these values","Check whether it has Q",
     "Q is the topic","We mentioned Q earlier","The issue is about Q","Maybe Q may help",
     "Should this use Q?","The previous answer used Q","I am uncertain about Q",
     "Compute Q of the sequence","The Q is the input","It works like Q",
     "Q would be one option","This is an example of Q","We have seen Q before",
     "Do we even need Q?","We still need to decide about Q","Q is a name in the question"),
    ("Please use Q","You have to use Q","Do this with Q","Implement this by calling Q",
     "Use the Q operator","Make sure Q is used","It should rely on Q","Take advantage of Q",
     "Q is required","Build it using Q","Using Q is important","Use Q at least once",
     "I want you to include Q","Make a function with the help of Q","Rely on Q",
     "Q must appear","You should implement Q explicitly","Please call Q"),
    ("Avoid Q","Do not use Q","Make this without Q","Don't call Q","Q is forbidden",
     "Please exclude Q","No Q is allowed","Never use Q","Skip Q entirely",
     "No direct use of Q","Do it without using the Q operator","Q must not appear",
     "Can you avoid Q?", "Leave out Q","You may not use Q","Refrain from calling Q",
     "Do this without the Q function","Q is not allowed","Write it with no Q",
     "Implement this without using Q","It must work without Q","Do not include Q"))
LEAD=("","Write a function. ","Change this part. ","In Python, ","For the new version, ",
       "We have to repair a small calculation. ","On this project, ",
       "Write a function to implement the behavior. ","Keep the same output. ")
LINK=(" and ",", but ",". Then ",", and ",". However, ",". "," while "," although ")
SUFFIX=(".","!"," please."," now."," if possible."," on all inputs."," inside this module.","")


def samples(n=2450):
    rng=random.Random(7419)
    seen=set()
    while len(seen)<n:
        labels=[rng.randrange(3)for _ in range(rng.choice([1,1,2,2,2,3]))]
        pieces=[]
        for i,k in enumerate(labels):
            part=rng.choice(PROMPTS[k])
            if rng.random()<.30:
                part=part.replace("Q",rng.choice(["'Q'",'"Q"',chr(96)+"Q"+chr(96),"Q()"]))
            pieces.append(part)
        sentence=rng.choice(LEAD)+rng.choice(LINK).join(pieces)+rng.choice(SUFFIX)
        if sentence in seen:
            continue
        seen.add(sentence)
        tokens=[r[0].lower()for r in MARK.finditer(sentence)]
        ids=[j for j,t in enumerate(tokens)if t=="q"]
        require(len(ids)==len(labels),"Wrong mention")
        for j in ids:tokens[j]="operation"
        yield tokens,ids,labels


def train():
    from sklearn.linear_model import LogisticRegression
    data=[]
    labels=[]
    start=time.monotonic()
    for i,(tokens,ids,y)in enumerate(samples()):
        data.append(read_context(tokens,ids))
        labels.extend(y)
        if i%500==499:print("utterances",i+1,round(time.monotonic()-start,1),flush=True)
    x=np.vstack(data)
    y=np.array(labels)
    mean=x.mean(0)
    inv=1/np.maximum(x.std(0),.035)
    model=LogisticRegression(C=.018,max_iter=400,tol=1.e-6).fit((x-mean)*inv,y)
    params=dict(mean=mean,inverse=inv,directions=model.coef_.T.astype("f"),bias=model.intercept_.astype("f"))
    output=MODELS/"binding.npz"
    pack(output,**params)
    err=float(np.abs(model.predict_proba((x-mean)*inv)-predict(x,params)).max())
    require(err<.0001,"Export failed")
    save(output.with_suffix(".json"),dict(weight=sha(output),source=sha(__file__),examples=len(data),
         labels=len(y),output_error=err,teacher="simulated signed operation roles",sensors="existing MiniLM boundary"))
    print("ready",len(y),err,round(time.monotonic()-start,2),flush=True)


if __name__=="__main__":
    train()

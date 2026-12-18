"""Supplement, decided after selection. Never changes the model used in the frozen evaluation."""
from .horizon_assess import *
from .horizon_fitdata import load_corpus
import torch

def run():
    ready()
    torch.set_num_threads(1)
    records=read(PROGRESS/RUN/"metrics.json")["records"]
    x=load_corpus("test")
    y=x["label"].astype("int64")
    labels=np.arange(len(x["text"]))
    report=[]
    for r in records:
        ckpt=MODEL/RUN/r["file"]
        require(sha(ckpt)==r["sha"],"Unexpected change")
        v,m=embedding_mode(ckpt,x)
        site=masked(m,x)
        site[~m.family[y].numpy()]=-1e8
        top1=int((site.argmax(1)==y).sum())
        # Fixed 2048-query subsample for the curve. Search across the complete bank.
        subset=np.random.default_rng(7451).choice(len(labels),2048,replace=False)
        ranking=np.concatenate([top(v[0][q]@v[1].T)for q in np.array_split(subset,16)])
        one=dict(step=r["step"],seconds=r["seconds"],sites=len(y),correct=top1,subset=metrics(ranking,subset))
        if r==records[-1]or r["sha"]==sha(WEIGHTS):
            full=np.concatenate([top(v[0][j:j+128]@v[1].T) for j in range(0,len(labels),128)])
            one["full"]=metrics(full,labels)
        report.append(one)
        print(one["step"],top1,one["subset"]["top10"],flush=True)
    seal(RESULT/"supplement-trajectory.json",dict(source=sha(__file__),posthoc=True,records=report,
         selection=sha(RESULT/"lock.json")))


if __name__=="__main__":run()

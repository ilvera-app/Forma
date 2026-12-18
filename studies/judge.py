from __future__ import annotations

import sys
import time

from forma.coach import study,divide,BUCKETS
from forma.learn import save_lessons
from forma.joint import Joint,QUESTIONS
from forma.paths import HOME,STATE,MODELS,save,read,sha,seal,key,require
from .shared import experience


def prepare():
    data,_=experience("development")
    base=STATE/"judge"
    pin={}
    assignments=divide(data)
    for k in QUESTIONS:
        p=base/f"{k}.npz"
        save_lessons(p,data[k])
        pin[k]=sha(p)
        print(k,len(data[k]),[sum(assignments[r.group]==j for r in data[k])for j in range(4)],flush=True)
    seal(base/"locked.json",pin)


def run():
    model=Joint()
    decisions=[]
    for i in range(BUCKETS):
        r=study(model,i)
        print(i,r["verdict"]["decision"],r["evidence"]["average"],r["seconds"],flush=True)
        decisions.append(r)
    save(HOME/"results/common/practice.json",dict(teacher=sha(HOME/"forma/coach.py"),
              weights=model.identity,judgments=decisions))


if __name__=="__main__":
    for job in sys.argv[1:]:
        if job=="prepare":
            prepare()
        elif job=="run":
            run()

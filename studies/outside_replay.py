"""Exposed regression only. Never count this cohort as independent transfer."""
from forma.paths import *
from forma import apprentice as law,tryout
from studies.retest import BASE,PUBLIC,RESERVED
from .outside import OUT
from collections import Counter
import sys


def predict():
    model=tryout.models()["choice"]
    predictions={}
    for task in read(PUBLIC):
        rows=task["rows"]
        if len(rows[0][0])>4:
            predictions[str(task["id"])]=dict(simple=None,learned=None)
            continue
        predictions[str(task["id"])]=law.predict(rows,model,320)
    print(seal(OUT/"replay-submissions.json",dict(code=sha(__file__),source=sha(PUBLIC),model=tryout.PIN,
         answers=predictions)))


def grade():
    pin=read(OUT/"replay-submissions.json")
    require(pin["source"]==sha(PUBLIC)and read(BASE/"assignment.json")["reserved"]==sha(RESERVED),"Input changed")
    hidden={r["id"]:r["later"]for r in read(RESERVED)if not r["unsupported"]}
    old={x["id"]:bool(x.get("solved"))for x in read(HOME/"results/delivery/whole.json")["records"]}
    totals=Counter()
    records=[]
    for task in read(PUBLIC):
        i=task["id"]
        row=pin["answers"][str(i)]
        flags={};checked={}
        for tag in ("simple","learned"):
            code=row[tag]
            if code and code not in checked:checked[code]=tryout.verify(code,task["rows"]+hidden[i])
            flags[tag]=bool(code and checked[code]["ok"])
            totals[tag]+=flags[tag]
            totals[tag+"_wrong"]+=bool(code and not flags[tag])
        totals["old"]+=old[i]
        totals["gained"]+=flags["learned"]and not old[i]
        totals["lost"]+=old[i]and not flags["learned"]
        records.append(dict(index=i,results=flags,prior=old[i],proof=list(checked.values())))
    print(totals,seal(OUT/"replay.json",dict(pin=sha(OUT/"replay-submissions.json"),totals=totals,records=records)))


if __name__=="__main__":{"predict":predict,"grade":grade}[sys.argv[1]]()

"""Post-score replay of all refuted first programs. No original score changes."""
import tempfile
from forma.procedure_book import Book
from forma import procedure_book
from forma.paths import *
from .challenge_owner import OUT,env,measure

def main():
    report=[]
    for i,r in enumerate(read(OUT/"scores.json")):
        if not r["rows"]["active"]["refuted"]:continue
        task=read(OUT/"before.json")["tasks"][i]["spec"]
        doc=read(OUT/f"{i:02}.json")
        pairs=doc["demonstrations"]
        review=doc["rows"]["active"]["questions"]
        with tempfile.TemporaryDirectory() as root:
            a=Book(root,"relations")
            original=a.propose(pairs)
            require(key(original["program"])==key(doc["rows"]["initial"]["program"]),"Starting point differs")
            b=a.investigate(pairs,review)
            require(b["refuted"],"Failed to challenge")
            a=Book(root,"relations",b["head"])
            require(a.propose(pairs)["program"] is None,"Refuted program returned")
            try:Book(root,"another",b["head"])
            except ValueError:pass
            else:raise ValueError("Wrong scope")
            v=dict(device=i,original=original,revision=b)
            if b["status"]=="needs fresh check":
                xs=env.inputs(12,40,3184792+i)
                resp=a.confirm(12,[[x,measure(task,12,x)]for x in xs])
                v["confirmation"]=resp
                if resp["status"]=="reviewed":
                    b=Book(root,"relations",resp["head"])
                    new=env.inputs(7,24,338104+i)
                    again=b.propose([[x,measure(task,7,x)]for x in new])
                    require(again["status"]=="recalled","Missed previously learned procedure")
                    v["reopened"]=again
            report.append(v)
            print(i,v["revision"]["status"],v.get("confirmation",{}).get("status"),v.get("reopened",{}).get("status"))
    seal(OUT/"replay.json",dict(script=sha(__file__),book=sha(procedure_book.__file__),reports=report))
if __name__=="__main__":main()

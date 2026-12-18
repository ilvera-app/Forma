"""Post-score diagnosis only. A cycle is deliberately chosen after studying the failure."""
import tempfile
from .challenge_owner import OUT,env,measure
from forma import dimension_search as search,procedure_book as book
from forma.paths import *

def cycle(n):return env.encode({(i,(i+1)%n) for i in range(n)},n)


def main():
    before=read(OUT/"before.json")
    scores=read(OUT/"scores.json")
    data=[]
    for i,r in enumerate(scores):
        if not r["rows"]["active"]["wrong"]:continue
        task=before["tasks"][i]["spec"]
        doc=read(OUT/f"{i:02}.json")
        code=doc["rows"]["active"]["program"]
        tests=[]
        for n in range(3,26):
            x=cycle(n)
            y=measure(task,n,x)
            estimate=search.execute(code,n,[x])
            tests.append(dict(n=n,expected=y.bit_count(),observed=estimate[0].bit_count() if estimate else None,
                            correct=estimate==[y]))
        data.append(dict(task=i,tests=tests))
    i=79
    task=before["tasks"][i]["spec"]
    doc=read(OUT/f"{i:02}.json")
    pairs=doc["demonstrations"]
    with tempfile.TemporaryDirectory() as root:
        library=book.Book(root,"relations")
        library.investigate(pairs,doc["rows"]["active"]["questions"])
        check=env.inputs(12,40,3184792+i)
        head=library.confirm(12,[[x,measure(task,12,x)]for x in check])["head"]
        library=book.Book(root,"relations",head)
        old=library.propose(pairs)
        require(old["status"]=="recalled","Missed stored solution")
        x=cycle(11)
        update=library.investigate(pairs,[[x,measure(task,11,x)]])
        require(update["refuted"],"Failed challenge")
        library=book.Book(root,"relations",update["head"])
        after=library.propose(pairs)
        require(after["program"]!=old["program"],"Faulty rule resurfaced")
        print("blocked for original evidence",after["status"])
    seal(OUT/"cycles.json",dict(script=sha(__file__),post_score=True,diagnoses=data,
        original=old,revision=update,after=after))
    print([(d["task"],sum(not t["correct"] for t in d["tests"])) for d in data])

if __name__=="__main__":main()

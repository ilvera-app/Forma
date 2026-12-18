from forma import apprentice as law,tryout
from forma.paths import *
from forma.project import Project
from .outside import TEST,OUT


def test():
    banks=tryout.models()
    first=read(OUT/"programs.json")["cases"]
    rows=read(TEST/"visible.json")
    fixes=[]
    for case in first:
        a=case["outcomes"]["learned"]
        if a["answer"]and not a["admitted"]:
            q=rows[case["id"]]
            result=law.predict(q,banks["choice"])
            verified=tryout.verify(result["learned"],q)
            require(verified["ok"],"Printer disagreement")
            fixes.append(dict(name=case["function"],proof=verified))
    require(len(fixes)==3,"Expected three exposed failures")
    p=Project.scan(HOME/"examples/ferry")
    words="Calculate the total charge for a wait at the given rate."
    preview=tryout.explore(p,words,banks)
    withheld=tryout.explore(p,words,banks,["ferry/fees.py"])
    require("function"in preview and preview["subject"]=="charge" and preview["authority"]is None,"Failed link")
    require("function"not in withheld and withheld["status"]=="hold","Protected function")
    calls=[([x,y],x*y)for x in range(-7,8)for y in range(-7,8)]
    trial=tryout.verify(preview["function"],calls)
    require(trial["ok"]and Project.scan(HOME/"examples/ferry").revision==p.revision,"Changed fixture")
    print("verified",len(fixes),trial["calls"],seal(OUT/"smoke.json",dict(code=sha(__file__),fixes=fixes,
         preview=preview,blocked=withheld,extra=trial)))


if __name__=="__main__":test()

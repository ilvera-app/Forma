from collections import Counter,defaultdict
import time,sys,warnings
from forma import lab,apprentice as law
from forma.paths import *
from .outside import TEST,OUT
from .instruments import unwrap

MODES=("prior","simple","learned")


def predict():
    data=read(OUT/"data.json")
    fixed=read(OUT/"ranking.json")
    f=TEST/"rank.npz"
    require(sha(f)==fixed["model"]and sha(law.__file__)==fixed["runtime"],"Changed model")
    estimator=law.Forest(f)
    require(sha(TEST/"visible.json")==data["observations"],"Different public evidence")
    record={}
    for i,(k,rows)in enumerate(read(TEST/"visible.json").items()):
        past=read(TEST/"prior"/(k+".json"))
        require(past["visible"]==key(rows),"Prior task changed")
        current=[]
        for j,s in enumerate((rows,rows[::-1])):
            start=time.perf_counter()
            estimate=law.predict(s,estimator)
            prior=past["predictions"][j]
            require(estimate["used"]<=420,"Cost")
            current.append(dict(**estimate,prior=prior["program"],prior_used=prior["used"],
                        sec=time.perf_counter()-start,prior_ms=prior["ms"]))
        record[k]=current
        if i%50==0:print(i,flush=True)
    print(seal(OUT/"frozen-programs.json",dict(script=sha(__file__),contract=sha(HOME/"studies/TRANSFER_METHOD.md"),
       inputs=sha(OUT/"data.json"),model=sha(OUT/"ranking.json"),sealed=seal(TEST/"submissions.json",record))))


def grade():
    pin=read(OUT/"frozen-programs.json")
    require(pin["sealed"]==sha(TEST/"submissions.json")and pin["script"]==sha(__file__),"Changed submission")
    require(read(OUT/"data.json")["hidden"]==sha(TEST/"reserved.json"),"Changed grade")
    tests=read(TEST/"reserved.json")
    prior=read(TEST/"visible.json")
    submissions=read(TEST/"submissions.json")
    require(set(prior)==set(tests)==set(submissions),"Missing task")
    counts=defaultdict(Counter)
    details=[];proof=[]
    for i,(k,sets)in enumerate(submissions.items()):
        programs=sorted({x[m]for x in sets for m in MODES if x[m]})
        expected=prior[k]+tests[k]["rows"]
        visible=len(prior[k])
        varying=len(set(key(y)for x,y in prior[k]))>1
        table={}
        if programs:
            args=[[lab.literal(a)for a in x]for x,y in expected]
            replies,receipt=lab.execute(programs,"compute",args,mode="exact",exact_types=True)
            proof.append(receipt)
            for program,response in zip(programs,replies,strict=True):
                require(response.source==digest(program.encode())and key(response.calls)==key(args),"Wrong guest")
                matches=[];outputs=[]
                for (_,y),v in zip(expected,response.results):
                    try:
                        actual=unwrap(v["value"])if v["ran"]else None
                    except (ValueError,TypeError,KeyError,IndexError):actual=None
                    outputs.append(actual);matches.append(law.same(y,actual))
                public=len(matches)>=visible and all(matches[:visible])
                correct=len(matches)==len(expected)and all(matches)
                table[program]=dict(public=public,correct=correct,behavior=key(outputs)if len(outputs)==len(expected)
                                      and None not in outputs else None)
        answers={}
        for m in MODES:
            first,second=[q[m]for q in sets]
            a,b=[table.get(x,dict(public=False,correct=False,behavior=None))for x in (first,second)]
            answers[m]=dict(answer=bool(first),passed=a["correct"],second=b["correct"],admitted=a["public"],
                program=key(first)if first else None,identical=bool(first)and first==second,
                equivalent=bool(a["behavior"])and a["behavior"]==b["behavior"],both=a["correct"]and b["correct"])
            counts[m].update(n=1,submitted=bool(first),passed=a["correct"],false=bool(first)and not a["correct"],
                other=b["correct"],both=answers[m]["both"],same=answers[m]["identical"],
                stable=answers[m]["equivalent"],invalid=bool(first)and not a["public"],
                nonconstant=varying,varying_success=a["correct"]and varying)
        details.append(dict(id=k,project=tests[k]["repo"],function=tests[k]["name"],outcomes=answers,
                  visible=visible,hidden=len(expected)-visible,varying=varying))
        if i%50==0:print(i,flush=True)
    print(dict(counts))
    print(seal(OUT/"programs.json",dict(grade=sha(__file__),submitted=sha(OUT/"frozen-programs.json"),
                   stats=counts,cases=details,receipt=proof)))


if __name__=="__main__":
    warnings.filterwarnings("ignore")
    {"predict":predict,"grade":grade}[sys.argv[1]]()

"""Post-hoc decomposition over sealed predictions. No additional learning."""
from .cross_descriptions import *
from math import comb
from collections import Counter,defaultdict


def paired(a,b):
    w=sum(x and not y for x,y in zip(a,b,strict=True))
    l=sum(y and not x for x,y in zip(a,b,strict=True))
    return dict(gained=w,lost=l,paired_p=min(1.,2*sum(comb(w+l,k)for k in range(min(w,l)+1))/2**(w+l)))


def audit(second):
    base=RESULT if second else OUT
    root=CROSS if second else TEST
    outcomes=read(base/"programs.json")["cases"]
    actual=read(root/"reserved.json")
    public=read(root/"visible.json")
    commit=read(base/"data.json")
    require(commit["observations"]==sha(root/"visible.json") and commit["hidden"]==sha(root/"reserved.json"),"Changed exercises")
    require(sha(root/"submissions.json")==read(base/"frozen-programs.json")["sealed"],"Edited answer")
    if second:
        bench=read(CROSS/"ramda.json")
        roles=[("ramda",n,s)for n,s,_ in bench]
        f=CROSS/"intent-choices.json"
        require(read(RESULT/"intent-answers.json")["predictions"]==sha(f),"Changed ranking")
    else:
        roles=read(TEST/"roles.json")
        f=TEST/"guesses.json"
        require(read(OUT/"intent-sealed.json")["predictions"]==sha(f),"Changed ranking")
    guesses=read(f)
    counts=Counter()
    positions={}
    for project,name,doc in roles:
        positions[project,name]=counts[project]
        counts[project]+=1
    earlier={norm(a)for a,b,c in read(TEST/"learn.json")}
    previous={norm(t["name"])for t in read(TEST/"reserved.json").values()} if second else set()
    joined=defaultdict(Counter)
    methods=defaultdict(Counter)
    per=defaultdict(Counter)
    outcomes2=defaultdict(list)
    for test in outcomes:
        k=test["id"]; row=actual[k]; name=row["name"]; project=row["repo"]
        require(not {key(x)for x,_ in row["rows"]}&{key(x)for x,_ in public[k]},"Duplicated input within task")
        vote=positions.get((project,name))
        for mode,answer in test["outcomes"].items():
            correct=answer["passed"]
            outcomes2[mode].append(correct)
            per[project][mode]+=correct
            c=methods[mode]
            c["multi"]+=test["hidden"]>1
            c["multi_passed"]+=correct and test["hidden"]>1
            unique=norm(name)not in previous|earlier
            c["unseen_name"]+=unique
            c["unseen_name_passed"]+=unique and correct
            if vote is None:continue
            for reading,answers in guesses[project].items():
                a,b=answers[vote*2:vote*2+2]
                goal=vote if second else name
                joined[reading+"/"+mode].update(n=1,selected=b[0]==goal,passed=correct and b[0]==goal,
                                                stable=answer["both"]and a[0]==b[0]==goal)
    result=dict(tasks=len(outcomes),tests=sum(t["hidden"]for t in outcomes),projects=per,
                methods=methods,joined=joined,comparisons={m:paired(outcomes2["learned"],outcomes2[m])
                for m in ("simple","prior")},exposed=True,markers=sha(f))
    print(result["tasks"],result["tests"],methods["learned"],result["comparisons"])
    print({k:v for k,v in joined.items()if k in ("encoder/prior","learned/learned","retrained_pair/learned","blend/simple","earlier/learned")})
    return result


if __name__=="__main__":
    print(seal(OUT/"audit.json",dict(code=sha(__file__),python=audit(False),javascript=audit(True))))

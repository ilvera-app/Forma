"""Exhaust all complete binary worlds behind two partial records with up to five fields."""
from pathlib import Path
import itertools,json,sys
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'goals'))
import policy,verified2

def options(record,required,link):
    unknown=[link[k] for k in required if link[k] not in record]
    out=set()
    for vals in itertools.product((0,1),repeat=len(unknown)):
        r=dict(record,**dict(zip(unknown,vals)))
        out.add(all(r[link[k]]==1 for k in required))
    return out

def audit():
    report={}
    for name,required in policy.requirements.items():
        link={k:'col'+str(i) for i,k in enumerate(required)}
        card=dict.fromkeys(required,1)
        states=[{link[k]:v for k,v in zip(required,vals) if v is not None}
                for vals in itertools.product([0,1,None],repeat=len(required))]
        possibilities=[options(row,required,link) for row in states]
        tests=old_error=new_error=positive=0
        for a,b in itertools.product(range(len(states)),repeat=2):
            rows={'a':states[a],'b':states[b]}
            outcomes=set()
            for u,v in itertools.product(possibilities[a],possibilities[b]):
                outcomes.add('a' if u and not v else 'b' if v and not u else None)
            target=next(iter(outcomes)) if len(outcomes)==1 else None
            before=policy.decide(name,link,card,rows)
            after=verified2.match(required,link,card,rows)
            tests+=1
            old_error+=int(before!=target)
            new_error+=int(after!=target)
            positive+=int(target is not None)
        assert positive and new_error==0
        report[name]=dict(cases=tests,old_errors=old_error,new_errors=new_error,forced_unique=positive)
    print(report)
    (D/'completions.json').write_text(json.dumps(report,indent=2)+'\n')

if __name__=='__main__':audit()

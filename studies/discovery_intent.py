"""Original text, deranged text and blank controls. No method identity or target implementation."""
from .discovery_sources import *
from .discovery_predict import library
from forma import intent_bridge as bridge,assemble as a
from .discovery_guest import replay
from collections import Counter

def predict():
    pin=read(OUT/"manual.json")
    for f,k in [("inputs","visible"),("requests","requests")]:
        require(sha(LOCAL/f"m-{f}.json")==pin[k],"Changed manual")
    requests=read(LOCAL/"m-requests.json")
    rows=read(LOCAL/"m-inputs.json");lib=library()
    prompts=sorted(set(requests.values()),key=key)
    attention=dict(zip(prompts,bridge.attend(prompts),strict=True))
    output={}
    for i,shown in rows.items():
        s=requests[i]
        random=prompts[(prompts.index(s)+1)%len(prompts)]
        choices={}
        for tag,prompt in [("blank",None),("permuted",random),("actual",s)]:
            plan=a.predict(shown,lib,420,attention.get(prompt))
            choices[tag]=plan["ranked"][0]["source"]if plan["ranked"]else None
        output[i]=choices
    print(seal(OUT/"intent-freeze.json",dict(script=sha(__file__),engine=sha(bridge.__file__),
        source=sha(OUT/"manual.json"),features=seal(LOCAL/"intent-priors.json",attention),
        choices=seal(LOCAL/"intent.json",output))))
def grade():
    pin=read(OUT/"intent-freeze.json")
    require(sha(LOCAL/"intent.json")==pin["choices"]and sha(OUT/"manual.json")==pin["source"],"Changed plan")
    require(sha(LOCAL/"m-held.json")==read(OUT/"manual.json")["held"],"Changed tests")
    answers=read(LOCAL/"intent.json")
    visible=read(LOCAL/"m-inputs.json");later=read(LOCAL/"m-held.json")
    summary=Counter();details={};evidence=[]
    for i,item in answers.items():
        programs=sorted(set(v for v in item.values()if v))
        table,proof=replay(programs,visible[i]+later[i])
        evidence.extend(proof);details[i]={}
        for tag,t in item.items():
            flags=table.get(t,[])
            ok=bool(flags and all(flags))
            details[i][tag]=ok
            summary[tag]+=int(ok)
            summary[tag+"_calls"]+=sum(flags[1:])
    print(summary,seal(OUT/"intent.json",dict(n=len(answers),calls=sum(map(len,later.values())),scores=summary,
          details=details,receipts=evidence)))
if __name__=="__main__":predict()if sys.argv[1]=="predict"else grade()

from discovery.review import *
from discovery.latent import emit
from forma import lab
def export(o):
    model=o['program']
    for rule in model["rules"]:
        rule["observed"]={int(k):v for k,v in rule["observed"].items()}
    return emit(model)
def get(i):
    return read(DATA/'trials'/f'{i:04}.json')['output']['transfer']

import ast
from discovery.environments import inputs

def simulator(code):
    # Only literals in the three variable positions of our own emitter.
    tree=ast.parse(code)
    fn=tree.body[0]
    locations=[fn.body[0].value.args[0].generators[0].iter.args, [fn.body[1].value], [fn.body[2].iter]]
    for x in locations:ast.literal_eval(x[0])
    skeleton=emit(dict(axes=[],reference=[],rules=[]))
    t=ast.parse(code)
    body=t.body[0].body
    for expr in (body[0].value.args[0].generators[0].iter.args[0],body[1].value,body[2].iter):
        expr.elts=[]
    require(ast.dump(t)==ast.dump(ast.parse(skeleton)),"unexpected instructions")
    env={"__builtins__":dict(sum=sum,enumerate=enumerate)}
    exec(compile(tree,"<local simulator>","exec"),env)
    return env["predict"]

def main():
    report=read(OUT/"performance.json")
    lock=read(OUT/"trial-lock.json")
    require(fingerprint()==read(OUT/"before.json")["files"] and sha(OUT/"before.json")==lock["protocol"],"protocol")
    cases={}
    novel=defaultdict(Counter)
    count=0
    for i,(r,h,row) in enumerate(zip(tasks(),lock["files"],report["ledger"],strict=True)):
        file=DATA/"trials"/f"{i:04}.json"
        require(sha(file)==h and read(file)["evidence"]==key(r),"evidence")
        o=get(i)
        code=export(o)
        pred=simulator(code)
        values=[pred(k)for k in range(256)]
        require(values==o["pred"],"serialization")
        y=r["answers"]
        seen={y[x] for x in o["queries"]}
        require(len(set(o["queries"]))==24 and not set(o["queries"])&set(r["unseen"]),"leak")
        require(all(values[k]==y[k]for k in o["queries"]),"forgotten observations")
        count+=1
        style=r["style"]
        for x in r["unseen"][:12]:
            target=y[x]
            if target in seen:continue
            c=novel[style]
            c["n"]+=1
            if target not in values:continue
            pick=min((v for v in range(256)if values[v]==target),key=lambda v:(v.bit_count(),v))
            c["offers"]+=1
            c["achieved"]+=int(y[pick]==target)
            if values!=y or r["domain"]not in PROJECTS or style in cases:continue
            surprises=[k for k in o["history"]if k["surprise"]]
            if not surprises:continue
            xs=inputs(r["domain"],r["episode"])
            cases[style]=dict(index=i,domain=r["domain"],episode=r["episode"],code=code,
                surprise=surprises[0],observed=y[surprises[0]["x"]],target=target,choice=pick,
                actual_input=xs[r["permutation"][pick]],queries=o["queries"])
    for style,case in cases.items():
        code=case.pop("code")
        file=OUT/(style+"_simulator.py")
        if file.exists():require(file.read_text(encoding="utf8")==code,"changed")
        else:file.write_bytes(code.encode())
        case["source"]=sha(file)
    seal(OUT/"replay.json",dict(cases=cases,novel=novel,count=count,protocol=sha(OUT/"trial-lock.json")))
    print(count,novel,cases)

if __name__=="__main__":main()

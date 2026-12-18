"""Repeated development panel. Lock predictions before scoring."""
from evaluation.structural_continue import load,additional
from discovery.role_space import Roles,vectors,np
from forma.paths import *
from discovery.role_memory import retain
import warnings,sys,time
D=HOME/"results/inquest-v1/retained"
F=STATE/"inquest-v1/retained"
def inputs(r):
    return list(vectors(r["source"],r["baseline"],r["actions"]))
def train():
    rows=[r for r in load("practice","practice")if r["actions"]][:-48]
    rows.extend(r for r in load("later","later")if r["actions"])
    hold=load("growth","fresh")
    seen={key(r["source"])for r in rows+hold}
    for r in additional():
        if key(r["source"])not in seen:
            rows.append(r)
            seen.add(key(r["source"]))
    require(len(rows)==2126 and len(hold)==180,"split")
    sizes=[282,414,547,941,1336,2126]
    seal(D/"role-design.json",dict(files=[sha(__file__),sha(HOME/"discovery/role_memory.py"),sha(HOME/"discovery/role_space.py")],sizes=sizes,
         train=key(rows),goal="First passing edit out of 180. Previous 55, top five 84. Reject regression on external task transfer."))
    query=list(map(inputs,hold))
    sessions=[]
    records=[]
    prev=None
    end=0
    for n in sizes:
        for r in rows[len(sessions):n]:
            sessions.append((inputs(r),[bool(v and all(v))for v in r["outcomes"]]))
        m=Roles()
        k=m.fit(sessions)
        risk,moved=retain(prev,m,sessions[:end])if prev else (0,0.)
        wins={i for i,(g,y)in enumerate(sessions)if len(g)and y[m.score(g).argmax()]}
        if prev:require(not prior-wins,"training loss")
        prior=wins
        end=n
        h=seal(F/f"roles-{n}.json",m.export())
        m=Roles.restore(read(F/f"roles-{n}.json"))
        prev=m
        t=time.perf_counter()
        picks=[np.argsort(-m.score(q),kind="stable")[:5].tolist()for q in query]
        print(n,k,len(m.vocab),round(time.perf_counter()-t,3),flush=True)
        records.append(dict(n=n,protected=len(wins),risk=risk,moved=moved,usable=k,model=h,dims=len(m.vocab),picks=picks))
    seal(D/"roles-lock.json",dict(pred=seal(F/"roles.json",records),design=sha(D/"role-design.json")))
def grade():
    require(sha(F/"roles.json")==read(D/"roles-lock.json")["pred"],"predictions")
    hold=load("growth","fresh")
    prior=set()
    out=[]
    for r in read(F/"roles.json"):
        wins=set()
        five=0
        for i,(query,picks)in enumerate(zip(hold,r.pop("picks"),strict=True)):
            ok=[bool(query["outcomes"][j]and all(query["outcomes"][j]))for j in picks]
            if ok and ok[0]:wins.add(i)
            five+=int(any(ok))
        row=dict(**r,first=len(wins),five=five,lost=len(prior-wins))
        print(row)
        out.append(row)
        prior=wins
    seal(D/"roles.json",out)
if __name__=="__main__":
    warnings.simplefilter("ignore")
    if sys.argv[1]=="run":train()
    grade()

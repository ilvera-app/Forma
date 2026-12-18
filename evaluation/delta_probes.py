"""Cache only public execution results for expanded actions. Charge each requested answer."""
from evaluation.joint_bank import catalogue
from evaluation.delta_practice import H,init
from discovery.delta_code import *
from discovery.joint_guest import PROGRAM,suite,test_many,passed
from concurrent.futures import ProcessPoolExecutor
B=P/"probes"
def setup():
    global bank
    warnings.simplefilter("ignore")
    bank=model()
def extra(i):
    f=B/f"{i}.json"
    if f.exists():return sha(f)
    row=read(H/"public.json")[i]
    data=read(H/"bank2"/f"{i}.json")
    src,old=catalogue(row)
    require(key(old)==data["actions"],"old bank")
    if not data["answers"]:return seal(f,dict(visits=[],options=[],answers=[]))
    trace=PROGRAM.replace("calls=0","calls=0\n    touched=set()").replace("calls+=1","calls+=1\n        if e=='line':touched.add(f.f_lineno)").replace("groups.append(ins[:])","groups.append(sorted(touched))\n        touched.clear()")
    text="NAME="+repr(row["entry_point"])+"\nSUITE="+repr(suite(row["example_test"],row["entry_point"]))+"\nPROGRAMS="+repr([src])+"\n"+trace
    out=restricted(text)
    visits=[]
    if out:
        try:
            a=json.loads(out.split(b"WITNESS")[-1])[0]
            if a[0]==data["baseline"][0]:visits=a[1]
        except ValueError:pass
    new=options(src,len(row["declaration"]),bank,old)
    results=test_many([patch(src,[e])for e in new],row["example_test"],row["entry_point"])
    return seal(f,dict(visits=visits,options=new,answers=[None if r is None else [r[0],r[2]]for r in results]))
if __name__=="__main__":
    seal(D/"probes.json",dict(files=[sha(__file__),sha(HOME/"discovery/delta_code.py"),sha(HOME/"discovery/delta_rules.py"),
             sha(H/"public.json"),sha(HOME/"results/joint-v1/human/public-lock.json")]))
    with ProcessPoolExecutor(4,initializer=setup)as pool:hashes=list(pool.map(extra,range(164)))
    seal(D/"probes-lock.json",dict(hashes=hashes,spec=sha(D/"probes.json")))

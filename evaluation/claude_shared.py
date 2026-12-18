"""Text-only external comparison. No repository filenames, solutions or labels in prompts."""
from forma.paths import *
from .shared_world import DOMAINS,case
import numpy as np,sys,re,subprocess,shutil,tempfile
D=HOME/"results/shared-comparison"
P=STATE/"shared-comparison"
SRC=HOME/"results/shared-v1"
B=32
SYSTEM="You are a predictor for anonymous binary input-output tasks. No tools. Return only requested choices."
GUIDE="""Solve 32 independent problems. Each problem has its own unknown deterministic mechanism. Each of 32 examples is a 12-bit input, its 8-bit effect, then two judgment bits (goal achieved, constraint preserved). Inputs and effect positions stay consistent within each problem. After ? come eight candidate inputs in order 1 through 8. Predict which input yields BOTH judgments 1. Exactly one is correct. Make your best prediction for each problem using its examples. Return ONLY 32 digits (each from 1 to 8), one per problem in order, without numbers, punctuation, or explanation. No abstentions."""
def jobs():
    p=read(SRC/"protocol.json")
    order=np.random.default_rng(92173).permutation(len(p["seeds"]))
    return [(int(i),DOMAINS[i//256],p["seeds"][i])for i in order]
def textbits(v):return "".join("1" if a>0 else "0"for a in v)
def prompt(chunk):
    parts=[GUIDE]
    for j,(_,family,seed)in enumerate(chunk):
        x,z,r,q=case(family,seed)[0]
        parts.append(f"\nProblem {j+1}")
        parts.extend(" ".join(map(textbits,row))for row in zip(x,z,r))
        parts.append("? "+" ".join(map(textbits,q)))
    return "\n".join(parts)
def pin():
    p=read(SRC/"protocol.json")
    require(sha(HOME/"evaluation/shared_world.py")==p["files"]["evaluation/shared_world.py"],"generator changed")
    seal(D/"protocol.json",dict(version=sha(SRC/"protocol.json"),order=[i for i,*_ in jobs()],
      size=B,system=SYSTEM,guide=GUIDE,effort="low",aliases=["sonnet","opus"],
      criterion="One tool-free answer per batch, no retries on wrong or malformed answers. Incomplete runs reported separately."))
def parse(s):
    v=re.sub(r"[\s,\[\]]","",s)
    return list(map(int,v))if re.fullmatch(r"[1-8]{32}",v) else [0]*B
def run(alias,limit):
    pin()
    require(alias in ("sonnet","opus"),"unknown model")
    c=shutil.which("claude")
    rows=jobs()
    for j in range(0,min(limit*B,len(rows)),B):
        path=P/alias/f"{j//B}.json"
        if path.exists():continue
        request=prompt(rows[j:j+B])
        args=[c,"-p","--model",alias,"--safe-mode","--tools","","--strict-mcp-config",
              "--disable-slash-commands","--no-session-persistence","--system-prompt-snapshot","off",
              "--effort","low","--system-prompt",SYSTEM,"--output-format","json"]
        with tempfile.TemporaryDirectory()as tmp:
            res=subprocess.run(args,input=request,cwd=tmp,capture_output=True,encoding="utf-8",errors="replace",timeout=240)
        if res.returncode:
            try:msg=json.loads(res.stdout).get("result","error")
            except Exception:msg=res.stderr
            raise RuntimeError(msg[:320])
        blob=json.loads(res.stdout)
        require(not blob.get("is_error"),"model unavailable")
        output=blob["result"]
        ids=list(blob.get("modelUsage",{}))
        require(any(alias in x for x in ids),str(ids))
        seal(path,dict(model=ids,prompt=key(request),response=output,answers=parse(output),
               duration=blob.get("duration_ms"),usage=blob.get("modelUsage",{})))
        print(alias,j//B,ids,len(output),sum(i>0 for i in parse(output)),flush=True)
    if limit*B>=len(rows):lock(alias)
def lock(alias):
    rows=jobs()
    files=[P/alias/f"{i}.json" for i in range(len(rows)//B)]
    seal(D/(alias+"-lock.json"),dict(protocol=sha(D/"protocol.json"),files=[sha(f)for f in files]))
    return files
def grade(alias):
    pin()
    require((D/(alias+"-lock.json")).exists(),"finish predictions first")
    files=lock(alias)
    rows=jobs()
    scores=[]
    from collections import Counter
    models=Counter()
    for j,f in enumerate(files):
        v=read(f)
        chunk=rows[j*B:j*B+B]
        require(key(prompt(chunk))==v["prompt"]and parse(v["response"])==v["answers"],"input or answer changed")
        models.update(v["model"])
        for (i,k,s),a in zip(chunk,v["answers"],strict=True):
            y=case(k,s)[1][1]
            scores.append(dict(index=i,domain=k,valid=int(a>0),correct=int(a>0 and y[a-1].all())))
    totals={k:sum(r["correct"]for r in scores if r["domain"]==k)for k in DOMAINS}
    out=dict(versions=models,valid=sum(r["valid"]for r in scores),correct=sum(totals.values()),totals=totals)
    print(out)
    seal(D/(alias+".json"),dict(**out,ledger=scores,lock=sha(D/(alias+"-lock.json"))))
if __name__=="__main__":
    if sys.argv[1]=="grade":grade(sys.argv[2])
    else:run(sys.argv[1],int(sys.argv[2]))

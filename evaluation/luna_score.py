"""Two text-only batches. Submit only anonymous demonstrations and candidate bits."""
from .claude_shared import jobs,case,textbits,SRC
from forma.paths import *
import subprocess,tempfile,shutil,sys,re
P=STATE/"luna-v1"
D=HOME/"results/luna-v1"
MODEL="gpt-6-luna"
GUIDE="""You are the test subject. Answer directly. Do not call tools, run code, use files, or delegate. Each independent case gives 32 examples followed by ? and 8 candidate inputs in order. Each example is a 22-digit binary string: 12 input bits, 8 effect bits, then two judgment bits (goal achieved and constraint preserved). The hidden deterministic rules differ across cases. Infer which candidate produces BOTH judgments 1. Exactly one is correct. Make a prediction even when uncertain.
Cases are grouped into numbered blocks of 10. For EACH block output one line with its three digit block ID then a space then exactly ten choices, one digit 1 to 8 per case in order. Example format: 000 2374815632. Give every block once. No prose or formatting."""
def request(batch):
    parts=[GUIDE]
    for i,(_,k,s)in enumerate(batch):
        x,z,r,q=case(k,s)[0]
        if i%10==0:parts.append(f"Block {i//10:03d}")
        parts.append(" ".join(textbits(a)+textbits(b)+textbits(c)for a,b,c in zip(x,z,r))+" ? "+" ".join(map(textbits,q)))
    parts.append("Now return exactly 64 lines for blocks 000 through 063. Each line contains its three-digit ID, a space, and ten choices from 1 to 8. No other text.")
    return "\n".join(parts)
def parse(s):
    out={}
    for line in s.strip().splitlines():
        m=re.fullmatch(r"\s*(\d{3})[\s:]+([1-8]{10})\s*",line)
        if m:
            i=int(m[1])
            out[i]=[0]*10 if i in out else list(map(int,m[2]))
    return sum((out.get(i,[0]*10)for i in range(64)),[])
def design():
    require(sha(HOME/"evaluation/shared_world.py")==read(SRC/"protocol.json")["files"]["evaluation/shared_world.py"],"generator changed")
    j=jobs()
    require(len(j)==len(set(i for i,*_ in j))==1280,"coverage")
    data=[request(j[i:i+640])for i in [0,640]]
    seal(D/"protocol.json",dict(version=sha(SRC/"protocol.json"),order=[i for i,*_ in j],
        model=MODEL,batch=640,effort="medium",guide=GUIDE,requests=[key(s)for s in data],
        scoring="one answer 1..8 per case. Invalid, missing or duplicated blocks count as failures. No retries for malformed answers."))
    return data
def submit(i,prompt):
    f=P/f"{i}.json"
    if f.exists():return
    args=[shutil.which("codex"),"exec","--ephemeral","--ignore-user-config","--ignore-rules",
        "--skip-git-repo-check","--sandbox","read-only","--model",MODEL,"--json",
        "-c",'model_reasoning_effort="medium"',"-c",'web_search="disabled"']
    for flag in ["apps","plugins","multi_agent","shell_tool","unified_exec"]:args+=["--disable",flag]
    with tempfile.TemporaryDirectory()as tmp:
        result=subprocess.run(args+["-"],cwd=tmp,input=prompt.encode(),capture_output=True,timeout=900)
    messages=[]
    usage=[]
    invalid=[]
    for line in result.stdout.splitlines():
        try:e=json.loads(line)
        except ValueError:continue
        if e.get("type")=="item.completed":
            v=e["item"]
            if v.get("type")=="agent_message":messages.append(v["text"])
            elif v.get("type")!="reasoning":invalid.append(v.get("type"))
        if e.get("type")=="turn.completed":usage.append(e.get("usage"))
        if e.get("type") in ("error","turn.failed"):print(str(e)[:200],flush=True)
    if result.returncode or not messages:
        print(result.returncode,result.stderr.decode(errors="replace")[:280],flush=True)
        raise RuntimeError("no response")
    seal(f,dict(request=key(prompt),model=MODEL,output=messages[-1],usage=usage,other=invalid))
    print(i,usage,invalid,sum(v>0 for v in parse(messages[-1])),flush=True)
def grade(data):
    files=[P/f"{i}.json" for i in range(2)]
    seal(D/"lock.json",dict(protocol=sha(D/"protocol.json"),outputs=[sha(f)for f in files]))
    choices=[]
    usage=[]
    for f,s in zip(files,data):
        r=read(f)
        require(key(s)==r["request"]and not r["other"]and r["model"]==MODEL,"invalid session")
        choices+=parse(r["output"])
        usage+=r["usage"]
    scores=[]
    for a,(i,k,s)in zip(choices,jobs(),strict=True):
        w=case(k,s)[1][1]
        scores.append(dict(index=i,domain=k,choice=a,correct=int(a>0 and w[a-1].all())))
    stats=dict(n=len(scores),valid=sum(v>0 for v in choices),correct=sum(r["correct"]for r in scores),
      domains={k:sum(r["correct"]for r in scores if r["domain"]==k)for k in sorted(set(r["domain"]for r in scores))})
    print(stats)
    seal(D/"scores.json",dict(stats=stats,usage=usage,ledger=scores,lock=sha(D/"lock.json")))
if __name__=="__main__":
    data=design()
    if sys.argv[1]=="run":
        for i,s in enumerate(data):submit(i,s)
    grade(data)

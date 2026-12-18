"""Data owner. Extract one-line behavioral changes from cached public histories."""
from forma.paths import *
import subprocess,ast,re,tokenize,io,random,secrets,sys
from concurrent.futures import ThreadPoolExecutor
P=STATE/"delta-v1"
D=HOME/"results/delta-v1"
BASE=STATE/"field/git"
def tokens(s):
    try:
        return [t.string for t in tokenize.generate_tokens(io.StringIO(s).readline)
                if t.type not in [tokenize.COMMENT,tokenize.NEWLINE,tokenize.NL,tokenize.ENDMARKER,tokenize.INDENT,tokenize.DEDENT]]
    except (SyntaxError,tokenize.TokenError):return []
def parse(line):
    s=line.strip()
    if not s or len(s)>160 or s.startswith(("#","@","import ","from ","class ","def ","assert ","'","\"")):return []
    try:t=ast.parse(s+("\n    pass"if s.endswith(":")else ""))
    except SyntaxError:return []
    if not any(isinstance(v,(ast.Call,ast.Compare,ast.Return,ast.BinOp,ast.Subscript,ast.BoolOp,ast.If,ast.UnaryOp))for v in ast.walk(t)):return []
    return tokens(s)
def get(repo):
    raw=subprocess.check_output(["git","--git-dir="+str(BASE/repo),"log","HEAD","--no-merges","--no-ext-diff",
        "--no-textconv","-U0","--format=ZZZ%H %s","--","*.py"],stderr=subprocess.DEVNULL)
    result=[]
    commit=path=None
    data=raw.decode("utf8","replace").splitlines()
    for i,line in enumerate(data):
        if line.startswith("ZZZ"):
            commit,_,title=line[3:].partition(" ")
        if line.startswith("+++ b/"):path=line[6:]
        if not path or re.search(r"test|example|fixture|docs?/|setup\.py|vendor",path,re.I):continue
        if not re.match(r"^@@ -\d+(,1)? \+\d+(,1)? @@",line):continue
        if i+2>=len(data):continue
        a,b=data[i+1:i+3]
        if not a.startswith("-")or not b.startswith("+"):continue
        x,y=parse(a[1:]),parse(b[1:])
        if not (3<=len(x)<=36 and 2<=len(y)<=36)or x==y:continue
        result.append(dict(repo=repo,commit=commit,path=path,before=x,after=y,fix=bool(re.search(
            r"\b(fix\w*|bug\w*|incorrect\w*|repair\w*|wrong|correct\w*|handle\w*|regression|avoid\w*|prevent\w*)\b",title,re.I))))
    return result
def canon(seq):
    names={}
    return [names.setdefault(t,len(names)) if t.isidentifier()and t not in ("return","if","else","or","not","and","is","True","False","None","in","while","for")else t for t in seq]
def main():
    repos=sorted(p.name for p in BASE.glob("*.git"))
    file=D/"split.json"
    if not file.exists():
        seed=secrets.randbits(51)
        random.Random(seed).shuffle(repos)
        seal(file,dict(seed=seed,train=repos[:15],validation=repos[15:18],test=repos[18:],owner=sha(__file__)))
    p=read(file)
    require(p["owner"]==sha(__file__),"owner changed")
    seen=set()
    meta={}
    with ThreadPoolExecutor(4)as pool:
        for split in ["train","validation","test"]:
            rows=[]
            for group in pool.map(get,p[split]):
                for v in group:
                    # No repeated normalized input across any partition.
                    sig=key(canon(v["before"]))
                    if sig in seen:continue
                    seen.add(sig)
                    rows.append(v)
            random.Random(p["seed"]+len(rows)).shuffle(rows)
            x=[r["before"]for r in rows]
            seal(P/f"{split}-inputs.json",x)
            seal(P/f"{split}-owner.json",rows)
            meta[split]=dict(n=len(rows),fix=sum(r["fix"]for r in rows),x=key(x),y=key(rows))
            print(split,meta[split],flush=True)
    seal(D/"archive.json",meta)
if __name__=="__main__":main()

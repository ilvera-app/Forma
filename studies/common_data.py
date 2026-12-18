"""Anonymous mixed classroom. No code or project names in training or prediction records."""
from .common_sources import *
from .focus_teacher import examples
from .focus_sources import LOCAL as P
from forma.concepts import value,same
from collections import Counter,defaultdict
import ast,warnings

def valid(x,y):
    if not 1<=len(x)<=4 or len(canonical([x,y]))>1800:return False
    for v in [*x,y]:
        value(v)
        if isinstance(v,(list,str))and len(v)>128:return False
        if type(v)in (float,int)and abs(v)>1.e15:return False
    return True

def classroom():
    tasks={}
    def add(rows):
        if len(rows)<3:return
        try:
            if not all(valid(x,y)for x,y in rows):return
        except (ValueError,TypeError,ArithmeticError):return
        chosen=sorted(rows,key=lambda t:key(["fit.1",t[0]]))[:8]
        if len({key(x)for x,y in chosen})!=len(chosen):return
        tasks[key(chosen)]=chosen
    for _,__,rows in examples():add(rows)
    before=read(P/"visible.json")
    for k,item in read(P/"later.json").items():add(before[k]+item["later"])
    before=read(P/"challenge.json")
    for k,item in read(P/"verification.json").items():add(before[k]+item["check"]+item["final"])
    print(len(tasks),sum(map(len,tasks.values())),seal(OUT/"classroom.json",dict(script=sha(__file__),
         contract=sha(HOME/"studies/INDUCE.md"),n=len(tasks),examples=seal(LOCAL/"fit.json",tasks))))

def parse(s):
    if isinstance(s,ast.Name)and s.id in ("true","false"):return s.id=="true"
    if isinstance(s,ast.List):return [parse(v)for v in s.elts]
    return ast.literal_eval(s)

def external():
    with zipfile.ZipFile(path(6))as z:
        records=defaultdict(list)
        for f in z.namelist():
            if not f.endswith(".md"):continue
            for line in z.read(f).decode("utf8").splitlines():
                try:
                    left,right=line.split(chr(8594),1)
                    call=ast.parse(left.strip(" *"+chr(96)),mode="eval").body
                    if call.keywords or not isinstance(call.func,ast.Name):continue
                    xs=[parse(v)for v in call.args];y=parse(ast.parse(right.strip(" *"+chr(96)),mode="eval").body)
                    if valid(xs,y):records[call.func.id].append([xs,y])
                except (ValueError,TypeError,SyntaxError,AttributeError,ArithmeticError):pass
        for name,rows in records.items():yield "practice",name,rows
    with zipfile.ZipFile(path(0))as z:
        for f in sorted(z.namelist()):
            if "/problems/"not in f or not f.endswith(".json"):continue
            item=json.loads(z.read(f));rows=[]
            for case in item["examples"]:
                try:
                    match=re.search(r"Input:\s*([^\n]+)\nOutput:\s*([^\n]+)",case["example_text"])
                    if not match:continue
                    call=ast.parse("test("+match[1].strip()+")",mode="eval").body
                    xs=[parse(v)for v in call.args]+[parse(t.value)for t in call.keywords]
                    y=parse(ast.parse(match[2].strip(),mode="eval").body)
                    if valid(xs,y):rows.append([xs,y])
                except (ValueError,TypeError,SyntaxError,AttributeError,ArithmeticError):pass
            yield "challenge",item["problem_slug"],rows

def split():
    warnings.simplefilter("ignore")
    fit=read(LOCAL/"fit.json")
    seen=set();blocked={key(r)for t in fit.values()for r in t};inputs={key(x)for t in fit.values()for x,y in t}
    visible={};held={};info=Counter()
    for repo,name,rows in external():
        info[repo+"_total"]+=1
        table={}
        for x,y in rows:
            if key(x)in table and not same(table[key(x)][1],y):break
            table[key(x)]=[x,y]
        else:
            rows=list(table.values())
            rows=[r for r in rows if key(r)not in blocked]
            if len(rows)<2 or len(set(len(x)for x,y in rows))!=1:continue
            sig=key(sorted(key(r)for r in rows))
            if sig in seen:continue
            seen.add(sig)
            i=key([repo,name])
            rows.sort(key=lambda t:key(["anon1",i,t[0]]))
            n=min(2,len(rows)-1)
            visible[i]=rows[:n]
            held[i]=dict(source=repo,name=name,rest=rows[n:],fresh=all(key(x)not in inputs for x,y in rows))
            info[repo+str(n)]+=1
    print(info,seal(OUT/"external.json",dict(script=sha(__file__),classroom=sha(OUT/"classroom.json"),
        archives={REPOS[i]:[zipfile.ZipFile(path(i)).comment.decode(),sha(path(i))]for i in [0,6]},stats=info,
        visible=seal(LOCAL/"visible.json",visible),held=seal(LOCAL/"held.json",held))))

if __name__=="__main__":
    if sys.argv[1]=="fit":classroom()
    else:split()

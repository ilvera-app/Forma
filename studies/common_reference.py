"""An external test owner, with no outputs to a fitting process."""
import ast,random,time,warnings
from collections import defaultdict,Counter
from forma import lab,concepts as c
from forma.reason import nearby
from .instruments import unwrap
from .common_sources import *

def implementations():
    catalog=defaultdict(list)
    for i in (1,2,4,5):
        with zipfile.ZipFile(path(i))as z:
            for file in z.namelist():
                if not file.endswith(".py"):continue
                try:tree=ast.parse(z.read(file))
                except (ValueError,TypeError,SyntaxError,UnicodeError):continue
                for stmt in tree.body:
                    if not isinstance(stmt,ast.FunctionDef)or stmt.decorator_list:continue
                    if ast.get_docstring(stmt) is not None:stmt.body=stmt.body[1:]
                    if not stmt.body:continue
                    text=ast.unparse(stmt)+"\n"
                    try:lab.limits(text,stmt.name)
                    except (ValueError,SyntaxError,RecursionError):continue
                    catalog[stmt.name].append((i,text))
    return catalog

def generate(label,shown,held):
    rng=random.Random(3017)
    known={key(x)for x,y in shown+held}
    samples=[]
    def add(x):
        if key(x)not in known:
            samples.append(x);known.add(key(x))
    cols=[]
    for col in zip(*(x for x,y in shown)):
        values=list(col)
        for v in col:
            values.extend(nearby(v))
            if type(v)is int:values.extend(rng.randint(-6,25)for _ in range(8))
            if type(v)is list:
                values.extend([rng.randint(-2,9)for _ in range(rng.randrange(1,8))]for _ in range(7))
                if v:values.append([v[-1],*v])
            if type(v)is str:values.extend(["".join(rng.choices("Abc 290",k=rng.randrange(9)))for _ in range(6)])
        cols.append(values)
    for _ in range(200):add([rng.choice(v)for v in cols])
    for x,y in shown:
        for j,v in enumerate(cols):
            for q in v:add(x[:j]+[q]+x[j+1:])
    return sorted(samples,key=lambda v:key([label,v]))[:38]

def main(part):
    warnings.simplefilter("ignore")
    methods=implementations()
    public=read(LOCAL/"visible.json");held=read(LOCAL/"held.json")
    record={};runs=[]
    ids=[k for k,item in held.items()if item["source"]=="practice"and len(public[k])==2]
    for k in sorted(ids)[part::2]:
        item=held[k];name=item["name"]
        group=methods[name]
        extra=generate(k,public[k],item["rest"])
        if len(set(j for j,t in group))<2 or not extra:continue
        cases=public[k]+item["rest"]
        xs=[x for x,y in cases]+extra
        typed=[[lab.literal(a)for a in x]for x in xs]
        responses,receipt=lab.execute([t for j,t in group],name,typed,mode="exact",exact_types=True)
        runs.append(receipt);accepted=[]
        for (i,t),r in zip(group,responses,strict=True):
            require(r.source==digest(t.encode())and key(r.calls)==key(typed),"Unexpected source")
            if len(xs)!=len(r.results):continue
            outcomes=[]
            for event in r.results:
                try:v=unwrap(event["value"])if event["ran"]else None
                except (ValueError,TypeError,KeyError,IndexError):v=None
                outcomes.append(v)
            if all(c.same(v,y)for v,(x,y)in zip(outcomes,cases)):
                accepted.append((i,r.source,outcomes[len(cases):]))
        if len(set(i for i,t,v in accepted))<2:continue
        answers=[]
        for j,x in enumerate(extra):
            values=[a[j]for i,t,a in accepted]
            if values[0]is not None and all(c.same(values[0],v)for v in values):answers.append([x,values[0]])
        if len(answers)<2:continue
        split=min(6,len(answers)//2)
        record[k]=dict(owners=[[i,t]for i,t,v in accepted],help=answers[:split],unseen=answers[split:])
    print(len(record),sum(len(v["unseen"])for v in record.values()),seal(OUT/f"owner-{part}.json",dict(
       sources={REPOS[i]:sha(path(i))for i in (1,2,4,5)},script=sha(__file__),data=sha(OUT/"external.json"),
       responses=seal(LOCAL/f"oracle-{part}.json",record),runs=runs)))
if __name__=="__main__":main(int(sys.argv[1]))

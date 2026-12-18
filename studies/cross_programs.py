"""Direct flat literal examples in Ramda. No JavaScript or third party execution."""
from .cross_descriptions import *
from collections import defaultdict, Counter
from forma.concepts import value,same
from . import outside_prior,outside_grade
from forma import apprentice as law


def lit(t):
    if isinstance(t,ast.Name) and t.id in ("true","false"):return t.id=="true"
    if isinstance(t,ast.List):return value([lit(a)for a in t.elts])
    return value(ast.literal_eval(t))


def prepare():
    require(sha(FILE)=="9ea3c28c7a126b9bf8e110fc7780f7c6e448f950ee889c1ee43d75704fc3a239","Archive changed")
    fit=read(TEST/"learn.json")
    excluded={norm(a)for a,b,c in fit}
    seen={key(sorted(key(w)for w in c))for a,b,c in fit}
    groups=defaultdict(dict);broken=set();counts=Counter()
    def observe(text):
        try:
            t=ast.parse(text.strip(),mode="eval").body
            if not isinstance(t,ast.Call)or ast.unparse(t.func)!="eq" or len(t.args)!=2:return
            op,expected=t.args
            if not isinstance(op,ast.Call) or not ast.unparse(op.func).startswith("R.") or op.keywords:return
            subject=op.func.attr
            args=[lit(x)for x in op.args]
            answer=lit(expected)
            if not 1<=len(args)<=4:return
            ix=subject,len(args)
            if key(args)in groups[ix]and not same(groups[ix][key(args)][1],answer):broken.add(ix)
            groups[ix][key(args)]=[args,answer]
        except (ValueError,TypeError,SyntaxError,KeyError,AttributeError):pass
    with zipfile.ZipFile(FILE)as bundle:
        for path in sorted(bundle.namelist()):
            if not re.match(r"[^/]+/(source|test)/\w+\.js$",path):continue
            for line in bundle.read(path).decode().splitlines():
                line=line.strip()
                if line.startswith("eq(R.")and line.endswith(");"):observe(line[:-1])
                if line.startswith("*")and "//=>" in line:
                    call,result=line[1:].split("//=>",1)
                    if call.strip().startswith("R."):observe("eq("+call.strip().rstrip(";")+", "+result.strip()+")")
    public={};future={}
    for subject in sorted(set(k for k,n in groups)):
        counts["with_examples"]+=1
        if norm(subject)in excluded:counts["name"]+=1;continue
        sizes=[(len(v),-n)for (k,n),v in groups.items()if k==subject and(k,n)not in broken]
        if not sizes or max(sizes)[0]<3:counts["few_or_conflicts"]+=1;continue
        count,neg=max(sizes)
        rows=sorted(groups[subject,-neg].values(),key=lambda z:key(["held-v1","ramda",subject,z[0]]))
        sig=key(sorted(key(w)for w in rows))
        if sig in seen:counts["duplicate"]+=1;continue
        seen.add(sig)
        pivot=max(2,min(10,count*2//3))
        token=key(["ramda",subject])
        public[token]=rows[:pivot]
        future[token]=dict(repo="ramda",name=subject,rows=rows[pivot:])
        counts["retained"]+=1
    print(counts,seal(RESULT/"data.json",dict(code=sha(__file__),source=sha(FILE),protocol=sha(HOME/"studies/CROSS_API.md"),
       observations=seal(CROSS/"visible.json",public),hidden=seal(CROSS/"reserved.json",future),counts=counts)))


def execute(cmd):
    outside_prior.TEST=outside_grade.TEST=CROSS
    outside_prior.OUT=outside_grade.OUT=RESULT
    if cmd=="prepare":prepare()
    elif cmd=="predict":
        fixed=read(OUT/"ranking.json")
        require(sha(TEST/"rank.npz")==fixed["model"],"Changed model")
        atomic(CROSS/"rank.npz",(TEST/"rank.npz").read_bytes())
        seal(RESULT/"ranking.json",dict(model=fixed["model"],original=sha(OUT/"ranking.json"),
             printer_revision="group boolean negation",runtime=sha(law.__file__)))
        outside_grade.predict()
    elif cmd=="grade":outside_grade.grade()
    else:outside_prior.predict(int(cmd))


if __name__=="__main__":execute(sys.argv[1])

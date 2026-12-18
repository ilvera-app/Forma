from __future__ import annotations
import re,sys,ast,zipfile,importlib.util,importlib.metadata
from forma.paths import *
from forma.transfer import language,phrase
from .outside import TEST,OUT
from .outside_words import strings

CROSS=TEST/"cross"
RESULT=OUT/"cross"
FILE=TEST/"inert/ramda.zip"
LEARN=("numpy","scipy","sklearn")
HELD=("networkx","sympy","ramda")


def norm(s):return re.sub(r"[^a-z0-9]","",s.lower())
def snake(t):return re.sub(r"(?<=[a-z])([A-Z])",r"_\1",t).lower()


def sanitize(name,body):
    body=body.split(">>>")[0].split("@")[0]
    body=re.split(r"\n\s*(?:[A-Z]\w+|Parameters|Returns|See Also|Examples)\s*\n\s*[-=]{3,}",body)[0]
    body=re.sub(r"\s+"," ",body.split("::")[0].strip())
    for word in (name,snake(name)):
        body=re.sub(r"\b"+re.escape(word)+r"\b","operation",body,flags=re.I)
    if len(body.split())>=3 and len(body)>=12:return body[:360]


def read_docs(project):
    if project=="ramda":
        require(sha(FILE)=="9ea3c28c7a126b9bf8e110fc7780f7c6e448f950ee889c1ee43d75704fc3a239","Archive changed")
        with zipfile.ZipFile(FILE)as bundle:
            for path in sorted(bundle.namelist()):
                match=re.match(r"[^/]+/source/([a-zA-Z]\w*)\.js$",path)
                if not match:continue
                raw=bundle.read(path).decode()
                blocks=re.findall(r"/\*\*(.*?)\*/",raw,re.S)
                if blocks:yield match[1],re.sub(r"(?m)^\s*\* ?", "",blocks[-1]),key(raw)
        return
    root=Path(importlib.util.find_spec(project).origin).parent
    for p in sorted(root.rglob("*.py")):
        if set(p.relative_to(root).parts)&{"tests","testing","benchmarks","examples","vendor"}or p.name.startswith("test_")or p.stat().st_size>500000:continue
        try:tree=ast.parse(p.read_bytes())
        except (ValueError,SyntaxError):continue
        for t in tree.body:
            if isinstance(t,ast.FunctionDef)and not t.name.startswith("_"):
                yield t.name,ast.get_docstring(t)or"",sha(p)


def prepare():
    prior={norm(a)for a,b,c in read(TEST/"learn.json")}
    reserved=set()
    report={}
    for project in (*HELD,*LEARN):
        records={};seen=set()
        for name,doc,source in read_docs(project):
            text=sanitize(name,doc)
            if not text or norm(name)in prior|reserved or name in records or text in seen:continue
            if len(name)<2 or not name.isidentifier():continue
            records[name]=(name,text,source);seen.add(text)
        group=sorted(records.values(),key=lambda x:key(["outside",project,x[0]]))
        if project in LEARN:group=group[:280]
        elif project!="ramda":group=group[:180]
        report[project]=dict(n=len(group),file=seal(CROSS/(project+".json"),group),
                version=("f4b2e35ff433e18c751326b82acc3c6ab3585e18"if project=="ramda"else
                    importlib.metadata.version("scikit-learn"if project=="sklearn"else project)))
        if project in HELD:reserved.update(norm(a)for a,b,c in group)
        print(project,len(group),flush=True)
    print(seal(RESULT/"sources.json",dict(groups=report,policy=sha(HOME/"studies/CROSS_API.md"),reader=sha(__file__))))


def signals(project):
    where=CROSS/(project+".json")
    require(sha(where)==read(RESULT/"sources.json")["groups"][project]["file"],"Missing inputs")
    model=language()
    values={}
    for name,text,source in read(where):
        for t in strings(snake(name),text):
            if key(t)not in values:values[key(t)]=phrase(t,model).tolist()
    print(project,seal(CROSS/(project+"-sensors.json"),values),flush=True)


if __name__=="__main__":
    if sys.argv[1]=="prepare":prepare()
    else:
        for p in sys.argv[1:]:signals(p)

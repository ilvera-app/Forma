"""Read inert direct comparisons only. Archive paths and task names never enter code prediction."""
from .focus_sources import *
from .cross_descriptions import norm,snake,CROSS,LEARN,HELD
from .outside import TEST
from .cross_programs import lit
from forma.concepts import same
from collections import Counter,defaultdict
import ast,warnings,math

POLICY=HOME/"studies/FOCUS.md"
def rationale(text,name,repo):
    if repo.endswith("underscore"):
        chunks=re.findall(r"(?m)(?:(?:^//.*\n)+)(?=export default)",text)
        if not chunks:return ""
        desc=chunks[0].replace("//"," ")
    else:
        chunks=re.findall(r"/\*\*(.*?)\*/",text,re.S)
        if not chunks:return ""
        desc=re.sub(r"(?m)^\s*\* ?", "",chunks[0]).split("@")[0]
    desc=desc.split(chr(96)*3)[0].split("Example:")[0]
    desc=" ".join(desc.split())
    desc=re.sub(re.escape(name), "operation",desc,flags=re.I)if len(name)>4 else re.sub(r"\b"+re.escape(name)+r"\b","operation",desc,flags=re.I)
    return desc[:420]if len(desc.split())>=3 else ""


def files(repo):
    with zipfile.ZipFile(path(repo))as z:
        for i in sorted(z.infolist(),key=lambda t:t.filename):
            filename=i.filename.split("/",1)[1]
            if not filename.endswith((".ts",".js",".cjs",".mjs"))or i.file_size>550000:continue
            yield filename,z.read(i).decode("utf8","replace")


def unpack(repo):
    docs={};groups=defaultdict(dict);bad=set();stats=Counter()
    for f,body in files(repo):
        if repo.startswith("toss/"):
            if not re.fullmatch(r"src/[\w-]+/\w+(\.spec)?\.ts",f):continue
            mode="case"if ".spec."in f else "desc"
        elif repo.startswith("remeda/"):
            if not re.fullmatch(r"packages/remeda/src/\w+(\.test)?\.ts",f):continue
            mode="case"if ".test."in f else "desc"
        elif repo.startswith("jash"):
            if not re.fullmatch(r"(test|modules)/\w+\.js",f):continue
            mode="case"if f.startswith("test/")else "desc"
        else:
            if not re.fullmatch(r"test/[\w-]+/index.cjs",f):continue
            mode="case"
        fileid=f.split("/")[-1].split(".")[0]
        if mode=="desc":
            if fileid.startswith("_"):continue
            desc=rationale(body,fileid,repo)
            if desc:docs[fileid]=desc
            continue
        if repo.startswith("angus"):
            names=set(re.findall(r"(?:var|const|let)\s+(\w+)\s*=\s*require\(['\"][^'\"]*packages/",body))
            tests=re.findall(r"(?ms)^[ \t]*t\.(?:deepEqual|equal|strictEqual)\((.{1,1500}?)\);",body)
        elif repo.startswith("jash"):
            tests=re.findall(r"(?ms)^[ \t]*assert\.(?:deepEqual|strictEqual)\((_.\w+\(.{0,1200}?)\);",body)
        else:
            tests=[a+", "+b for a,b in re.findall(r"(?ms)^[ \t]*expect\((\w+\([^;]{0,800}?\))\)\s*\.to(?:Equal|Be|StrictEqual)\(([^;]{0,600}?)\);",body)]
        for t in tests:
            stats["seen"]+=1
            if re.search(r"\\(?:u|x)|\b(?:nan|Infinity|undefined|null)\b",t):continue
            try:
                pair=ast.parse("check("+t+")",mode="eval").body
                if len(pair.args)<2 or pair.keywords:continue
                q=pair.args[0]
                if not isinstance(q,ast.Call)or q.keywords:continue
                ident=ast.unparse(q.func)
                if repo.startswith("jash"):
                    if not ident.startswith("_."):continue
                    ident=ident[2:]
                elif repo.startswith("angus"):
                    if ident not in names:continue
                elif ident!=fileid:continue
                xs=[lit(w)for w in q.args];y=lit(pair.args[1])
                if not 1<=len(xs)<=4 or len(canonical([xs,y]))>1800:continue
                if any(type(w)is float and not math.isfinite(w)for w in xs):continue
                i=ident,len(xs)
                if key(xs)in groups[i] and not same(groups[i][key(xs)][1],y):bad.add(i)
                groups[i][key(xs)]=[xs,y]
                stats["safe"]+=1
            except (TypeError,ValueError,AttributeError,IndexError,SyntaxError,KeyError,OverflowError):pass
    return docs,groups,bad,stats


def roster():
    warnings.simplefilter("ignore")
    fit=read(TEST/"learn.json")
    earlier={norm(name) for name,_,_ in fit}
    seen={key(sorted(key(w)for w in rows))for _,_,rows in fit}
    for t in (TEST,CROSS):
        past=read(t/"reserved.json")
        pub=read(t/"visible.json")
        for i,r in past.items():
            earlier.add(norm(r["name"]))
            seen.add(key(sorted(key(z)for z in r["rows"]+pub[i])))
    names=set(earlier)
    for project in (*LEARN,*HELD):
        names.update(norm(n)for n,_,_ in read(CROSS/(project+".json")))
    names.update(norm(n)for _,n,_ in read(TEST/"roles.json"))
    public={};future={};roles={};numbers={}
    for repo in PINS:
        docs,groups,bad,stats=unpack(repo)
        roles[repo]=sorted([[n,d,norm(n)not in names]for n,d in docs.items()],key=lambda t:key(t[0]))
        stats["roles"]=len(docs)
        for label in sorted({k for k,n in groups}):
            entries=[(len(v),-n)for (k,n),v in groups.items()if k==label and(k,n)not in bad]
            if not entries or max(entries)[0]<3:
                stats["few_or_conflict"]+=1;continue
            n,j=max(entries)
            table=list(groups[label,-j].values())
            sig=key(sorted(key(w)for w in table))
            if sig in seen:stats["duplicate"]+=1;continue
            seen.add(sig)
            i=key([repo,label,-j])
            table.sort(key=lambda t:key(["blind-v2",i,t[0]]))
            public[i]=table[:2]
            future[i]=dict(repo=repo,name=label,new=norm(label)not in earlier,later=table[2:])
            stats["retained"]+=1;stats["new"]+=norm(label)not in earlier
        print(repo,stats,flush=True)
        numbers[repo]=stats
    print(seal(OUT/"data.json",dict(version=PINS,files={r:sha(path(r))for r in PINS},summary=numbers,
        policy=sha(POLICY),script=sha(__file__),visible=seal(LOCAL/"visible.json",public),
        later=seal(LOCAL/"later.json",future),roles=seal(LOCAL/"roles.json",roles))))


if __name__=="__main__":
    import math
    roster()

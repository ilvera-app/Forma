"""Static call retrieval corpus. Parses source without importing it. No source text in packets."""
import ast,sys,sysconfig,random,re,zlib,hashlib
from collections import Counter,defaultdict
from pathlib import Path
from forma.paths import *

OUT=HOME/"results/retrieval/stdlib"
PACKAGES=("jax","fontTools","rich","mpmath","pydantic","huggingface_hub","narwhals","joblib","fsspec","pypdf","setuptools","pygments","pip","markdown_it","anyio","torchgen","httpx2")
FUN=(ast.FunctionDef,ast.AsyncFunctionDef)
WORD=re.compile(r"[A-Z]+(?=[A-Z][a-z]|\b)|[A-Z]?[a-z]+|[A-Z]{2,}")
def tok(s):
    return int.from_bytes(hashlib.blake2b(s.encode(),digest_size=8).digest(),"big")


def words(s):return {v.lower()for v in WORD.findall(s)if len(v)>1}


def files():
    parent=Path(sysconfig.get_paths()["stdlib"])
    for f in sorted(parent.glob("*.py")):
        yield "stdlib",f.stem,False,f
    for folder in sorted(parent.iterdir()):
        if not folder.is_dir() or folder.name in ("site-packages","__pycache__"):continue
        for f in sorted(folder.rglob("*.py")):
            if f.stat().st_size>1000000:continue
            parts=list(f.relative_to(parent).with_suffix("").parts)
            init=parts[-1]=="__init__"
            if init:parts.pop()
            yield parts[0],".".join(parts),init,f


def bindings(tree,mod,init):
    imports={}
    ambiguous=set()
    for node in tree.body:
        if isinstance(node,ast.Import):
            items=[(x.asname or x.name.split(".")[0],x.name if x.asname else x.name.split(".")[0])for x in node.names]
        elif isinstance(node,ast.ImportFrom):
            parts=mod.split(".") if init else mod.split(".")[:-1]
            head=(parts[:len(parts)-node.level+1] if node.level else [])+([node.module] if node.module else [])
            items=[(x.asname or x.name,".".join(head+[x.name]))for x in node.names if x.name!="*"]
        else:continue
        for name,value in items:
            if name in imports and imports[name]!=value:ambiguous.add(name)
            imports[name]=value
    return {k:v for k,v in imports.items()if k not in ambiguous}


def descendants(f):
    todo=list(f.body)
    for n in todo:
        if isinstance(n,(*FUN,ast.ClassDef,ast.Lambda)):continue
        yield n
        todo.extend(ast.iter_child_nodes(n))


def namepath(n):
    if isinstance(n,ast.Name):return [n.id]
    if isinstance(n,ast.Attribute):
        head=namepath(n.value)
        if head:return head+[n.attr]
    return []


def parse(package,mod,init,p):
    try:tree=ast.parse(p.read_bytes())
    except (SyntaxError,UnicodeError,ValueError):return []
    imports=bindings(tree,mod,init)
    result=[]
    defs=[(None,f)for f in tree.body if isinstance(f,FUN)]
    for c in tree.body:
        if isinstance(c,ast.ClassDef):
            defs.extend((c.name,f)for f in c.body if isinstance(f,FUN))
    for cls,f in defs:
        qual=".".join(x for x in (mod,cls,f.name) if x)
        nodes=list(descendants(f))
        names=[a.arg for a in f.args.posonlyargs+f.args.args+f.args.kwonlyargs]
        shadow=set(names)
        for n in nodes:
            if isinstance(n,ast.Name) and isinstance(n.ctx,ast.Store):shadow.add(n.id)
            if isinstance(n,(ast.Import,ast.ImportFrom)):
                shadow.update(x.asname or x.name.split(".")[0] for x in n.names)
        calls=[]
        identifiers=set(names)
        for n in nodes:
            if isinstance(n,ast.Name):identifiers.add(n.id)
            if isinstance(n,ast.Attribute):identifiers.add(n.attr)
            if not isinstance(n,ast.Call):continue
            path=namepath(n.func)
            if not path:continue
            root=path[0]
            if cls and len(path)==2 and root in ("self","cls") and names and names[0]==root:
                ref=mod+"."+cls+"."+path[1]
            elif root in shadow:continue
            elif root in imports:ref=".".join([imports[root]]+path[1:])
            elif len(path)==1:ref=mod+"."+root
            else:continue
            local=set()
            for a in n.args+[w.value for w in n.keywords]:
                for v in ast.walk(a):
                    if isinstance(v,ast.Name):local.add(v.id)
                    if isinstance(v,ast.Attribute):local.add(v.attr)
            kw={k.arg for k in n.keywords if k.arg}
            calls.append((ref,path,local,kw,len(n.args)))
        tokens=set()
        for v in identifiers:tokens.update(words(v))
        fingerprint=key(ast.dump(ast.Module(body=f.body,type_ignores=[]),include_attributes=False))
        result.append((package,mod,qual,f.name,cls,names,tokens,calls,fingerprint,len(nodes)))
    return result


def pack():
    hashes={}
    pool=[]
    for i,(pkg,mod,init,f) in enumerate(files()):
        hashes[mod]=sha(f)
        pool.extend(parse(pkg,mod,init,f))
        if i%1000==0:print(i,len(pool),flush=True)
    freq=Counter(r[2]for r in pool)
    eligible=[r for r in pool if freq[r[2]]==1 and r[-1]>=5]
    # Define roles before examining any retrieval performance. Exclude every caller from the library.
    targets=[r for r in eligible if tok("role32"+r[2])%100<65 and not r[3].startswith("__")]
    rng=random.Random(82039945)
    rng.shuffle(targets)
    target_ids={r[2]:i for i,r in enumerate(targets)}
    bodies={r[-2] for r in targets}
    docs=[]
    for pkg,mod,qual,name,cls,names,tokens,calls,fp,_ in targets:
        context=tokens|words(name)|words(cls or "")
        docs.append(dict(tokens=sorted(tok(t)for t in context),
                         length=len(names)-int(bool(names and names[0] in ('self','cls'))),params=sorted(tok(x) for x in names if x not in ("self","cls")),
                         links=sorted({target_ids[c[0]] for c in calls if c[0] in target_ids and c[0]!=qual})))
    stages=defaultdict(list)
    used=set()
    # Test callers have first claim on duplicates. No exact caller bodies cross any boundary.
    def stage(mod):
        j=tok("part31"+mod)%10
        return "test" if j<3 else "early" if j<6 else "late"
    for split in ("test","early","late"):
        for pkg,mod,qual,name,cls,names,tokens,calls,fp,_ in eligible:
            if stage(mod)!=split or qual in target_ids or fp in bodies or fp in used:continue
            refs={r[0]for r in calls if r[0] in target_ids}
            if not refs:continue
            used.add(fp)
            examples=[]
            for ref in sorted(refs):
                matches=[c for c in calls if c[0]==ref]
                remove=words(ref.split(".")[-1])
                for c in matches:
                    for part in c[1]:remove.update(words(part))
                own=(tokens|words(name)|words(cls or ""))-remove
                local=set()
                for w in matches[0][2]:local.update(words(w))
                context=sorted(target_ids[q]for q in refs if q!=ref)
                request=dict(arity=matches[0][4]+len(matches[0][3]),tokens=sorted(tok(t)for t in own),local=sorted(tok(t) for t in local-remove),
                    keywords=sorted(tok(v)for v in matches[0][3]),peers=context)
                if len(request["tokens"])>=2:
                    examples.append(dict(q=request,target=target_ids[ref]))
            if examples:
                # One held-out call per caller. No other question can reveal its answer.
                chosen=rng.choice(examples)
                stages[split].append(dict(package=pkg,file=tok(mod),caller=fp,**chosen))
    for split,rows in stages.items():
        rng.shuffle(rows)
        print(split,len(rows),sum(bool(r["q"]["peers"])for r in rows),len({r["target"]for r in rows}))
    print("definitions",len(docs),"files",len(hashes))
    data=dict(docs=docs,stages=stages)
    OUT.mkdir(parents=True,exist_ok=True)
    blob=zlib.compress(canonical(data),3)
    with (OUT/"corpus.z").open("xb")as f:f.write(blob)
    seal(OUT/"corpus.json",dict(files=hashes,source=sha(__file__),packet=digest(blob),definitions=len(docs),
         labels=key([t[2]for t in targets])))


if __name__=="__main__":pack()

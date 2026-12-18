"""Find an alternative that satisfies the stated fixed-point law while preserving old fixed points."""
from .relations import extract,resolve,investigate,evaluate
from forma.paths import require,key
from pathlib import Path
import ast,itertools,string,sys,json


def witness_probes(words):
    # A finite neighborhood, independent of reference patches, tests and application vocabulary.
    out=dict.fromkeys(words)
    for w in words:
        for alt in (w.lower(),w.upper(),w.title(),w.swapcase(),w.capitalize()):
            out[alt]=None
        for i,c in enumerate(w):
            for new in (c.swapcase(),""):
                out[w[:i]+new+w[i+1:]]=None
    return list(out)[:100]


def critic(before,after,law,anchors):
    values=witness_probes([law.seed,law.wanted,law.observed])
    for x,y in anchors:
        values.extend((x,y))
    values=list(dict.fromkeys(values))
    require(len(values)<=256,"Probe budget exceeded")
    f,g=evaluate([before,after],law.name,values)
    if any(len(z)!=len(values)or None in z for z in (f,g)):return dict(status="incomplete replay")
    old=dict(zip(values,f))
    new=dict(zip(values,g))
    # h(x)=x for an old fixed point and g(x) otherwise. Evaluate h as a rival, never as a patch.
    rival={x:x if old[x]==x else new[x]for x in values}
    for x,y in anchors:
        if new[x]!=y:return dict(status="anchor failed",input=x)
    next_inputs=list(dict.fromkeys(g+list(rival.values())))
    a,b=evaluate([before,after],law.name,next_inputs)
    if any(len(z)!=len(next_inputs)or None in z for z in (a,b)):return dict(status="incomplete second call")
    for x,y,z in zip(next_inputs,a,b):
        if x in new and (new[x]!=z or old[x]!=y):return dict(status="unstable observations")
        new[x]=z
        rival[x]=x if y==x else z
    failing=[x for x in values if new[new[x]]!=new[x]]
    if failing:return dict(status="law violated",input=failing[0])
    separate=[x for x in values if rival[x]!=new[x]]
    rival_ok=all(rival[rival[x]]==rival[x]for x in values)and all(rival[x]==y for x,y in anchors)
    out=dict(status="bounded only",probes=len(values),alternatives_checked=rival_ok,conflicts=len(separate))
    if rival_ok and separate:
        x=min(separate,key=lambda s:(len(s),s))
        out.update(status="needs evidence",input=x,previous=old[x],candidate=new[x],alternative=rival[x],
                   question=f"For {law.name}({x!r}), should the result stay {rival[x]!r} or change to {new[x]!r}?")
    return out


def preview(text,read_file):
    result=investigate(text,read_file)
    if not result.get("code"):return dict(status=result["status"],patch=None)
    law,=extract(text)
    path,source,fn=resolve(law,read_file)
    require(path==result["path"]and key(source)==result["source"],"Changed checkout")
    check=critic(ast.unparse(fn),result["code"],law,result["inferred"])
    return dict(status=check["status"]if check["status"]!="bounded only"else result["status"],
                law=result["law"],before=result["before"],stages=result["stages"],review=check,
                patch=result["patch"]if check["status"]=="bounded only" and result["status"]=="bounded preview" else None)


def local(root,text):
    root=Path(root).resolve(strict=True)
    def read_file(name):
        p=(root/name).resolve()
        require(p.is_relative_to(root),"Source outside root")
        if p.is_file():return p.read_text(encoding="utf-8")
    return preview(text,read_file)


if __name__=="__main__":
    print(json.dumps(local(sys.argv[1],Path(sys.argv[2]).read_text(encoding="utf-8")),indent=2))

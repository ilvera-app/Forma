"""Development follow-up. Lift a paired comparison over related inputs.
Only executable positive reference outcomes are anchors. No access to later sources."""
from .inquest import ast,copy,itertools,observe,judge,normalize,outcomes,collections
from .field_edits import offsets,bounds
from forma.paths import key

def contrasts(p):
    t=ast.parse(p["expr"],mode="eval").body
    if p["op"]!="same"or not isinstance(t,ast.Compare)or len(t.ops)!=1 or not isinstance(t.ops[0],ast.Eq):return
    tree=ast.parse(p["setup"])
    for node in ast.walk(tree):
        if not isinstance(node,(ast.List,ast.Tuple))or not 2<=len(node.elts)<=6:continue
        if not all(isinstance(v,ast.Constant)for v in node.elts):continue
        old=node.elts
        seen={ast.unparse(tree)}
        for size in range(1,len(old)+1):
            for seq in itertools.permutations(old,size):
                node.elts=list(seq)
                setup=ast.unparse(tree)
                node.elts=old
                if setup in seen:continue
                seen.add(setup)
                yield dict(p,setup=setup)

def isolate(files,pkt):
    """Split a default from user data when both use the same literal.
    Follow tuple slots from fallback expressions to identity checks."""
    literals={ast.dump(n)for s in (pkt["test"]["expr"],pkt["test"]["setup"])for n in ast.walk(ast.parse(s))if isinstance(n,ast.Constant)}
    hits=collections.defaultdict(set)
    for path,line in pkt["baseline"]["lines"]:hits[path].add(line)
    for path,lines in hits.items():
        src=files[path]
        pos=offsets(src)
        for f in ast.walk(ast.parse(src)):
            if not isinstance(f,ast.FunctionDef)or not any(f.lineno<=i<=f.end_lineno for i in lines):continue
            if any(isinstance(v,(ast.ClassDef,ast.FunctionDef,ast.AsyncFunctionDef))and v is not f for v in ast.walk(f)):continue
            uses=collections.defaultdict(list)
            guards=collections.defaultdict(list)
            def bind(t,d):
                if isinstance(t,ast.Name)and ast.dump(d)in literals:uses[t.id,ast.dump(d)].append(d)
                if isinstance(t,(ast.List,ast.Tuple))and isinstance(d,(ast.Tuple,ast.List))and len(t.elts)==len(d.elts):
                    for a,b in zip(t.elts,d.elts):bind(a,b)
            for n in ast.walk(f):
                if isinstance(n,ast.Assign)and len(n.targets)==1 and isinstance(n.value,ast.Call)and len(n.value.args)>=2:
                    bind(n.targets[0],n.value.args[-1])
                if isinstance(n,ast.Compare)and len(n.ops)==1 and isinstance(n.ops[0],(ast.Is,ast.IsNot))and isinstance(n.left,ast.Name):
                    guards[n.left.id,ast.dump(n.comparators[0])].append(n.comparators[0])
            first=int(ast.get_docstring(f)is not None)
            if first>=len(f.body)or f.body[first].lineno==f.lineno:continue
            at=bounds(src,pos,f.body[first])[0]
            indent=" "*f.body[first].col_offset
            newline="\r\n"if "\r\n"in src else "\n"
            name="_missing_value"
            while name in src:name+="_"
            for pair,checks in guards.items():
                if pair not in uses or not any(n.lineno in lines for n in checks):continue
                ranges=sorted(bounds(src,pos,n)for n in uses[pair]+checks)
                end=ranges[-1][1]
                updated=src[at:end]
                for a,b in reversed(ranges):updated=updated[:a-at]+name+updated[b-at:]
                updated=name+" = object()"+newline+indent+updated
                try:ast.parse(src[:at]+updated+src[end:])
                except SyntaxError:continue
                yield dict(edit=[path,at,end,updated],op="split fallback from data")

def reconsider(files,pkt,initial):
    p=pkt["test"]
    trials=list(itertools.islice(contrasts(p),36))
    observed=observe(files,trials)
    valid=[q for q,r in zip(trials,observed)if judge(q,r)in ("pass","fail")and r["phase"]=="value"]
    if not valid:return None
    tests=[p]+valid
    suite=tests+[c["test"]for c in pkt["controls"]]
    ideas=([initial]if initial and initial["edit"]else [])+list(itertools.islice(isolate(files,pkt),12))
    records=[]
    chosen=None
    for e,out in zip(ideas,outcomes(files,suite,ideas)):
        if not out or len(out)!=len(suite):continue
        hits=sum(judge(q,r)=="pass"for q,r in zip(tests,out))
        keep=all(normalize(r)==c["observed"]for r,c in zip(out[len(tests):],pkt["controls"]))
        records.append(dict(name=e["op"],hits=hits,controls=keep))
        if hits==len(tests)and keep and chosen is None:chosen=e
    return dict(n=len(tests),options=records,choice=chosen)

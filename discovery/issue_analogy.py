"""Post-diagnosis research. Recombine normalized receivers and predicate guards in traced routines."""
from discovery.field_think import outcomes,judge,normalize
from discovery.field_edits import offsets,bounds
from discovery.issue_inference import fragments
import ast,copy,collections,itertools,re

def strengthen(text,p):
    if p["op"]!="completes":return p
    values=[]
    for item in re.findall(r"(?im)^\s*#+\s*(?:expected|desired)[^\n]*\n\s*[\x60~]{3}[^\n]*\n([^\n]+)",text):
        try:values.append(ast.literal_eval(item.strip()))
        except Exception:continue
    if len(values)==1:return dict(p,op="equal",want=repr(values[0]))
    return p

def propose(files,packet):
    traces=collections.defaultdict(set)
    for path,line in packet["baseline"]["lines"]:traces[path].add(line)
    target=packet["test"]
    out={}
    for path,hit in traces.items():
        src=files[path]
        try:tree=ast.parse(src)
        except SyntaxError:continue
        pos=offsets(src)
        for f in ast.walk(tree):
            if not isinstance(f,ast.FunctionDef)or not any(f.lineno<=k<=f.end_lineno for k in hit):continue
            def offer(n,text,weight,name):
                a,b=bounds(src,pos,n)
                candidate=tuple((path,a,b,text))
                if candidate in out or text==src[a:b]:return
                try:ast.parse(src[:a]+text+src[b:])
                except SyntaxError:return
                out[candidate]=(weight,dict(edit=list(candidate),op=name))
            # Mine no-argument methods used on inputs, propagate the same conversion
            # to related receivers inside a conditional. Try shared and local scope.
            ops=collections.defaultdict(set)
            for n in ast.walk(f):
                if not isinstance(n,ast.Call)or n.args or n.keywords or not isinstance(n.func,ast.Attribute):continue
                source=n.func.value
                while isinstance(source,(ast.Call,ast.Subscript,ast.Attribute)):
                    source=source.func if isinstance(source,ast.Call)else source.value
                if isinstance(source,ast.Name)and not n.func.attr.startswith("_")and source.id!="self":
                    ops[source.id].add(n.func.attr)
            for n in ast.walk(f):
                if not isinstance(n,ast.If)or n.lineno not in hit:continue
                for name,methods in ops.items():
                    def matching(z):
                        return isinstance(z,ast.Attribute)and isinstance(z.value,ast.Name)and z.value.id==name
                    if not any(map(matching,ast.walk(n.test))):continue
                    for method in methods:
                        class Propagate(ast.NodeTransformer):
                            def visit_Attribute(self,t):
                                if matching(t)and t.attr!=method:
                                    t.value=ast.Call(ast.Attribute(t.value,method,ast.Load()),[],[])
                                return t
                        for candidate in [n,n.test]:
                            revised=Propagate().visit(copy.deepcopy(candidate))
                            indent=" "*candidate.col_offset
                            txt=ast.unparse(revised).replace("\n","\n"+indent)
                            offer(candidate,txt,6 if candidate is n else 4,"reuse receiver transform")
            # Lift local selection predicates over the original iterable.
            # Only reuse an existing rejection of the exception type requested.
            if target["op"]!="raises":continue
            reject=[v for v in ast.walk(f)if isinstance(v,ast.Raise)and v.exc is not None
                    and ast.unparse(v.exc).partition("(")[0].split(".")[-1]==target["want"]]
            for stmt in ast.walk(f):
                if not isinstance(stmt,ast.Assign)or stmt.lineno not in hit:continue
                for n in ast.walk(stmt.value):
                    if not isinstance(n,ast.Call) or not isinstance(n.func,ast.Name)or n.func.id!="filter"or len(n.args)!=2:continue
                    predicate,seq=n.args
                    if not isinstance(predicate,ast.Lambda)or len(predicate.args.args)!=1:continue
                    base=ast.unparse(predicate.body)
                    var=predicate.args.args[0].arg
                    for err in reject:
                        for agg,polarity in [("all","not "),("any","not ")]:
                            condition=polarity+agg+"(("+base+") for "+var+" in "+ast.unparse(seq)+")"
                            indent=" "*stmt.col_offset
                            a,b=bounds(src,pos,stmt)
                            text="if "+condition+":\n"+indent+"    "+ast.unparse(err)+"\n"+indent+src[a:b]
                            offer(stmt,text,(7 if agg=="all"else 4)+int(err.lineno>stmt.lineno),"lift rejection")
    return [v for _,v in sorted(out.values(),key=lambda z:-z[0])]

def attempt(files,text,pkt):
    goal=strengthen(text,pkt["test"])
    edits=propose(files,pkt)[:24]
    visible=[goal]+[c["test"]for c in pkt["controls"]]
    result=dict(n=len(edits),edit=None,op=None,goal=goal)
    for j in range(0,len(edits),6):
        group=edits[j:j+6]
        for edit,out in zip(group,outcomes(files,visible,group)):
            if not out or len(out)!=len(visible)or judge(goal,out[0])!="pass":continue
            if all(normalize(v)==c["observed"]for v,c in zip(out[1:],pkt["controls"])):
                result.update(edit=edit["edit"],op=edit["op"])
                return result
    return result

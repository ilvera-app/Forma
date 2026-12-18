"""Persistent evidence and procedure selection. No implementation access in example-only mode."""
from forma.paths import *
from .field_think import empty,update,rank_edits,choose
from .adaptive_bridge import solve
from .bridge import compile_python,plan
from .reason import identify
from collections import Counter,defaultdict
import ast,math,operator,itertools,difflib

def decode(rows):
    return [(ast.literal_eval(x),ast.literal_eval(y))for x,y in rows]
def signature(x):
    return type(x).__name__
def context(x):
    return ",".join(map(signature,x))

UNARY={"str":str,"int":int,"float":float,"bool":bool,"abs":abs,"len":len,"list":list,"tuple":tuple,
       "lower":str.lower,"upper":str.upper,"title":str.title,"strip":str.strip,"split":str.split,
       "capitalize":str.capitalize,"casefold":str.casefold,"isalpha":str.isalpha,"isdigit":str.isdigit,
       "reverse":lambda x:x[::-1],"head":lambda x:x[0],"last":lambda x:x[-1],
       "init":lambda x:x[:-1],"tail":lambda x:x[1:],"sorted":sorted,"min":min,"max":max,"sum":sum,
       "not":operator.not_,"round":round,"unique":lambda x:list(dict.fromkeys(x))}
def apply(y,op):
    k,*params=op
    if k in UNARY:return UNARY[k](y)
    if k=="add":return y+params[0]
    if k=="pre":return params[0]+y
    if k=="scale":return y*params[0]
    if k=="replace":return y.replace(*params)
    if k=="cut":return y.split(*params)
    if k=="join":return params[0].join(y)
    if k=="affix":
        a,b,left=params
        if left and y.startswith(a):return b+y[len(a):]
        if not left and y.endswith(a):return y[:len(y)-len(a)]+b
        return y
    raise ValueError(k)

def run_program(prog,x):
    tag=prog[0]
    if tag=="copy":return x[prog[1]]
    if tag=="compose":
        y=run_program(prog[1],x)
        return apply(y,prog[2])
    if tag=="relation":
        a,b=x[prog[2]],x[prog[3]]
        return {"equal":operator.eq,"plus":operator.add,"less":operator.lt,"minus":operator.sub}[prog[1]](a,b)
    if tag=="case":
        state=sum(int(bool(run_program(pred,x)))<<i for i,pred in enumerate(prog[1]))
        return run_program(prog[2][state],x)
    raise ValueError(tag)

def safe(p,x):
    try:
        v=run_program(p,x)
        if len(repr(v))<1200:return repr(v)
    except (ValueError,TypeError,ArithmeticError,LookupError,AttributeError):pass
    return None

def inferred(v,y):
    # Abstract a string alignment into a reusable transformation, with no row lookup.
    if type(v)is str and type(y)is str and v and v!=y:
        if y.startswith(v)and len(y)-len(v)<=4:yield ("add",y[len(v):])
        if y.endswith(v)and len(y)-len(v)<=4:yield ("pre",y[:-len(v)])
        for k,i,j,u,t in difflib.SequenceMatcher(None,v,y).get_opcodes():
            if k=="equal"or max(j-i,t-u)>4 or i==0 and j==len(v):continue
            if j>i:
                yield ("replace",v[i:j],y[u:t])
                if i==0 or j==len(v):yield ("affix",v[i:j],y[u:t],i==0)
    if type(v)in (int,float)and type(y)in (int,float)and y!=v:
        if abs(y-v)<=1000:yield ("add",y-v)
        if v and 0<abs(y/v)<=10000:
            f=y/v
            yield ("scale",int(f)if f.is_integer()else f)

def prims(v):
    yield from ((name,)for name in UNARY)
    if type(v)is str:
        for c in sorted({c for c in v if not c.isalnum()})[:8]:
            yield ("cut",c)
            yield ("replace",c,"")
    if type(v)in (list,tuple):
        for c in (""," ","-","_",","):yield ("join",c)

def hypotheses(rows,archive,prior):
    args,y=zip(*rows)
    n=len(args[0])
    goal=tuple(map(repr,y))
    bank={}
    def add(p,cost):
        sig=tuple(safe(p,x)for x in args)
        if all(v is None for v in sig):return
        if sig not in bank or bank[sig][0]>cost:bank[sig]=(cost,p)
    for j in range(n):add(("copy",j),1)
    for i,j in itertools.permutations(range(n),2):
        for name in ("equal","plus","less","minus"):add(("relation",name,i,j),2)
    for slot in archive:
        if slot["shape"]==context(args[0]):add(slot["program"],max(1.05,2.4-slot["credit"]*.12))
    processed=set()
    for depth in range(3):
        ranked=sorted(bank.items(),key=lambda z:(-sum(a==b for a,b in zip(z[0],goal)),z[1][0],key(z[1][1])))
        for sig,(cost,p)in ranked[:40]:
            if sig in processed or None in sig:continue
            processed.add(sig)
            vals=[ast.literal_eval(v)for v in sig]
            ops=set(prims(vals[0]))
            for a,b in zip(vals,y):ops.update(inferred(a,b))
            for op in sorted(ops,key=repr):
                if op[0]=="scale"and not all(type(v)in (float,int)for v in vals):continue
                if op[0]=="join"and not all(isinstance(v,(list,tuple))for v in vals):continue
                tax=sum(len(str(k))for k in op[1:])*.15
                bonus=min(.20,math.log1p(prior.get(op[0],0))*.03)
                add(("compose",p,op),cost+1+tax-bonus)
    # Find sparse predicates separating examples that require different programs.
    # A branch needs at least two observations and cannot store a case table.
    ranked=sorted(bank.items(),key=lambda z:(-sum(a==b for a,b in zip(z[0],goal)),z[1][0]))
    tests=[]
    for sig,(c,p)in sorted(bank.items(),key=lambda z:z[1][0]):
        if None in sig:continue
        bits=tuple(int(bool(ast.literal_eval(v)))for v in sig)
        if 2<=sum(bits)<=len(bits)-2 and bits not in [q[0]for q in tests]:tests.append((bits,p))
        if len(tests)==12:break
    if tests and goal not in bank:
        xs=[sum(b[i]<<j for j,(b,p)in enumerate(tests))for i in range(len(rows))]
        for sig,(c,p)in ranked[:12]:
            correct=[int(a==b)for a,b in zip(sig,goal)]
            if min(sum(correct),len(rows)-sum(correct))<2:continue
            for ids in identify([(xs,correct)])[0][:8]:
                if len(ids)>2 or max(ids)>=len(tests):continue
                states=[sum(((x>>j)&1)<<i for i,j in enumerate(ids))for x in xs]
                parts=[]
                for k in range(1<<len(ids)):
                    at=[i for i,s in enumerate(states)if s==k]
                    if len(at)<2:break
                    choices=[(cost,q)for s,(cost,q)in ranked if all(s[i]==goal[i]for i in at)]
                    if not choices:break
                    parts.append(min(choices,key=lambda a:a[0]))
                if len(parts)==1<<len(ids):
                    add(("case",[tests[j][1]for j in ids],[q for cost,q in parts]),3+sum(cost for cost,q in parts))
    return bank,goal

class ProjectMind:
    def __init__(self,state=None):
        self.state=state or dict(edit=empty(),library=[],prior={},episodes=0)
    def remember(self,p):
        c=self.state["prior"]
        if p[0]=="compose":
            k=p[2][0]
            c[k]=c.get(k,0)+1
            self.remember(p[1])
    def encounter(self,evidence,learn=True):
        # Dispatch on available evidence only, without receiving a task label or repository identity.
        if callable(evidence.get("observe")):
            return self.reason("probe",(evidence["observe"],evidence["width"],evidence.get("seed",0)),learn)
        if "visible" in evidence:
            return self.reason("examples",evidence["visible"],learn)
        if "episode" in evidence:
            return self.reason("report",(evidence["episode"],evidence["files"],evidence["packet"],evidence.get("cache",{})),learn)
        return dict(program=None,reason="unresolved evidence")
    def reason(self,kind,data,learn=True):
        if kind=="report":
            i,files,packet,cache=data
            trials=rank_edits(i,files,packet,self.state["edit"])[:48]if packet["sample"]else []
            answer=choose(files,packet,trials,cache)
            if learn:self.state["edit"]=update(self.state["edit"],packet,answer["trace"])
        elif kind=="probe":
            probe,width,seed=data
            result=solve(probe,seed,width)
            answer=dict(result=result,source=compile_python(result["model"])if result["release"]else None)
        elif kind=="examples":
            rows=decode(data)
            prior=Counter(self.state["prior"])
            for form,count in self.state["edit"]["forms"].items():
                prior[form.split("(")[0].split(".")[-1]]+=count
            lib=self.state["library"]
            # Use only visible data for an internal teacher challenge.
            support,teacher=rows[:-1],rows[-1]
            bank,g=hypotheses(support,lib,prior)
            check=bank.get(g)
            tested=bool(check and safe(check[1],teacher[0])==repr(teacher[1]))
            all_programs,g=hypotheses(rows,lib,prior)
            best=all_programs.get(g)
            answer=dict(program=best[1]if best else None,teacher_ok=tested,alternatives=len(all_programs))
            if learn:
                for record in lib:
                    if record["shape"]==context(rows[0][0]):
                        record["credit"]+=1 if all(safe(record["program"],x)==repr(y)for x,y in rows)else -0.5
                if best and tested:
                    self.remember(best[1])
                    lib.append(dict(shape=context(rows[0][0]),program=best[1],credit=1))
                self.state["library"]=sorted(lib,key=lambda r:-r["credit"])[:64]
        else:raise ValueError("unknown input interface")
        if learn:self.state["episodes"]+=1
        return answer

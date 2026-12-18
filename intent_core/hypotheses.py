"""Candidate contracts with separate evidence for reported and desired effects."""
from .readout import *
from .algebra import make,semantic,SUBSTANTIVE
from .guest import validate
from . import prior
import itertools,collections

EXP=re.compile(r"\b(?:expected(?:\s+(?:result|behavior|output|value|outcome|behaviour))?|should(?:\s+(?:be|return|give|produce|output))?|desired(?: output)?|want(?:ed)?)\s*(?:is|to be|:|=|->)?\s*",re.I)
GOOD=re.compile(r"\b(?:works|good|fine|correct|okay|as expected|correctly|ok)\b",re.I)
REL=re.compile(r"\b(?:same|equal|equivalent|equivalence|consistent|identical|consistency|unchanged|differs?|different|unexpected|should match|instead)\b",re.I)
HARD_NEG=re.compile(r"\b(?:wrong|bad|incorrect|unexpected|broken|inconsistent|fails?|buggy|invalid output)\b",re.I)


def positive_literals(text):
    seen=set()
    for m in EXP.finditer(text):
        suffix=text[m.end():m.end()+250].strip(" \r\n\t:>*#")
        if not suffix:continue
        if suffix.startswith(chr(96)*3):continue
        v=suffix.splitlines()[0].strip()
        candidates=[v]
        if v.startswith(chr(96))and chr(96)in v[1:]:candidates.append(v[1:].split(chr(96))[0])
        candidates.extend(re.findall(r"^((?:'[^']*'|\"[^\"]*\"|True|False|None|-?\d+(?:\.\d+)?))(?=[.,!;\s]|$)",v))
        for word in candidates:
            ok,x=parse_lit(word.strip(" ."))
            if ok and repr(x)not in seen:
                seen.add(repr(x))
                yield x
                break


def expectation_error(text):
    choices=[]
    for m in ASKERR.finditer(text):
        scope=text[max(0,m.start()-30):m.end()]
        if re.search(r"instead of (?:rais|throw)",m[0],re.I)or NOERR.search(scope)or re.search(r"\b(?:not|never|doesn't|shouldn't)\b",m[0],re.I):continue
        v=m[1]
        if ERROR.fullmatch(v):choices.append(v)
    return list(dict.fromkeys(choices))


def asserted(s):
    return isinstance(ast.parse(s,mode="eval").body,(ast.Compare,ast.BoolOp,ast.UnaryOp))


def safe_event(e,index):
    try:
        validate(e.setup,e.expr,index[0])
        return True
    except (ValueError,TypeError,RecursionError,SyntaxError,OverflowError):return False


def usable_expr(e):
    node=ast.parse(e.expr,mode="eval").body
    return not isinstance(node,ast.Call)or bool(node.args or node.keywords or isinstance(node.func,ast.Attribute)or e.is_assert or e.output)


def issue_plans(text,index):
    eventlist=[v for v in events(text,index)if safe_event(v,index)]
    errors=set(ERROR.findall(text))
    asks=expectation_error(text)
    wants=list(positive_literals(text))
    faulty=bool(HARD_NEG.search(text[:180])or re.search(r"\b(?:bug|issue|error|fails|broken|unexpected|should|invalid|instead|incorrect|wrong)\b",text,re.I))
    for e in eventlist:
        env,x=e.setup,e.expr
        pos=e.index
        def emit(op,want,score,note):
            return make(env,x,op,want,pos,score,note)
        if e.is_assert:
            yield emit("predicate",True,100,"explicit assertion")
        local=e.comment+" "+e.output[:200]
        if e.role==1 and asserted(x)and not e.is_assert:
            yield emit("predicate",True,84,"expected predicate")
        if asserted(x)and re.search(r"\bFalse\b",local)and HARD_NEG.search(local):
            yield emit("predicate",True,86,"false comparison marked wrong")
        if asserted(x)and re.search(r"\bTrue\b",local)and HARD_NEG.search(local):
            yield emit("predicate",False,86,"true comparison marked wrong")
        if not usable_expr(e):continue
        for expected in positive_literals(e.comment):
            yield emit("equal",expected,94,"inline expectation")
        if len(wants)==1 and (len(eventlist)<=7 or e.kind!="inline"):
            yield emit("equal",wants[0],66,"single stated expected value")
        if e.output:
            ok,val=parse_lit(e.output.splitlines()[0].split(" #")[0])
            if ok and e.role==1 and not NEG.search(e.comment):
                yield emit("equal",val,91,"expected transcript")
            if ok and (e.role==-1 or HARD_NEG.search(local))and not GOOD.search(e.comment):
                yield emit("exclude",val,45,"reported bad output")
        if "raises("in e.comment:
            for err in ERROR.findall(e.comment):yield emit("raises",err,94,"explicit raises context")
        if len(asks)==1 and e.role!=1:
            yield emit("raises",asks[0],76,"requested exception")
        if not errors and re.search(r"crash(?:es|ed|ing)?|unexpected exception|should not (?:fail|raise)",text,re.I):
            yield emit("completes","*",40,"reported crash")
        for err in sorted(errors-set(asks)):
            if err in e.output or err in e.comment:
                yield emit("completes",err,77 if not asks else 37,"inline reported exception")
            elif len(errors)<=3 and (faulty or "Traceback" in text or NOERR.search(text)):
                yield emit("completes",err,55,"reported exception")
    # Implications bind a necessary precondition to a second observation in the same scope.
    for m in re.finditer(r"\x60([^\n\x60]+)\x60\s+(whenever|if|implies|when)\s+\x60([^\n\x60]+)\x60",text,re.I):
        a,b=(m[1],m[3])if m[2].lower()=="implies"else(m[3],m[1])
        try:
            if not asserted(a)or not asserted(b):continue
            for ev in eventlist:
                if ev.expr in (normalize(a),normalize(b)):
                    yield make(ev.setup,f"({a}, {b})","implication",True,m.start(),105,"conditional relation")
        except (ValueError,SyntaxError,RecursionError):pass
    # A working observation can witness a violated equivalence, even without a literal result.
    for a,b in itertools.combinations(eventlist[:22],2):
        if a.setup!=b.setup or a.expr==b.expr:continue
        positive_a=bool(GOOD.search(a.comment))or a.role==1
        positive_b=bool(GOOD.search(b.comment))or b.role==1
        shared=set(CALL.findall(a.expr))&set(CALL.findall(b.expr))
        signal=REL.search(text[:400])or re.search(r"\b(?:same|equivalent|identical)\b",text[max(0,min(a.index,b.index)-50):max(a.index,b.index)+300],re.I)
        if shared and ((positive_a!=positive_b and (a.output or b.output or signal))or (signal and
              len(eventlist)<=6 and a.output and b.output)):
            if a.kind=="inline"or b.kind=="inline":continue
            p,q=(a,b)if positive_a else (b,a)
            yield make(p.setup,f"({p.expr}) == ({q.expr})","same",True,p.index,
                       80 if positive_a!=positive_b else 44,"contrast with working case"if positive_a!=positive_b else "inferred equivalence")
    return


def pairs(text,index):
    # An expected output block can label a non-Python input. Never assume unlabeled output is correct.
    raw=[(pos,lang,b,scope(text,pos))for pos,lang,b in blocks(text)if lang not in ("inline","prompt","line")and len(b)<=1800]
    for j,(pos,lang,b,pre) in enumerate(raw):
        if polarity(pre[-140:])!=1 or FIX.search(pre[-80:]):continue
        expected=b.strip("\n")
        if re.search(r"->|:\s*(?:Union|List|Optional|Dict|str|int)\b",expected):continue
        if not expected or "Traceback"in b or b.lstrip().startswith(">>>"):continue
        if lang in ("py","python")and any(isinstance(n,(ast.Import,ast.ImportFrom,ast.Assign,ast.Assert))for n in parse_nodes(b)):continue
        ok,y=parse_lit(expected)
        if not ok:y=expected
        for ev in events(text,index):
            if ev.index>=pos or ev.kind=="inline"or not safe_event(ev,index)or not usable_expr(ev):continue
            yield make(ev.setup,ev.expr,"equal",y,pos,73,"desired block")
def proposals(brief,files):
    text=clean(brief)
    index=repository(files)
    scores=prior.predict(text)
    chosen={}
    from .relational import laws
    examples=list(issue_plans(text,index))+list(laws(text,index))
    from forma.intent import public_examples
    for j,(name,args,y) in public_examples(text):
        expr=name+"("+", ".join(repr(x)for x in args)+")"
        node=ast.parse(expr,mode="eval").body
        env=arrange([],node,index)
        if "assert "in text.splitlines()[j-1] or " -> "in text.splitlines()[j-1] or " => "in text.splitlines()[j-1]:
            examples.append(make(env,expr,"equal",y,j,98,"direct example"))
        else:examples.append(make(env,expr,"equal",y,j,0,"literal baseline only"))
    from .ports import infer
    examples.extend(infer(text,files,index))
    examples.extend(pairs(text,index))
    for p in examples:
        try:validate(p["setup"],p["expr"],index[0])
        except (SyntaxError,ValueError,TypeError,RecursionError):continue
        score=max([scores.get(n,0.)for n in CALL.findall(p["expr"])]+[0.])
        p["salience"]=int(round(score*1000))
        ident=semantic(p)
        if ident not in chosen or chosen[ident]["weight"]<p["weight"]:chosen[ident]=p
    return sorted(chosen.values(),key=lambda p:(-p["weight"],p["origin"],key(semantic(p))))[:36]

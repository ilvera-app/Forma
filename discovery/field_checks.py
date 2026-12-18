"""Compile independent concrete claims already present in repository source and documentation."""
import doctest,re,ast,collections,itertools
from intent_core.readout import repository,arrange,parse_nodes
from intent_core.algebra import make,semantic
from intent_core.guest import validate
from forma.paths import key

def claims(files,only=None):
    idx=repository(files)
    seen=set()
    def attempt(st,x,path,expect=None):
        try:
            if len(ast.unparse(x))>500:return
            setup=arrange(st,x,idx)
            if expect is not None:p=make(setup,ast.unparse(x),"equal",expect[0],0,90,"transcript")
            else:p=make(setup,ast.unparse(x),"predicate",True,0,90,"project assertion")
            validate(p["setup"],p["expr"],idx[0])
            tag=semantic(p)
            if tag in seen:return
            seen.add(tag)
            yield dict(p,path=path)
        except (ValueError,TypeError,SyntaxError,RecursionError,IndexError,AttributeError):pass
    for path,s in sorted(files.items()):
        if only is not None and path not in only:continue
        if not path.endswith(".py") or len(s)>400000:continue
        if "test"not in path.lower()and ">>>"not in s:continue
        try:tree=ast.parse(s)
        except (SyntaxError,ValueError,RecursionError):continue
        top=[n for n in tree.body if isinstance(n,(ast.ImportFrom,ast.Import,ast.Assign))]
        for fn in ast.walk(tree):
            if isinstance(fn,ast.FunctionDef)and fn.name.startswith("test"):
                before=top.copy()
                for n in fn.body:
                    if isinstance(n,ast.Assert):yield from attempt(before,n.test,path)
                    elif isinstance(n,ast.Expr)and isinstance(n.value,ast.Call):
                        c=n.value
                        if isinstance(c.func,ast.Attribute)and c.func.attr in ("assertEqual","assertEquals","assertTrue","assertFalse","assertIsNone","assertIsNotNone","assertNotEqual")and c.args:
                            k=c.func.attr
                            if k in ("assertEqual","assertEquals","assertNotEqual")and len(c.args)>=2:
                                x=ast.Compare(left=c.args[0],ops=[ast.NotEq()if k=="assertNotEqual"else ast.Eq()],comparators=[c.args[1]])
                            elif k in ("assertTrue","assertFalse"):x=c.args[0]if k=="assertTrue"else ast.UnaryOp(op=ast.Not(),operand=c.args[0])
                            elif k.endswith("None"):x=ast.Compare(left=c.args[0],ops=[ast.IsNot()if k=="assertIsNotNone"else ast.Is()],comparators=[ast.Constant(None)])
                            else:continue
                            yield from attempt(before,x,path)
                    if isinstance(n,(ast.ImportFrom,ast.Import,ast.Assign,ast.AnnAssign)):before.append(n)
            if not isinstance(fn,(ast.Module,ast.ClassDef,ast.FunctionDef)):continue
            doc=ast.get_docstring(fn)or ""
            if ">>>"not in doc:continue
            try:examples=doctest.DocTestParser().get_examples(doc)
            except ValueError:continue
            st=[]
            for e in examples:
                ns=parse_nodes(e.source)
                if len(ns)!=1:continue
                n=ns[0]
                if isinstance(n,(ast.Assign,ast.ImportFrom,ast.Import)):st.append(n)
                elif isinstance(n,ast.Expr)and e.want and not e.exc_msg:
                    try:value=ast.literal_eval(e.want.strip())
                    except (ValueError,TypeError,RecursionError,SyntaxError):continue
                    yield from attempt(st,n.value,path,[value])

def controls(files,p,n=8):
    terms=set(re.findall(r"\b\w+\b",p["expr"]+" "+p["setup"]))
    def rank(q):
        return (-len(terms&set(re.findall(r"\b\w+\b",q["expr"]+" "+q["setup"]))),key(semantic(q)))
    return sorted((q for q in claims(files)if (q["expr"],q["setup"])!=(p["expr"],p["setup"])),key=rank)[:n]

"""Learn preference from paired examples, with no evaluator or code execution at inference."""
import ast, io, tokenize, re, math, keyword
from collections import Counter
import numpy as np
from sklearn.linear_model import LogisticRegression


def words(s):
    return set(re.findall(r'[a-z][a-z0-9]+',s.replace('_',' ').lower()))


def structural(code,prompt):
    lines=code.splitlines()
    non=[s for s in lines if s.strip()] or ['']
    n=len(non)
    tokens=[]
    try:
        for t in tokenize.generate_tokens(io.StringIO(code).readline):
            tokens.append(t)
    except (tokenize.TokenError,SyntaxError,ValueError,RecursionError):pass
    count=Counter(t.type for t in tokens)
    ids=[t.string for t in tokens if t.type==tokenize.NAME and not keyword.iskeyword(t.string)]
    terms=words(prompt)
    body=words(code)
    names=words(' '.join(ids))
    count_tokens=max(len(tokens),1)
    avg=lambda seq:float(np.mean(seq)) if len(seq) else 0.
    indices=[len(l)-len(l.lstrip()) for l in non]
    s=dict(lines=math.log1p(n),length=math.log1p(len(code)),mean_width=avg(list(map(len,non))),
           long_lines=sum(len(l)>88 for l in non)/n,blank=1-n/max(1,len(lines)),
           comment_rate=count[tokenize.COMMENT]/n,commented=float(count[tokenize.COMMENT]>0),
           unique_names=math.log1p(len(names)),repeated=1-len(set(ids))/max(1,len(ids)),
           identifier_size=avg(list(map(len,ids))),single=avg([len(w)==1 for w in ids]),
           private=avg([w.startswith('_') for w in ids]),snake=avg(['_' in w for w in ids]),
           literals=count[tokenize.STRING]/count_tokens,numbers=count[tokenize.NUMBER]/count_tokens,
           operators=count[tokenize.OP]/count_tokens,max_indent=max(indices)/4,
           indentation=avg(indices)/4,inconsistent=sum(v%4!=0 for v in indices)/n,
           text_recall=len(terms&body)/max(len(terms),1),name_recall=len(terms&names)/max(len(terms),1),
           text_precision=len(terms&body)/max(len(body),1),name_precision=len(terms&names)/max(len(names),1),
           quoted_fit=0.,parse=0.,docstrings=0.,annotations=0.,depth=0.,examples=0.,unresolved=0.)
    quoted=set(re.findall(r'[\x60]([a-zA-Z_]\w*)',prompt))
    if quoted:s['quoted_fit']=len(quoted&set(ids))/len(quoted)
    try:
        tree=ast.parse(code)
    except (ValueError,SyntaxError,RecursionError,OverflowError):
        tree=None
    tally=Counter()
    if tree:
        s['parse']=1.
        stack=[(tree,0)]
        while stack:
            node,d=stack.pop()
            s['depth']=max(s['depth'],d)
            tally[type(node).__name__]+=1
            if isinstance(node,(ast.FunctionDef,ast.ClassDef,ast.AsyncFunctionDef,ast.Module)):
                s['docstrings']+=int(ast.get_docstring(node) is not None)
            if isinstance(node,ast.arg):s['annotations']+=int(node.annotation is not None)
            if isinstance(node,ast.Constant) and node.value is Ellipsis:s['unresolved']+=1
            if isinstance(node,ast.Assert):s['examples']+=1
            stack.extend((child,d+1) for child in ast.iter_child_nodes(node))
    for k in ('FunctionDef','AsyncFunctionDef','ClassDef','Return','Call','If','IfExp','For','While',
              'Try','Raise','Import','ImportFrom','With','Dict','List','Assign','AnnAssign','ListComp',
              'DictComp','GeneratorExp','Lambda','Pass','Break','BoolOp','Attribute','Subscript'):
        s[k]=math.log1p(tally[k])
    return s


def vector(d):
    return np.array([d[k] for k in sorted(d)],dtype=float)


def array(items):
    return np.stack([vector(x) for x in items])


def fit(a,b,y,reg=.04):
    pool=np.vstack([a,b])
    mu=pool.mean(0)
    scale=pool.std(0)
    scale[scale<1e-6]=1.
    x=((a-b)/scale).clip(-4,4)
    lr=LogisticRegression(C=reg,fit_intercept=False,max_iter=500,tol=1e-8)
    lr.fit(x,y)
    winners=np.where(np.asarray(y)[:,None].astype(bool),a,b)
    return dict(weight=lr.coef_[0].tolist(),mu=mu.tolist(),scale=scale.tolist(),
                norm=np.median(pool,axis=0).tolist(),winner=winners.mean(0).tolist())


def margin(model,a,b):
    scale=np.array(model['scale'])
    delta=((a-b)/scale).clip(-4,4)
    return float(np.dot(model['weight'],delta))


def distance(model,x,target):
    return float(np.linalg.norm(((x-target)/np.array(model['scale'])).clip(-4,4)))


def code_signals(left,right):
    # These are observed syntactic/readability and lexical signals, not verification.
    def craft(row):
        return row['parse']-.2*row['long_lines']-.2*row['inconsistent']-.2*row['unresolved']
    def relevance(row):
        return row['name_recall']+row['quoted_fit']
    return dict(craft=craft(left)-craft(right),fit=relevance(left)-relevance(right))

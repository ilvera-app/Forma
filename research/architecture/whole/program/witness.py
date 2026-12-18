"""A bounded complete equivalence check for non-null single-table plans. No source interpreter."""
from dataclasses import dataclass
import math,re,sqlite3
# Ordinary grouping or grouped hundreds of thousands. Deliberately reject lists or malformed groups.
NUM=re.compile(r'[+-]?(?:(?:\d+|\d{1,3}(?:,\d{3})+|\d{1,2}(?:,\d{2})+,\d{3})(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?')
REL=('=','>','<')
AGG=('','max','min','count','sum','avg')
class Unsupported(ValueError):pass

def typed(t,x):
    if type(x) not in (int,float,str):raise Unsupported('value')
    if t=='text':
        if type(x)!=str:raise Unsupported('string')
        return x.lower()
    if t!='real':raise Unsupported('type')
    if type(x)==str:
        x=x.strip()
        if not NUM.fullmatch(x):raise Unsupported('numeric string')
        x=x.replace(',','')
    try:z=float(x)
    except (ValueError,OverflowError) as e:raise Unsupported('number') from e
    if not math.isfinite(z):raise Unsupported('finite')
    return z

def schema(types):
    t=tuple(types)
    if not t or len(t)>256 or any(k not in ('real','text')for k in t):raise Unsupported('schema')
    return t

def clean(types,rows):
    return tuple(tuple(typed(t,x)for t,x in zip(types,row,strict=True)) for row in rows)

@dataclass(frozen=True)
class Plan:
    field:int
    action:int
    filters:tuple
    @property
    def raw(self):return dict(sel=self.field,agg=self.action,conds=[list(x)for x in self.filters])

def parse(types,source):
    if isinstance(source,Plan):source=source.raw
    a,b=source['sel'],source['agg']
    ok=lambda v,n:type(v)==int and 0<=v<n
    if not ok(a,len(types)) or not ok(b,6):raise Unsupported('output')
    if types[a]!='real' and b not in (0,3):raise Unsupported('reduction')
    used={a}
    result=[]
    for i,k,v in source['conds']:
        if not ok(i,len(types)) or not ok(k,3):raise Unsupported('predicate')
        if i in used:raise Unsupported('multiple roles')
        if types[i]!='real' and k!=0:raise Unsupported('relation')
        used.add(i)
        result.append((i,k,typed(types[i],v)))
    return Plan(a,b,tuple(sorted(result)))

def holds(x,r):
    if r is None:return True
    k,y=r
    if k==0:return x==y
    if k==1:return x>y
    if k==2:return x<y
    raise Unsupported('operator')

def accepts(row,p):return all(holds(row[i],(k,v)) for i,k,v in p.filters)

def value(rows,p):
    x=[r[p.field] for r in rows if accepts(r,p)]
    if not p.action:return tuple(sorted(x))
    if p.action==3:return (len(x),)
    if not x:return (None,)
    if p.action==1:return (max(x),)
    if p.action==2:return (min(x),)
    try:out=math.fsum(x)
    except OverflowError as e:raise Unsupported('overflow')from e
    if p.action==5:out/=len(x)
    if not math.isfinite(out):raise Unsupported('aggregate')
    return (out,)

def near(a,b):
    # Tolerance is for cross-implementation measurements only, never logical equivalence.
    if len(a)!=len(b):return False
    for x,y in zip(a,b):
        if x==y:continue
        if isinstance(x,(float,int)) and isinstance(y,(float,int)) and math.isclose(x,y,abs_tol=1.e-9,rel_tol=1.e-10):continue
        return False
    return True

def artifact(types,p):
    p=parse(types,p)
    name='c'+str(p.field)
    if p.action:name=AGG[p.action]+'('+name+')'
    sql='SELECT '+name+' FROM items'
    if p.filters:sql+=' WHERE '+' AND '.join('c'+str(i)+REL[k]+'?' for i,k,v in p.filters)
    return sql,tuple(v for i,k,v in p.filters)

class Physical:
    """Only synthesized identifiers, declared operations and parameters reach SQLite."""
    def __init__(self):
        self.con=sqlite3.connect(':memory:',cached_statements=64)
        self.con.execute('PRAGMA trusted_schema=OFF')
        self.types=()
    def __enter__(self):return self
    def __exit__(self,*args):self.con.close()
    def replace(self,types,rows):
        types=schema(types)
        if self.types!=types:
            self.con.execute('DROP TABLE IF EXISTS items')
            fields=','.join('c'+str(i)+' '+('REAL' if k=='real' else 'TEXT')+' NOT NULL'for i,k in enumerate(types))
            self.con.execute('CREATE TABLE items('+fields+')')
            self.types=types
        else:self.con.execute('DELETE FROM items')
        self.con.executemany('INSERT INTO items VALUES ('+','.join(['?']*len(types))+')',rows)
        return self
    def run(self,p):
        out=[r[0]for r in self.con.execute(*artifact(self.types,p))]
        if any(isinstance(v,float)and not math.isfinite(v)for v in out):raise Unsupported('physical overflow')
        return tuple(sorted(out))

def default(t,j=0):
    return float(2+j) if t=='real' else 'item_'+str(j)

def variants(t,a,b):
    """One member of each region cut by these two predicates."""
    if t=='text':
        seen=set(r[1] for r in (a,b) if r)
        for k in range(3):
            s=default(t,k)
            if s not in seen:yield s;break
        yield from sorted(seen)
    else:
        yield 2.
        for r in (a,b):
            if r:
                x=r[1]
                yield x
                for y in (x-1.,x+1.):
                    if math.isfinite(y):yield y
                for d in (-math.inf,math.inf):
                    y=math.nextafter(x,d)
                    if math.isfinite(y):yield y

def basic(types,rules):
    row=[]
    for i,t in enumerate(types):
        r=rules.get(i)
        z=next((x for x in variants(t,r,None) if holds(x,r)),None)
        if z is None:return None
        row.append(z)
    return row

def separate(types,left,right):
    """Return a distinguishing table, including an empty one, or None for certified equivalence."""
    types=schema(types)
    p,q=parse(types,left),parse(types,right)
    if p==q:return None
    if value((),p)!=value((),q):return ()
    a,b=({i:(k,v)for i,k,v in h.filters}for h in (p,q))
    x,y=basic(types,a),basic(types,b)
    if x is None and y is None:return None
    for row,r1,r2 in ((x,a,b),(y,b,a)):
        if row is None:continue
        for i in sorted(r1.keys()|r2.keys()):
            m,n=r1.get(i),r2.get(i)
            if m==n:continue
            for z in variants(types[i],m,n):
                if holds(z,m) and not holds(z,n):
                    row[i]=z
                    return (tuple(row),)
    if x is None or y is None:raise AssertionError('different products missed')
    if p.action==3:return None
    if p.field!=q.field:
        # Either output is free on both sides, since the predicate products coincide.
        x[p.field]=default(types[p.field],0)
        x[q.field]=default(types[q.field],1)
        return (tuple(x),)
    if p.action!=q.action:
        x[p.field]=2.
        y=list(x)
        y[p.field]=6.
        return (tuple(x),tuple(y))
    return None

def certificate(types,p,q,engine=None):
    rows=separate(types,p,q)
    if rows is None:return None
    left,right=parse(types,p),parse(types,q)
    a=value(rows,left)
    b=value(rows,right)
    if a==b:raise AssertionError('invalid certificate')
    if engine!=None:
        engine.replace(types,rows)
        if not (a==engine.run(left) and b==engine.run(right)):raise AssertionError('physical disagreement')
    return rows

"""A second decision over the same interpretation. No fitting or reference SQL evaluation."""
from witness import schema,parse,Plan,value,near,clean,Unsupported,Physical
from collections import Counter
import math

def fresh(items,ty):
    if ty=='real':
        largest=max(items)
        v=largest+max(abs(largest)*.5,1.)
        if not math.isfinite(v)or v<=largest:raise Unsupported('no finite successor in range')
        return v
    x='alternative'
    occupied=set(items)
    while x in occupied:x+='x'
    return x

class Interventions:
    def __init__(self,table):
        self.types=schema(table['types'])
        if not table['rows']:raise Unsupported('empty original')
        self.rows=clean(self.types,table['rows'])
        self.mutations={}
        self.history={}
        self.results={}
    def change(self,j):
        if j not in self.mutations:
            v=fresh([r[j]for r in self.rows],self.types[j])
            self.mutations[j]=tuple((*row[:j],v,*row[j+1:]) for row in self.rows)
        return self.mutations[j]
    def answer(self,p):
        if type(p)!=Plan:p=parse(self.types,p)
        if p not in self.results:self.results[p]=value(self.rows,p)
        return self.results[p]
    def predict(self,p):
        if type(p)!=Plan:p=parse(self.types,p)
        if p not in self.history:
            fields={p.field}|{j for j,k,v in p.filters}
            output=self.answer(p)
            impact=0
            for j in sorted(fields):
                if not near(value(self.change(j),p),output):impact|=1<<j
            self.history[p]=impact
        return self.history[p]
    def detached(self,p,db):
        # Check all columns by running parameterized queries against independent fixtures in SQLite.
        p=parse(self.types,p)
        before=db.replace(self.types,self.rows).run(p)
        if not near(before,self.answer(p)):raise AssertionError('original interpreters disagree')
        effect=0
        for j in range(len(self.types)):
            data=self.change(j)
            answer=db.replace(self.types,data).run(p)
            if not near(value(data,p),answer):raise AssertionError('changed interpreters disagree')
            if not near(before,answer):effect|=1<<j
        if effect!=self.predict(p):raise AssertionError('sensitivity mismatch')
        return effect

def compare(m,n,width):
    """Fraction of (affected, unaffected) pairs in correct order, equal scores worth half."""
    assert m>=0 and n>=0 and m<1<<width and n<1<<width
    pos=n.bit_count()
    successes=(m&n).bit_count()
    extras=(m&~n).bit_count()
    misses=pos-successes
    non=width-pos
    ranking=None if not pos or not non else .5*(successes/pos+(non-extras)/non)
    return dict(exact=m==n,missed=misses,extra=extras,positive=pos,negative=non,ranking=ranking)

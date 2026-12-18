"""Only integer controls and observed bits cross the inference boundary."""
X=range(256)
FULL=(1<<256)-1
BASE=[x for x in X if all((x & m).bit_count()%2==0 for m in (31,227))]
MASKS=[m for m in X if m.bit_count()==4]
assert len(BASE)==64 and all(len({x&m for x in BASE})==16 for m in MASKS)
# A measurement labels the whole fiber under each proposed set of controls.
def fibers(m):
    groups={}
    for x in X:
        groups[x&m]=groups.get(x&m,0)|(1<<x)
    return [groups[x&m] for x in X]
F={m:fibers(m) for m in MASKS}

class Search:
    def __init__(self):
        self.candidates={m:(0,0) for m in MASKS}
        self.log={}
    def see(self,x,y):
        assert x not in self.log and y in (0,1)
        self.log[x]=int(y)
        keep={}
        for m,(no,yes) in self.candidates.items():
            cell=F[m][x]
            if y:yes|=cell
            else:no|=cell
            if not no&yes:keep[m]=(no,yes)
        self.candidates=keep
    def result(self):
        if not self.candidates:return 'refuted',None
        tables=set(self.candidates.values())
        if len(tables)==1:
            a,b=next(iter(tables))
            if a|b==FULL:return 'fit',b
        return 'open',None
    def next_question(self):
        tables=set(self.candidates.values())
        assert all(a|b==FULL for a,b in tables)
        def score(x):
            return abs(len(tables)-2*sum(b>>x&1 for a,b in tables))
        return min((x for x in X if x not in self.log),key=score)

def run(ask,order):
    s=Search()
    for x in order[:64]:s.see(x,ask(x))
    start=s.result()
    for i in range(64,80):
        if order is BASE:
            if s.result()[0]!='open':break
            x=s.next_question()
        else:x=order[i]
        s.see(x,ask(x))
    return start,s

def essential(table):
    return [i for i in range(8) if any((table>>x ^ table>>(x^(1<<i)))&1 for x in X)]

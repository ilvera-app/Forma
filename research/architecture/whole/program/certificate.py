"""Universal black-box check for a proposed conjunction. No need to see the target program."""
from witness import schema,parse,basic,holds,default,value,Unsupported
import sys,math,hashlib,json
LIMIT=sys.float_info.max
def limits(ty,term):
    if ty=='text':
        if term is None:return ('possible_a','possible_b',())
        k,x=term
        if k!=0:raise Unsupported('unrecognized relation')
        return (x,x,(x+'v',))
    if term is None:return (-LIMIT,LIMIT,())
    k,x=term
    if k==0:
        candidates=(math.nextafter(x,-math.inf),math.nextafter(x,math.inf))
        return x,x,tuple(z for z in candidates if math.isfinite(z))
    if k==1:
        if x==LIMIT:raise Unsupported('empty acceptance set')
        return math.nextafter(x,math.inf),LIMIT,(x,)
    if k==2:
        if x==-LIMIT:raise Unsupported('empty acceptance set')
        return -LIMIT,math.nextafter(x,-math.inf),(x,)
    raise Unsupported('operation')

def questions(types,candidate):
    t=schema(types)
    p=parse(t,candidate)
    terms={i:(k,x)for i,k,x in p.filters}
    anchor=basic(t,terms)
    if anchor is None:raise Unsupported('uninhabited proposal')
    lo=[];hi=[]
    barriers=[]
    first=anchor.copy()
    second=anchor.copy()
    for i,ty in enumerate(t):
        a,b,forbidden=limits(ty,terms.get(i))
        lo.append(a);hi.append(b)
        for z in forbidden:
            row=anchor.copy();row[i]=z
            barriers.append(tuple(row))
        if i not in terms:
            if ty=='real':
                z=float(8*len(t)+8*i+1)
                first[i]=z;second[i]=z+4.
            else:
                first[i]='first'+str(i);second[i]='second'+str(i)
    stimuli=[(),(tuple(first),tuple(second)),(tuple(lo),),(tuple(hi),)]
    if barriers:stimuli.append(tuple(barriers))
    result=tuple(dict.fromkeys(stimuli))
    assert len(result)<=5 and sum(map(len,result))<=4+2*len(terms)
    return tuple((rows,value(rows,p)) for rows in result)

def design(types,proposals):
    prepared=[]
    for p in proposals:
        try:examples=questions(types,p)
        except Unsupported:examples=None
        prepared.append(examples)
    return tuple(prepared)

def witness_hash(study):
    return hashlib.sha256(json.dumps(study,ensure_ascii=True,allow_nan=False,separators=(',',':')).encode()).hexdigest()

def assess(study,read,robust=False):
    """Call read(table, source_slot). A slot denotes a distinct assumed witness, never a repeated log row."""
    seen={};cost=0;cells=0;failed=0;withheld=0
    initial=None
    def measure(rows):
        nonlocal cost,cells
        if rows in seen:return seen[rows]
        def call(slot):
            nonlocal cost,cells
            cost+=1
            cells+=sum(len(v)for v in rows)
            return read(rows,slot)
        a=call(0)
        if robust:
            b=call(1)
            if a!=b or a is None:
                c=call(2)
                if c==a or c==b:a=c
                else:a=None
        seen[rows]=a
        return a
    selected=None
    for i,stage in enumerate(study):
        verified=stage is not None
        for rows,expected in stage or ():
            try:answer=measure(rows)
            except Unsupported:answer=None
            if answer is None:
                verified=False
                withheld+=1
                break
            if answer!=expected:
                failed+=1
                verified=False
                break
        if i==0:initial=dict(verified=verified,cost=cost,cells=cells)
        if verified:
            selected=i
            break
    return dict(selected=selected,reads=cost,distinct=len(seen),cells=cells,rejected=failed,unavailable=withheld,
                initial=initial,authority=None)

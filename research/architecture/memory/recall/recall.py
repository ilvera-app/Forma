"""No answer key, target implementation or verification observations here."""
from collections import Counter
import math,re,time
from common import *

def lexical(query,docs):
    def tokens(s):return Counter(re.findall('[a-z]+',s.lower()))
    docs=[tokens(d) for d in docs]
    def vector(words):
        v={w:n*(1+math.log((1+len(docs))/(1+sum(w in d for d in docs)))) for w,n in words.items()}
        norm=math.sqrt(sum(x*x for x in v.values())) or 1
        return {k:x/norm for k,x in v.items()}
    q=vector(tokens(query))
    scores=[sum(q.get(w,0)*x for w,x in vector(d).items()) for d in docs]
    return scores.index(max(scores)) if scores.count(max(scores))==1 else None

def search(episodes,values):
    if len(values)!=32 or None in values:return []
    return [(name,i) for name,ep in episodes.items() for i,series in enumerate(ep['values']) if series==values]

def main():
    start=time.perf_counter()
    m=Memory('episodes.sqlite')
    head=read('seed.json')['head']
    assert head==m.head()
    episodes=records(m,head)
    assert len(episodes)==8 and len(m.get(head,'inputs'))==32
    m.close()
    cold=1000*(time.perf_counter()-start)
    labels=list(episodes)
    docs=[k+' '+ep['sql'] for k,ep in episodes.items()]
    proposals=[]
    times=[]
    for q in read('questions.json'):
        text=lexical(q['text'],docs)
        start=time.perf_counter_ns()
        hits=search(episodes,q['values'])
        times.append(time.perf_counter_ns()-start)
        fixed=[name for name,i in hits if i==0]
        proposals.append(dict(text=None if text is None else labels[text],
            fixed=fixed[0] if len(fixed)==1 else None,
            matches=hits,choice=hits[0] if len(hits)==1 else None))
    write('locked.json',proposals)
    write('lock.json',dict(sha=digest(Path('locked.json').read_bytes()),cold_ms=cold,warm_ns=times,
        questions=digest(Path('questions.json').read_bytes())))
if __name__=='__main__':main()

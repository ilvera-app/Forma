"""Independent small worlds, counterexample learning, false evidence and state loss."""
from interfaces import D,sha,put,CHARS
from machine import Machine,minimize,difference
from proof import compare,shortest,check_quotient,classify
from latent import assisted,Learner,Reader,Limit
from simple import controls
from collections import Counter
import itertools,random,numpy as np

def generated(rng,n,alphabet):
    # Hide the small alphabet behind a fresh arbitrary map on all 256 bytes.
    ids=list(range(alphabet))+rng.choices(range(alphabet),k=256-alphabet)
    rng.shuffle(ids)
    states=[]
    for _ in range(n):
        local=rng.choices(range(n),k=alphabet)
        states.append(tuple(local[i]for i in ids))
    return Machine(tuple(bool(rng.randrange(2))for _ in range(n)),tuple(states)),[ids.index(x)for x in range(alphabet)]

def direct(m,word,state=0):
    for i in word:state=m.transition[state][i]
    return m.accepting[state]
def alterations(m):
    for i in range(len(m)):
        test=list(m.accepting);test[i]=not test[i]
        yield Machine(tuple(test),m.transition)
def witnessed(m,word,mode):
    if mode=='lookup':return len(word)<=2 and m.accept(word)
    if mode=='single':return all(m.accept(bytes([j]))for j in word)
    ok=[True]
    for i in range(1,len(word)+1):
        ok.append(any(ok[j]and m.accept(word[j:i])for j in (i-1,i-2)if j>=0))
    return ok[-1]

def main():
    rng=random.Random(642811)
    stats=Counter()
    for trial in range(72):
        n=rng.randrange(2,15);d=rng.randrange(2,6)
        a,symbols=generated(rng,n,d)
        run=assisted(a.accept,lambda model:difference(model,a))
        assert run['verified']
        m=Machine.parse(run['program'])
        assert compare(m,a) and shortest(a)==a.completions
        assert len(m)<=n and run['teacher_calls']<=len(m)
        access=[bytes.fromhex(v)for v in run['histories']]
        ends=[bytes.fromhex(v)for v in run['experiments']]
        codes={tuple(a.accept(w+s)for s in ends)for w in access}
        assert len(codes)==len(m)
        assert all(m.advance(x)==i for i,x in enumerate(access))
        assert all(m.advance(x) is not None for x in m.minimal_words)
        stats.update(worlds=1,states=len(m),answers=run['cost']['probes'],counterexamples=run['teacher_calls']-1)
        for k,r in enumerate(alterations(m)):
            u=difference(m,r)
            assert u is not None and m.accept(u)!=r.accept(u)
            assert len(u)==len(m.minimal_words[k])
            stats['rejected_mutations']+=1
        for u,v in itertools.combinations(range(len(m)),2):
            assert difference(m,m,u,v)is not None
            stats['necessary_pairs']+=1
        exact=shortest(m)
        for i in range(len(m)):
            # Enumeration of all shorter continuations on the abstract alphabet for small depths.
            for length in range(min(5,len(exact[i]))if exact[i]is not None else 4):
                for w in itertools.product(symbols,repeat=length):
                    assert not direct(m,w,i)
                    stats['shorter_rejected']+=1
        edges=np.array(m.transition)
        final=np.array(m.accepting,dtype='B')
        q,c,_=classify(edges,final)
        check_quotient(edges,final,q,c)
        assert len(q)==len(m)
        wrong=next(alterations(q))
        try:check_quotient(edges,final,wrong,c)
        except ValueError:stats['rejected_maps']+=1
        else:raise AssertionError
        if trial<5:
            single=[m.accept(x)for x in CHARS]
            table=[[m.accept(x+y)for y in CHARS]for x in CHARS]
            rivals=controls(single,table,m.accept(b''))
            for _ in range(300):
                w=rng.randbytes(rng.randrange(0,20))
                for k,v in rivals.items():
                    assert witnessed(m,w,k)==v.accept(w)
                    stats['independent_controls']+=1
    # Deliberately plant a rare long interaction. Sampling can miss it entirely.
    special=b'\xe2\x12\xc9\x0e\xc3\xaf\xdd\x75\x89\xff\x00\x02'
    labels=(False,)*len(special)+(True,False)
    graph=[tuple(i+1 if j==v else len(special)+1 for j in range(256))for i,v in enumerate(special)]
    graph.extend([(len(special)+1,)*256]*2)
    needle=Machine(labels,tuple(graph))
    first=Learner(Reader(needle.accept,2000))
    sample=first.close()
    assert difference(sample,needle)==special
    more=assisted(needle.accept,lambda q:difference(q,needle))
    assert more['verified']and more['teacher_calls']>1
    for func,error in [(lambda:Reader(lambda x:2,2)(b''),ValueError),(lambda:Reader(lambda x:False,0)(b''),Limit),
         (lambda:Machine((True,),((1,)*256,)),ValueError),(lambda:Machine((True,),((0,)*250,)),ValueError),
         (lambda:sample.accept('different'),ValueError),(lambda:first.revise(b'','invalid'),ValueError)]:
        try:func()
        except error:stats['rejected_bad_inputs']+=1
        else:raise AssertionError
    stats.update(needle_length=len(special),needle_initial_states=len(sample),needle_final_states=len(more['program']['final']))
    pin={k:sha(D/k)for k in ('machine.py','latent.py','proof.py','simple.py','checks.py')}
    put(D/'checks.json',dict(tests=stats,code=pin))
    print(stats,flush=True)
if __name__=='__main__':
    assert __debug__
    main()

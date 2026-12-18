"""A different, source-assisted post-failure check. No support for deployment is conferred."""
from interfaces import *
from machine import Machine,minimize
from extra_states import evaluate
from seal import check_blind
from native import verify
from collections import Counter
import itertools,random,urllib.request

NAME='euc_kr'

def step(state,byte,decoder):
    stream=decoder('strict')
    stream.setstate(state)
    try:stream.decode(bytes([byte]),False)
    except UnicodeError:return None
    return stream.getstate()

def after(word,factory):
    obj=factory('strict')
    try:
        for i in word:obj.decode(CHARS[i],False)
    except UnicodeError:return None
    return obj.getstate()

def build():
    factory=codecs.getincrementaldecoder(NAME)
    empty=factory('strict').getstate()
    assert empty==(b'',0)
    # Explore byte states until the first return to empty, or two pending bytes.
    first=[step(empty,j,factory)for j in range(256)]
    pending={q for q in first if q is not None and q!=empty}
    middle={state:[step(state,i,factory)for i in range(256)]for state in sorted(pending)}
    deferred={q for r in middle.values()for q in r if q is not None and q!=empty}
    assert len(deferred)==1
    marker_state=next(iter(deferred))
    marker=marker_state[0]
    assert len(marker)==2 and after(marker,factory)==marker_state
    ask=membership(NAME)
    for i,st in enumerate(first):
        assert ask(bytes([i]))==(st==empty)
        if st in pending:
            assert st[0]==bytes([i])
            for j,u in enumerate(middle[st]):
                assert (u==empty)==ask(bytes([i,j]))
    # An encoder gives one positive example to the *checker*, never to the student.
    anchor=None
    for cp in range(0x110000):
        try:word=chr(cp).encode(NAME)
        except UnicodeError:continue
        if word.startswith(marker)and ask(word):anchor=word;break
    assert anchor is not None and len(anchor)==8
    for k in range(1,len(anchor)):
        assert not ask(anchor[:k])
        assert after(anchor[:k],factory)==(anchor[:k],0)
    allowed=[]
    for i in range(2,len(anchor)):
        options=set()
        for x in range(256):
            sample=anchor[:i]+bytes([x])+anchor[i+1:]
            yes=ask(sample)
            observed=after(sample,factory)
            assert yes==(observed==empty)
            if yes:options.add(x)
            else:assert observed is None
            if i<len(anchor)-1:assert after(sample[:i+1],factory)==(sample[:i+1],0)
        allowed.append(options)
    stats=Counter()
    for seq in itertools.product(*[sorted(a)for a in allowed]):
        word=marker+bytes(seq)
        assert ask(word) and original(NAME,word)
        assert after(word,factory)==empty
        for length in range(2,len(word)):
            assert after(word[:length],factory)==(word[:length],0) and not ask(word[:length])
        stats['accepting_product']+=1
    for i,j in itertools.combinations(range(6),2):
        test=bytearray(anchor)
        for a,b in itertools.product(range(256),repeat=2):
            test[i+2]=a;test[j+2]=b
            assert ask(bytes(test))==(a in allowed[i]and b in allowed[j])
            stats['two_coordinate_challenges']+=1
    # Conditional on the vendor source's factorization of the deferred suffix.
    states=[empty,None,*sorted(pending),*(('position',i)for i in range(6))]
    by={v:i for i,v in enumerate(states)}
    def locate(v):return by[('position',0)]if v==marker_state else by[v]
    edges=[tuple(locate(v)for v in first),(1,)*256]
    edges.extend(tuple(locate(v)for v in middle[p])for p in sorted(pending))
    for k,s in enumerate(allowed):
        dst=by[('position',k+1)]if k+1<len(allowed)else 0
        edges.append(tuple(dst if i in s else 1 for i in range(256)))
    q=minimize(Machine(tuple(k==0 for k in range(len(edges))),tuple(edges)))
    rng=random.Random(7735612)
    for j in range(70000):
        if j%2==0:
            s=rng.randbytes(rng.randrange(0,20))
        else:
            body=bytes(rng.choice(sorted(opts))if rng.random()<.77 else rng.randrange(256)for opts in allowed)
            s=rng.choice([b'',anchor])+marker+body+rng.choice([b'',anchor,rng.randbytes(rng.randrange(5))])
        assert q.accept(s)==ask(s)==original(NAME,s)
        stats['additional']+=1
    return q,dict(measured=stats,marker=marker.hex(),anchor=anchor.hex(),scalars_considered=cp+1,
              delayed_choices=[len(s)for s in allowed],one_byte_pending=len(pending),
              product=[[int(v)for v in sorted(s)] for s in allowed],reference_states=len(q))

def main():
    check_blind()
    assert verify(NAME)['status']=='withhold'
    assert platform.python_version()=='3.12.10'
    config=dict(official=sha(D/'results.json'),runtime=versions(),study=sha(D/'limits.md'),implementation=sha(D/'extra_product.py'),
              procedure=sha(D/'extra_states.py'))
    origins={}
    for filename in ('_codecs_kr.c','multibytecodec.c'):
        url='https://raw.githubusercontent.com/python/cpython/v3.12.10/Modules/cjkcodecs/'+filename
        with urllib.request.urlopen(url,timeout=45)as f:
            body=f.read(200001)
        assert 8000<len(body)<=200000
        origins[filename]=dict(url=url,sha=hashlib.sha256(body).hexdigest(),bytes=len(body))
    put(D/'product-lock.json',dict(inputs=config,source=origins))
    q,info=build()
    path=RAW/'euc_kr-product.json'
    put(path,q.export())
    trial=evaluate(NAME,q)
    record=dict(assumption='published branch matches runtime and remaining symbols factor independently after the unique delayed marker',
              scope='source-assisted, held out of the original closed-state grade',derivation=info,program=sha(path),method=sha(D/'product-lock.json'),
              model=trial)
    put(D/'euc_kr-review.json',record)
    print(info['measured'],info['delayed_choices'],len(q),trial['blind']['exact'],trial['revised']['exact'],flush=True)
if __name__=='__main__':
    assert __debug__
    main()

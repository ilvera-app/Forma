"""Extra valid changes after an initially lopsided arbitrary-byte challenge."""
from fileset import *
from compile_all import load_checked
from rope import Regions,materialize,serialize
from proof import shortest
from collections import Counter

def stream(name,engine):
    c=Counter()
    m=engine.model
    ask=membership(name)
    ends=shortest(m)
    rng=random.Random(274199)
    space=Regions(engine,name.encode())
    impossible=min((x for x,s in zip(m.minimal_words,ends)if s is None),key=lambda a:(len(a),a))
    w=b''.join(pieces(name,SIZES[0]))
    text=w.decode(name,'strict')
    assert text.encode(name)==w
    records=[text[j:j+rng.randint(1,63)]for j in range(0,len(text),193)]
    # Initial leaf boundaries may split inside a multibyte unit.
    root=space.create([w[i:i+4095]for i in range(0,len(w),4095)])
    previous=[]
    for i in range(512):
        at=rng.randint(0,len(text))
        until=min(at+rng.randrange(0,84),len(text))
        added=rng.choice(records)
        if i%50==0:previous.append((root,text))
        off=len(text[:at].encode(name))
        length=len(text[at:until].encode(name))
        root=space.splice(root,off,length,added.encode(name))
        text=text[:at]+added+text[until:]
        raw=text.encode(name)
        assert materialize(root)==raw and space.answer(root) and ask(raw)
        assert space.suffix(root)==b''
        c['valid']+=1
        # Damage at a complete character boundary, confirm rejection and restore.
        branch=space.splice(root,off,0,impossible)
        broken=raw[:off]+impossible+raw[off:]
        assert materialize(branch)==broken and not ask(broken)and not space.answer(branch)
        assert space.suffix(branch)is None and space.answer(root)
        recovered=space.splice(branch,off,len(impossible),b'')
        assert materialize(recovered)==raw and recovered.action==root.action and space.answer(recovered)
        c['invalidated']+=1;c['restored']+=1
        if i%64==0:assert space.audit(branch)and space.audit(root)and space.audit(recovered)
    for old,data in previous:
        assert space.audit(old)and materialize(old)==data.encode(name)and space.answer(old)
        c['retained']+=1
    for i,p in enumerate(m.minimal_words):
        for j,t in enumerate(m.transition[i]):
            prefix=p+bytes([j])
            root=space.create([p,bytes([j]),b''])
            expected=ends[t]
            assert space.suffix(root)==expected and space.answer(root)==ask(prefix)
            if expected is not None:
                fixed=space.change(root,2,expected)
                assert ask(prefix+expected)and space.answer(fixed)
                c['completed']+=1
                c['initially_valid']+=int(not expected)
            else:c['prior_change_needed']+=1
            c['states_with_next_byte']+=1
    return c

if __name__=='__main__':
    assert __debug__
    trials={}
    for name in NAMES:
        info=stream(name,load_checked(name))
        print(name,info,flush=True)
        trials[name]=info
    put(D/'valid-edits.json',dict(cases=trials,setup=sha(D/'samples.json'),history=sha(D/'rope-checks.json'),
          implementation=sha(D/'replay_edits.py'),view=sha(D/'rope.py')))

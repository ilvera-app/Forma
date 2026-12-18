"""Post-trial challenge. Construct an alternative explanation, then rerun both worlds."""
from pathlib import Path
import itertools,json,sys,tempfile
from search import discover,bits,positions
from fixtures import groups,simulated,mask
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parents[1]/'memory'))
from checkpoint import Checkpoints
from review import copy_store
from store import encode,digest

def replay(edges):
    trace=[]
    f=simulated(edges)
    def observe(off):
        result=f(off)
        trace.append((off,result))
        return result
    result=discover(256,observe,2048,monotone=True)
    return trace,result

def challenge():
    edges=groups(256,810,[2]*20)
    a,one=replay(edges)
    pairs=[mask(c) for c in one['causes']]
    assert set(pairs)==set(edges) and not one['complete']
    # Select one member per known pair. A successful test can rule out
    # at most one such candidate, since two members would already fail.
    union=sum(pairs)
    excluded={off&union for off,failed in a if not failed and (off&union).bit_count()==len(pairs)}
    candidate=next(sum(row) for row in itertools.product(*(list(bits(p)) for p in pairs))
                   if sum(row) not in excluded)
    b,two=replay(edges+[candidate])
    assert len(a)==len(b)==2048 and a==b and one==two
    f,g=simulated(edges),simulated(edges+[candidate])
    assert not f(candidate) and g(candidate)
    assert all(not g(candidate^bit) for bit in bits(candidate))
    return dict(pairs=one['causes'],additional=positions(candidate),identical_calls=len(a),
        trace_digest=digest(encode(a)),possible=2**len(pairs),excluded=len(excluded),
        remaining=2**len(pairs)-len(excluded),separating_test_failed=[f(candidate),g(candidate)],
        classification='constructed after search, outside scored trial')

def save():
    witness=challenge()
    rows=json.loads((D/'runs.json').read_text())
    original=next(r for r in rows if r['name']=='original' and not r['linear'])
    assert sorted(original['causes'])==[[2],[5,45]]
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/'copy'
        copy_store(D.parent/'intent.sqlite',path)
        m=Checkpoints(path)
        parent=json.loads((D.parent/'results.json').read_text())['snapshot']
        assert m.head()==parent
        old=m.get(parent,'intent/counterexample')
        assert old['result']['required']==[2] and not old['result']['unknown']
        note=dict(parent=parent,supersedes='intent/counterexample',origin='controlled simulation',
            assumptions=['stable observations','failure persists under further removals'],
            result=original,unresolved=witness,permission=None)
        h=m.commit(parent,'retain joint requirements and limits',{'intent/interactions':note})
        m.close()
        m=Checkpoints(path)
        assert m.get(h,'intent/interactions')==note and m.get(parent,'intent/counterexample')==old
        m.close()
        copy_store(path,D/'interaction.sqlite')
    (D/'witness.json').write_text(json.dumps(dict(snapshot=h,**witness),indent=2))
    print(len(rows),'rows. Identical replies:',witness['identical_calls'],'remaining candidates:',witness['remaining'])
    print('One separating test:',witness['additional'])
if __name__=='__main__':save()

"""Artificial hidden-state challenges and a deliberate violation of the closed-family premise."""
from worlds import *
from witnesses import Catalogue
import itertools,random

def response(state,locs):return [(j,(state>>j)&1)for j in locs]
def decisions(v,state,locs,case,stats):
    evidence=response(state,locs)
    flips=case.endswith('-fault')
    if flips and evidence:
        pos=(state.bit_count()+5)%len(evidence)
        i,x=evidence[pos]
        evidence[pos]=(i,1-x)
    closed=v.conclude(evidence,bad=int(flips),open_world=False)
    unbounded=v.conclude(evidence,bad=int(flips))
    assert unbounded.consistent and not (unbounded.yes or unbounded.no)
    assert not (closed.yes&closed.no or (closed.yes|closed.no)&closed.observed)
    wrong=(closed.yes&~state)|(closed.no&state)
    stats['cases']+=1
    stats['read']+=len(locs)
    stats['remaining']+=v.width-len(locs)
    stats['forced']+=(closed.yes|closed.no).bit_count()
    stats['forced_failing']+=closed.yes.bit_count()
    stats['unseen_failing']+=(state&~closed.observed).bit_count()
    stats['consistent']+=int(closed.consistent)
    stats['identified']+=int(closed.support==1)
    stats['incorrect']+=wrong.bit_count()
    stats['wrong_cases']+=int(bool(wrong))
    stats['incorrect_singleton']+=int(bool(wrong) and closed.support==1)
    if not case.startswith('outside'):
        assert closed.consistent and not wrong

def evidence_space(b):
    return Catalogue.from_matrix(np.column_stack([np.zeros(b.n,dtype=np.uint8),b.dense]))
def adaptive(v,state,probes,k):
    log=[]
    for j in range(k):
        loc=v.partition(log,probes)
        if loc is None:break
        log.append((loc,(state>>loc)&1))
    return [i for i,y in log]
def artificial(b,schedules):
    world=evidence_space(b)
    known=[0,*random.Random(415716).sample(range(1,len(world.states)),min(len(world.states)-1,32))]
    probes=list(dict.fromkeys(world.indexed(j) for j in range(world.width)))
    available={}
    for i in range(world.width):available.setdefault(world.indexed(i),i)
    probes=[available[k]for k in probes]
    counts=collections.defaultdict(Counter)
    k=min(8,b.n-1)
    for i in known:
        state=world.states[i]
        for name in ('full','additional','diversity','shuffle','adaptive'):
            prefix=adaptive(world,state,probes,k) if name=='adaptive'else schedules[name][:k]
            decisions(world,state,prefix,'known',counts[name])
            if name!='adaptive':decisions(world,state,prefix,'known-fault',counts[name+'-fault'])
    return dict(counts)
def outside(b,replies,common):
    mask=int.from_bytes(np.packbits(replies,bitorder='little').tobytes(),'little')
    world=evidence_space(b)
    stats=Counter()
    stats['in_catalog']=int(mask in world.states)
    decisions(world,mask,common,'outside',stats)
    return stats

def audit():
    rng=np.random.default_rng(11611)
    tests=adversarial=ambiguous=0
    # Compare every possible history on small random matrices and all 255 nonempty subsets for n=3.
    examples=[]
    for mask in range(1,256):
        a=[[(v>>i)&1 for v in range(8)if mask>>v&1]for i in range(3)]
        examples.append(np.array(a,dtype='B'))
    examples.extend(rng.integers(2,size=(int(rng.integers(1,7)),int(rng.integers(1,13))),dtype='B')for _ in range(40))
    for a in examples:
        width=len(a)
        cat=Catalogue.from_matrix(a)
        positions=[tuple(row.tolist())for row in a.T]
        alt=Catalogue(width,[sum(int(b)<<i for i,b in enumerate(x))for x in positions])
        assert all(cat.indexed(i)==alt.indexed(i)for i in range(width))
        for bits in itertools.product((0,1,None),repeat=width):
            observed=[(i,x)for i,x in enumerate(bits)if x is not None]
            for bad in range(3):
                worlds=set(z for z in positions if sum(z[i]!=b for i,b in observed)<=bad)
                out=cat.conclude(observed,bad=bad,open_world=False)
                assert out.support==len(worlds)and out.consistent==bool(worlds)
                for k in range(width):
                    values={z[k]for z in worlds} if bits[k]is None else set()
                    assert bool(out.yes&(1<<k))==(values=={1})
                    assert bool(out.no&(1<<k))==(values=={0})
                assert cat.conclude(observed,bad=bad)==alt.conclude(observed,bad=bad)
                tests+=1
                ambiguous+=int(len(worlds)>1)
            if observed:
                try:cat.conclude([*observed,observed[0]])
                except ValueError:pass
                else:raise AssertionError
    # A combination of two known changes differs from every known individual one.
    known=Catalogue(3,[0,3,4])
    combined=3|4
    stats=Counter()
    decisions(known,combined,[0,1],'outside',stats)
    assert stats['incorrect_singleton']==1
    for v in (0,-1,None,1,2.4,'open'):
        try:known.conclude([],open_world=v)
        except ValueError:adversarial+=1
        else:raise AssertionError
    log=dict(implementation=sha(HERE.parent/'witnesses.py'),check=sha(HERE/'limits.py'),tables=len(examples),cases=tests,
        ambiguous=ambiguous,invalid_scope_rejected=adversarial,missed_pair=stats)
    print(log,flush=True)
    put(HERE/'limits-check.json',log)
if __name__=='__main__':
    assert __debug__
    audit()

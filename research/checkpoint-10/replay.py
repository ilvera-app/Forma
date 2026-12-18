"""Representation diagnostic on old evidence. Links, preferences and questions are supplied."""
import sys,json,collections,itertools
from pathlib import Path
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'checkpoint-01'))
from mechanics import Edit,batch,rejected
def add(state,key,value,origin,*keys):
    return Edit(key,state[key].rev if key in state else 0,value,origin,tuple((k,state[k].rev) for k in keys))
def run():
    data=json.loads((D.parent/'checkpoint-09/certification.json').read_text())
    facts={}
    for i,r,method,rule,result,witness in data:
        if (i,rule) in facts:assert facts[i,rule][0]==result
        facts[i,rule]=result,witness
    print('attempts',len(data),'distinct target-rule pairs',len(facts),collections.Counter(x[0] for x in facts.values()))
    # Replay one candidate per distinct pair. This ordering simulates when
    # evidence became visible. It is not a recorded historical chronology.
    start={};writes=[]
    for j,(i,rule) in enumerate(facts):
        for kind,v in [('candidate',(i,rule)),('sample','512/512'),('all','unknown')]:
            writes.append(add(start,(j,kind),v,'observed'))
    start=batch({},writes)
    # "unknown" is the presence of an empty verification record, not a proof.
    j=list(facts).index((4427,'x1=0'))
    def state(s,kind):return s[j,kind]
    s=batch(start,[add(start,(j,'goal'),'all','observed'),add(start,(j,'taste'),'prefer short','observed')])
    s=batch(s,[add(s,(j,'eligible'),'pending','derived',(j,'goal'),(j,'all'),(j,'candidate')),
               add(s,(j,'replay'),'matches','derived',(j,'sample'),(j,'candidate'))])
    s=batch(s,[add(s,(j,'choice'),'defer','derived',(j,'eligible'),(j,'taste'))])
    actual=add(s,(j,'all'),facts[4427,'x1=0'],'observed')
    imagined=add(s,(j,'all'),facts[4427,'x1=0'],'imagined')
    branch=batch(s,[imagined],'imagined')
    assert state(branch,'all').value==actual.value and state(branch,'all').source=='imagined'
    assert state(s,'all').value=='unknown' and rejected(s,[imagined])
    assert not state(branch,'choice').valid and state(s,'choice').valid
    pref=add(s,(j,'taste'),'prefer speed','observed')
    a,b=[batch(s,p) for p in itertools.permutations([pref,actual])]
    assert a==b
    updated=batch(s,[actual]);changed={k for k in updated if not updated[k].valid}
    assert changed=={(j,'eligible'),(j,'choice')} and state(updated,'replay').valid
    assert state(updated,'taste')==state(s,'taste')
    only_pref=batch(s,[pref])
    assert state(only_pref,'eligible').valid and not state(only_pref,'choice').valid
    assert state(only_pref,'all')==state(s,'all')
    # A changed question can cite the still-valid sample observation.
    scoped=batch(updated,[add(updated,(j,'goal'),'replay','observed')])
    scoped=batch(scoped,[add(scoped,(j,'eligible'),state(scoped,'replay').value,'derived',(j,'replay'),(j,'goal'))])
    assert state(scoped,'eligible').valid and state(scoped,'all').value==actual.value
    assert rejected(scoped,[actual])
    print('4427',actual.value,'invalidated',sorted(k[1] for k in changed))
    print('PASS branch isolation, concurrent order, scoped revision, retained preference, retained counterexample, rejected stale edit')
if __name__=='__main__':run()

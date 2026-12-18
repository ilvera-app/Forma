"""One graph from observations through learned predictions, goals and scoped authorization."""
import sys,tempfile
from pathlib import Path
D=Path(__file__).resolve().parent
S=D.parents[1]/'checkpoint-10'/'shared'
sys.path.insert(0,str(S))
from world import Local,schedules,run,ACTIONS,FIELDS
from world_v2 import run as changed
from learn import fit,data,np
from core import *
from checks import src,fail,edit
from collections import Counter
import hashlib

def train():
    x,y=data('development')
    # Preserve the input types returned by the storage simulator.
    rows=[json.loads(line)['fields'] for line in (S/'development.jsonl').read_text().splitlines()]
    def convert(t):
        counts=Counter(tuple(map(int,y[i].flatten())) for i in t['members'])
        leaf=('leaf',tuple(sorted(counts.items())))
        if 'field' not in t:return leaf
        j=t['field']
        return ('split',j,tuple((rows[c['members'][0]][j],convert(c)) for c in t['children'].values()),leaf)
    return [convert(fit(x,y,np.arange(len(y)),list(range(9)),depth)) for depth in (0,1,2)]

def policy(logged,visible,duplicate,overwrite,wrote):
    return tuple((0,)*(5*i)+(logged,visible,duplicate,overwrite,wrote)+(0,)*(15-5*i) for i in range(4))
protect=policy(5,0,-6,-10,-1)
display=policy(0,5,-1,0,-1)
def bit(j):
    return tuple(int(k==j) for k in range(20))
# Ask which failure to test for across two interventions.
tests=(bit(7),bit(8),bit(18))
names=('duplicate on resend','overwrite on resend','overwrite with deduplication')
def build(tree,fields):
    nodes=[src() for _ in fields]+[src('model'),src('intent'),src('intent'),src('preference'),
        src(),src(),src(),src(),src()]
    # 13: account-scoped reader, 14: receipt, 15: later write,
    # 16: expected revision, 17: receipt revision
    init=dict(enumerate([*fields,tree,protect,tests,'quiet',True,None,None,7,None]))
    nodes.extend([Node('view',(9,*range(9))), # 18 joint hypotheses
        Node('rank',(18,10)),Node('rank',(18,11)), # 19 plan, 20 investigation
        Node('eq',(16,17)),Node('all',(13,14,21)),Node('gate',(22,)), # 21-23
        Node('tuple',(23,15,12)), # 24 UI state
        Node('tuple',(19,20,24))]) # 25 proposed decision, no permission to act
    return World(nodes,init)
def walk(models,fields):
    w=build(models[2],fields);log=[]
    def record(label,z):
        log.append(dict(step=label,snapshot=z.revision,parent=z.parent,plan=ACTIONS[z.values[19]],
                         check=names[z.values[20]],ui=z.values[24],support=sorted(z.trace(23)),
                         features=[FIELDS[k] for k in z.reads[18][1:]]))
    record('timeout',w);assert not w.values[23]
    branch=w.fork();edit(branch,[(14,True),(17,7)])
    assert branch.values[23];fail(lambda:branch.ticket(23));record('imagined receipt',branch)
    assert w.values[14] is None and not w.values[23]
    hist=w.values[18];old=w.values[19];edit(w,[(10,display)])
    assert w.values[18]==hist and w.values[19]!=old
    record('change goal',w)
    edit(w,[(14,True),(17,7)]);t=w.ticket(23);record('reader reports revision 7',w)
    edit(w,[(12,'prominent')]);assert w.current(t);record('change preference',w)
    edit(w,[(13,False)]);assert not w.current(t) and not w.values[23]
    assert w.values[14] and w.values[12]=='prominent';record('broken account scope',w)
    edit(w,[(13,True),(14,True),(17,7),(15,True)])
    assert w.values[23] and not w.current(t);record('scoped confirmation and peer edit',w)
    prior=w.values.copy();token=w.ticket(23)
    edit(w,[(9,models[0])]);record('remove learned distinctions',w)
    assert w.current(token)
    edit(w,[(9,models[2])]);record('restore learned view',w)
    assert w.values==prior and w.current(token)
    blob=w.dump()
    assert World.load(blob,4).values[23] is False and World.load(blob).current(token)
    (D/'history.json').write_text(blob)
    (D/'walk.json').write_text(json.dumps(log,indent=2))
    print('walk',fields,'PASS, learned fields',log[0]['features'],'before/after',log[0]['plan'],log[2]['plan'])
def score(models,version,fn):
    rng=np.random.default_rng(59)
    sample=list(schedules(152617,600))
    ws=[build(t,[0,'base',0,'-',0,0,'base',0,0]) for t in models]
    actual=[];preds=[];decisions=[];samples=[];example=None
    with tempfile.TemporaryDirectory(prefix='forma-') as tmp:
        store=Local(tmp)
        try:
            for i,params in enumerate(sample):
                event=fn(store,i,params)
                fields=event['fields']
                if i%3==0:
                    for w in ws:edit(w,list(enumerate(fields)))
                    samples.append(fields)
                    assert all(not w.values[23] for w in ws)
                else:assert fields==samples[-1]
                target=np.array([r[0] for r in event['branches']]).flatten()
                actual.append(target)
                predictions=[]
                for w in ws:
                    h=w.values[18]
                    predictions.append(np.average([v for v,c in h],weights=[c for v,c in h],axis=0))
                preds.append(predictions)
                decisions.append([[w.values[19],w.values[20]] for w in ws])
                if example is None and i%3==0 and (np.array(display)@predictions[2]).argmax()!=ws[2].values[19]:
                    example=fields
        finally:store.close()
    y=np.array(actual);p=np.array(preds);a=np.array(decisions)
    loss=((p-y[:,None,:])**2).mean(2)
    print(version,'rows',len(y),'unique snapshots',len(set(map(tuple,samples))),'Brier constant, one, learned',loss.mean(0).round(7))
    print('unseen outcome rows',sum(tuple(row) not in dict(models[0][1]) for row in y))
    for j in (0,1):
        diff=(loss[:,2]-loss[:,j]).reshape(-1,3).mean(1)
        print('learned minus',j,'95%',np.quantile(rng.choice(diff,(5000,len(diff))).mean(1),[.025,.975]))
    for j,U in enumerate((protect,tests)):
        rewards=y@np.array(U).T
        assert np.array_equal(a[:,:,j],(p@np.array(U).T).round(10).argmax(2))
        chosen=np.take_along_axis(rewards,a[:,:,j],1)
        print('consumer',j,'mean reward',chosen.mean(0).round(5),'changed vs constant',sum(a[:,2,j]!=a[:,0,j]))
    np.savez(D/(version+'.npz'),observed=y,forecasts=p,choices=a)
    return example
if __name__=='__main__':
    assert __debug__
    models=train()
    (D/'fitted.json').write_text(json.dumps(models))
    print('fit hash',hashlib.sha256((D/'fitted.json').read_bytes()).hexdigest(),flush=True)
    fields=score(models,'original',run)
    walk(models,fields)
    score(models,'changed',changed)

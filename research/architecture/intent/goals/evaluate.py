from pathlib import Path
import tempfile,time,statistics,random,sys,json
from collections import Counter
import project,policy
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parents[1]/'memory'))
from store import encode,digest
from checkpoint import Checkpoints
from review import copy_store

def inputs():
    for line in (D/'frozen.txt').read_text(encoding='utf-8-sig').splitlines():
        name,sha=line.split()
        assert digest((D/name).read_bytes())==sha.lower()
    text=[line.split('|',1) for line in (D/'questions.txt').read_text().splitlines()]
    assert len(set(q.lower() for k,q in text))==80
    assert Counter(k for k,q in text)==dict.fromkeys(['personal','shared','timed','clarify'],20)
    assert not {q.lower() for k,q in text}&{s.split('|')[1].lower() for s in (D/'training.txt').read_text().splitlines()}
    random.Random(421).shuffle(text)
    return zip(*text)

def predict(prompts,cal,card,windows):
    views=policy.fit()
    mapping=policy.bind(cal)
    tied=policy.bind([(c,dict(r,twin=c['person'])) for c,r in cal])
    assert 'person' not in tied
    times=[]
    predictions=[]
    for q in prompts:
        start=time.perf_counter_ns()
        record=policy.interpret(views,q)
        modes={'joint':record['goal'],'word':record['word'],'fixed':'personal','missing':record['goal'],'tied':record['goal']}
        answers={}
        for mode,goal in modes.items():
            decisions=[]
            for w in windows:
                obs=w if mode!='missing' else {k:{col:v for col,v in r.items() if col!=mapping.get('person')} for k,r in w.items()}
                decisions.append(policy.decide(goal,tied if mode=='tied' else mapping,card,obs))
            answers[mode]=dict(goal=goal,hits=decisions)
        times.append((time.perf_counter_ns()-start)/1e6)
        predictions.append(dict(prompt=q,decision=record,modes=answers))
    return dict(binding=mapping,records=predictions),times

def grade(root,labels,card,windows,predictions):
    official={oid:project.native(root,oid) for w in windows for oid in w}
    def expected(goal,w):
        if goal=='clarify':return None
        hits=[]
        for oid in w:
            row=official[oid]
            if any(row[k]!=card[k] for k in ['reference','file','body']):continue
            if goal!='shared' and row['person']!=card['person']:continue
            if goal=='timed' and row['instant']!=card['instant']:continue
            hits.append(oid)
        return hits[0] if len(hits)==1 else None
    results={}
    for mode in ('joint','word','fixed','missing','tied'):
        scores=Counter()
        matrix={k:Counter() for k in set(labels)}
        mistakes=[]
        for truth,r in zip(labels,predictions['records'],strict=True):
            guess=r['modes'][mode]['goal']
            matrix[truth][guess]+=1
            if truth=='clarify':scores['clarified']+=int(guess=='clarify')
            else:scores['exact']+=int(guess==truth)
            for i,(w,hit) in enumerate(zip(windows,r['modes'][mode]['hits'],strict=True)):
                target=expected(truth,w)
                if target:scores['possible']+=1
                if hit:
                    if hit!=target:
                        scores['false']+=1
                        mistakes.append(dict(prompt=r['prompt'],goal=truth,guess=guess,window=i))
                    else:scores['correct']+=1
            if mode=='joint' and guess=='clarify':assert r['decision']['ask']
        scores['false']+=0
        scores['passed']=bool(scores['exact']>=54 and scores['clarified']==20 and not scores['false']
                            and scores['correct']>=.9*scores['possible'])
        results[mode]=dict(scores=dict(scores),matrix=matrix,false_confirmations=mistakes)
        print(mode,dict(scores))
    return results

if __name__=='__main__':
    assert __debug__
    labels,prompts=inputs()
    with tempfile.TemporaryDirectory() as t:
        root=Path(t)
        calibration,card,ids=project.create(root)
        rows=project.read(root,ids)
        cal=[(c,rows[ids[i]]) for i,c in enumerate(calibration)]
        windows=[{ids[i]:rows[ids[i]] for i in seq} for seq in [[6],[9],[10],[8],[11],[7],[6,12]]]
        prediction,times=predict(prompts,cal,card,windows)
        lock=D/'predictions.json'
        lock.write_bytes(encode(prediction))
        sha=digest(lock.read_bytes())
        results=grade(root,labels,card,windows,json.loads(lock.read_bytes()))
        assert digest(lock.read_bytes())==sha
    report=dict(results=results,labels=labels,sha=sha,card=card,windows=[list(w) for w in windows],
                median_ms=statistics.median(times),max_ms=max(times),p95_ms=sorted(times)[75])
    (D/'results.json').write_text(json.dumps(report,indent=2))
    parent=D.parent/'interactions/structure'
    with tempfile.TemporaryDirectory() as t:
        p=Path(t)/'db'
        copy_store(parent/'structure.sqlite',p)
        m=Checkpoints(p)
        assert m.head()==json.loads((parent/'results.json').read_text())['snapshot']
        h=m.commit(m.head(),'intent development run',{'intent/questions':prediction,
            'intent/grade':json.loads(encode(report)), 'intent/receipt-rows':rows,
            'intent/release':dict(permission=None,enabled=False)})
        m.close()
        m=Checkpoints(p)
        assert encode(m.get(h,'intent/questions'))==encode(prediction) and not m.get(h,'intent/release')['enabled']
        m.close()
        copy_store(p,D/'goals.sqlite')
    print('Restart verified. Advisory only.')

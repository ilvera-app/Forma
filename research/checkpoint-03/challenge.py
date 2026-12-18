"""Post hoc: retain rival formulas at the final enumeration step. No test labels used for ranking."""
from numeric import *
data=json.loads((D/'numbers.json').read_text());x=np.array(data['x'],dtype=float)
ys=np.array([r['y'] for r in data['rows']],float)
interest={y[:16].tobytes():[] for y in ys}
expressions(x, interest)
for start in (16,24):
    number=bad=challenged=opportunity=0
    hits=np.zeros(4);random=np.zeros(4);seq=np.zeros(4);maxabs=np.zeros(4)
    examples=[];stats=collections.Counter()
    for r,y in zip(data['rows'],ys):
        cand=interest[y[:16].tobytes()]
        if not cand:continue
        name,p=cand[0]
        if not equal(p[:start],y[:start]).all():continue
        number+=1
        # Treat programs predicting identical sequences over the menu as a single vote.
        predictions={v[start:].tobytes():v[start:] for s,v in cand if equal(v[:start],y[:start]).all()}
        scores=np.sum([~equal(q,p[start:]) for q in predictions.values()],axis=0)
        challenged+=int(scores.max()>0)
        fail=~equal(y[start:],p[start:])
        if not fail.any():continue
        bad+=1
        opportunity+=int(np.any((scores>0)&fail))
        # Stored order is the tie break. Separately report coverage where disagreement actually exists.
        order=np.argsort(-scores,kind='stable')
        magnitude=np.argsort(-abs(x[start:]),kind='stable')
        for k in range(1,5):
            hits[k-1]+=fail[order[:k]].any()
            seq[k-1]+=fail[:k].any()
            maxabs[k-1]+=fail[magnitude[:k]].any()
            import math
            random[k-1]+=1-math.comb(len(fail)-int(fail.sum()),k)/math.comb(len(fail),k)
        if scores.max()>0 and fail[order[0]] and len(examples)<4:examples.append((r['name'],name,x[start+order[0]].item()))
    print('start, eligible, later fail, rival disagreement on menu, rival can expose failure',start,number,bad,challenged,opportunity)
    print('caught with 1 to 4 probes','rivals',hits,'stored',seq,'largest magnitude',maxabs,'random expectation',random.round(2))
    print(examples)


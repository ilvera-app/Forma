from diagnosis import *
from statistics import mean
import diagnosis
assert len(pairs)==48
for rec in pairs:
    a,b=rec['writes']
    left,right=rec['outcomes']
    assert {left[1],right[1]}=={2*rec['pair']+2,2*rec['pair']+3}
    for flag,other in [(left,right),(right,left)]:
        assert flag[0]=='VERIFIED' and flag[2]==(a[1]!=b[1] or flag[1]>other[1])
print('Raw order and supersession checks passed')
frozen=json.loads((D/'policy.json').read_text())
def policy(t,p):
    def choose(x):
        rates=t.get(x,p)
        return max(range(3),key=lambda i:rates[i])
    return choose
old=policy({tuple(k):v for k,v in frozen['entries']},frozen['prior'])
def flipped(x):return [1,0,2][heuristic(x)]
def hits(action,samples):
    return sum(o[action(x)] for x,o in samples)
scores=defaultdict(list)
for seed in range(20):
    feedback=list(generate(test,256,89901+seed,True))
    trials=list(generate(test,1000,12340+seed,True))
    best=max([heuristic,flipped],key=lambda action:hits(action,feedback))
    adaptive=policy(*fit(feedback))
    denom=sum(sum(o) for _,o in trials)
    for label,action in [('frozen',old),('heuristic',heuristic),('choose between rules',best),('refitted',adaptive)]:
        scores[label].append(hits(action,trials)/denom)
for label,values in scores.items():
    print(label,'mean',round(mean(values),4),'worst',round(min(values),4),'best',round(max(values),4))

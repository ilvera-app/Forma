"""Post-trial strictly proper scores. Every text contributes once per variant."""
import math,json
from recount import D,groups,fetch,proposals,key,log

def run():
    ag=proposals()
    results={}
    for i,(name,cohort) in enumerate(groups().items()):
        # At time of the Mercurial lock only four variants had been trained.
        data=[]
        if i>=6:
            saved=fetch(['native-predictions.json','cross-predictions.json','log-predictions.json'][i-6])
            choice=saved[['forecast','forecasts','predictions'][i-6]]
        for k,(truth,text) in enumerate(cohort):
            proposal=ag[key([None,None,text])] if i<8 else log[k]
            if i>=6:
                original=choice[k]
                assert all(proposal['codes'][v]==c for v,c in original['codes'].items())
                proposal=original
            data.append(({'personal':3,'timed':1,'shared':15,'clarify':0}[truth],proposal['prob']))
        results[name]={}
        for mode in data[0][1]:
            losses=[]
            brier=[]
            for y,row in data:
                probs=row[mode]
                assert abs(sum(probs)-1)<1e-5 and min(probs)>=0
                losses.append(-math.log(max(1.e-12,probs[y])))
                brier.append(sum((p-float(j==y))**2 for j,p in enumerate(probs)))
            results[name][mode]=dict(n=len(data),log_loss=sum(losses)/len(data),brier=sum(brier)/len(data))
        print(name,{k:(round(v['log_loss'],3),round(v['brier'],3)) for k,v in results[name].items()})
    (D/'probabilities.json').write_text(json.dumps(results,indent=2))


if __name__=='__main__':run()

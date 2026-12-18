"""No table outcomes are read by fit or prediction."""
from .discovery_sources import *
from forma import discovery_risk as r,apprentice
import numpy as np

def fit():
    from sklearn.ensemble import ExtraTreesClassifier
    require(sha(OUT/"ledger.json")==read(OUT/"scores.json")["ledger"],"Wrong labels")
    records=read(OUT/"ledger.json");plans=read(LOCAL/"answers.json");obs=read(LOCAL/"visible.json")
    x=[];y=[]
    for row in records:
        i=row["id"]
        if not row["offered"]["learn1200"]:continue
        x.append(r.features(obs[i],plans[i]["initial"]));y.append(int(row["passed"]["learn1200"]))
    model=ExtraTreesClassifier(n_estimators=144,min_samples_leaf=6,max_features=.45,n_jobs=2,random_state=1369).fit(x,y)
    f=LOCAL/"risk.npz"
    apprentice.save_forest(model,f)
    require(np.allclose(apprentice.Forest(f).predict_proba(np.array(x)),model.predict_proba(x)),"Export mismatch")
    print(seal(OUT/"risk.json",dict(weights=sha(f),features=sha(r.__file__),script=sha(__file__),n=len(y),hits=sum(y),
        contract=sha(HOME/"studies/DISCOVERY_RISK.md"),fit=sha(OUT/"scores.json"))))

def predict():
    model=r.Scorer(LOCAL,OUT)
    obs=read(LOCAL/"t-shown.json")
    estimates={}
    for i,rec in read(LOCAL/"t-initial.json").items():
        estimates[i]=[model.predict([[x,y[j]]for x,y in obs[i]],q)for j,q in enumerate(rec["expanded"]["plans"])]
    print(seal(OUT/"risk-freeze.json",dict(model=sha(OUT/"risk.json"),tasks=sha(OUT/"t-initial.json"),
           output=seal(LOCAL/"certainty.json",estimates))))

def grade():
    require(sha(LOCAL/"certainty.json")==read(OUT/"risk-freeze.json")["output"],"Changed forecasts")
    p=read(LOCAL/"certainty.json");data=read(LOCAL/"t-initial.json")
    offers=[]
    for part in range(4):
        for i,v in read(LOCAL/f"t-graded-{part}.json").items():
            for j,flags in enumerate(v["grades"]["expanded"]["columns"]):
                proba=p[i][j]
                require(bool(flags)==(proba is not None),"Offer mismatch")
                if not flags:continue
                source=data[i]["expanded"]["chosen"][j]["source"]
                offers.append((proba,len(source),int(all(flags)),i,j))
    high=[t for t in offers if t[0]>=.75];low=[t for t in offers if t[0]<.75]
    pos=[p for p,_,y,i,j in offers if y];neg=[p for p,_,y,i,j in offers if not y]
    def band(z):return dict(n=len(z),right=sum(t[2]for t in z),mean=sum(t[0]for t in z)/max(1,len(z)))
    def compare(k):
        learned=sorted(offers,key=lambda t:(-t[0],t[3],t[4]))[:k]
        simple=sorted(offers,key=lambda t:(t[1],t[3],t[4]))[:k]
        return dict(learned=band(learned),shortest=band(simple))
    summary=dict(high=band(high),low=band(low),same=compare(len(high)),half=compare(len(offers)//2),
       auc=float(np.mean([float(a>b)+.5*(a==b)for a in pos for b in neg])),
       brier=float(np.mean([(t[0]-t[2])**2 for t in offers])))
    print(summary,seal(OUT/"risk-scores.json",summary))
if __name__=="__main__":{"fit":fit,"predict":predict,"grade":grade}[sys.argv[1]]()

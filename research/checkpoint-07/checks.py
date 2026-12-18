from trial import *
from report import compare
def main():
    jobs,dev=cache();k,tr,val,te=next(folds(jobs,dev))
    w,h=old(tr,val,32)
    original,_,_=learn([task(j,32) for j in tr],[task(j,32) for j in val])
    print('teacher widths',w.shape,original.shape,'projector distance',np.linalg.norm(w@w.T-original@original.T))
    assert np.allclose(w@w.T,original@original.T,atol=1e-8)
    rows={tuple(r['label']):r for r in json.loads((D/'actions.json').read_text()) if (r['cost'],r['abstain'])==(.002,.1)}
    for hard in [False,True]:
        by=defaultdict(list)
        for l,s,q in jobs:
            y=q[2]
            if hard and not np.ptp(y):continue
            p=ridge(s[0][:32],s[2][:32],q[0]);cover=p*(1-p)<=.1
            r=rows[l];v=r['policy_cover']
            by[l[0]].append([np.mean(np.where(cover,(p-y)**2,.1)),cover.mean(),v*np.mean((p-y)**2)+(1-v)*.1,r['loss']['policy'],v])
        avg={g:np.mean(v,axis=0) for g,v in by.items()}
        print('hard',hard,'threshold, coverage, random matched per site, policy, coverage',np.mean(list(avg.values()),axis=0))
        for j in [0,2]:print('delta',compare({g:u[3] for g,u in avg.items()},{g:u[j] for g,u in avg.items()}))
if __name__=='__main__':main()


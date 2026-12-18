from trial import *
from report import compare
def stat(q,p):
    y=q[2];ab=pairs(y,q[3])
    return np.array([np.mean((p-y)**2),measures(p,y,ab)[1]/len(ab) if len(ab) else np.nan])
def main():
    tick=time.perf_counter();jobs,_=cache()
    lookup={(l[3],l[4]):(l,q) for l,s,q in jobs}
    a=load(D.parent/'checkpoint-05/grid.jsonl')
    b={key(r):r for r in load(D.parent/'checkpoint-05/repeat.jsonl')}
    by=defaultdict(list);seed_scores=defaultdict(list);checked=Counter()
    for r in a:
        if (r['id'],r['site']) not in lookup:continue
        l,q=lookup[(r['id'],r['site'])]
        if np.ptp(q[2])==0:continue
        one=cases(r,set());pool=one+cases(b[key(r)],set(),64)
        x=np.array([common(*z[:3]) for z in pool]);y=np.array([z[3] for z in pool],float)
        calls=defaultdict(dict)
        for i,z in enumerate(one):calls[z[4]][z[2]]=i
        vs=sorted({z[2] for z in one})
        opts=[(u,v,[c for c in calls.values() if u in c and v in c]) for i,u in enumerate(vs) for v in vs[i+1:]]
        opts=[o for o in opts if len(o[2])>=32]
        checked['variable']+=1;checked['matched']+=int(bool(opts))
        for seed in range(10):
            rng=random.Random(7000+seed+100*r['id']+10000000*r['site'])
            perm=rng.sample(range(len(y)),256)
            selections={str(n):perm[:n] for n in (8,32,128,256)}
            if opts:
                u,v,eligible=rng.choice(opts);chosen=rng.sample(eligible,32)
                selections['fixed']=[c[k] for c in chosen for k in (u,v)]
                selections['varied']=[i for c in chosen for i in rng.sample(list(c.values()),2)]
                assert [pool[i][4] for i in selections['fixed']]==[pool[i][4] for i in selections['varied']]
            for method,idx in selections.items():
                scores=stat(q,ridge(x[idx],y[idx],q[0]))
                for col,s in enumerate(scores):
                    if np.isfinite(s):by[method,col,l[0]].append(s);seed_scores[method,col,l[0],seed].append(s)
    print(checked)
    for col in (0,1):
        for left,right in [('256','8'),('256','128'),('varied','fixed')]:
            def scores(m):return {g:np.mean(v) for (a,c,g),v in by.items() if a==m and c==col}
            u,v=scores(left),scores(right)
            diffs=[np.mean([np.mean(seed_scores[left,col,g,k])-np.mean(seed_scores[right,col,g,k]) for g in u]) for k in range(10)]
            print(col,left,right,'families',len(u),'means',round(np.mean(list(u.values())),6),round(np.mean(list(v.values())),6),compare(u,v),'seed range',np.round([min(diffs),max(diffs)],6))
    print('seconds',round(time.perf_counter()-tick,2))
if __name__=='__main__':main()


"""Exploratory follow-up. Model-based choice and magnitude of changes."""
import runpy
from pathlib import Path
d=runpy.run_path(str(Path(__file__).with_name('self-model.py')))
np=d['np']; out=d['out']; p=d['p']; L=d['L']; r=d['r']; n=d['n']
gid=d['gid'];cnt=d['cnt'];idx=d['idx']
print('Follow-up')
for name in ('worldonly','world'):
    belief=out[name]
    forecast=((p-belief[:,None,:])**2).mean(2)
    select=forecast.argmin(1)
    actual=L[np.arange(n),select]
    print('world-implied',name, 'choices',np.bincount(select,minlength=3),'error',actual.mean(),'same as joint',np.mean(select==out['joint'].argmin(1)))
    for base in ('fixed','joint'):
        diff=np.bincount(gid,weights=r[base]-actual)
        boot=diff[idx].sum(1)/cnt[idx].sum(1)
        print(base,'minus world-implied',diff.sum()/n,np.quantile(boot,[.025,.975]))
diff=r['fixed']-r['joint']
print('total improvement',diff[diff>0].sum(),'total worsening',-diff[diff<0].sum())
print('median improvement when improved',np.median(diff[diff>0]),'median worsening when worse',-np.median(diff[diff<0]))
z=d['z'][d['te']]
big=(z.sum(1)==0)
print('largest group',big.sum(),'mean fixed error',r['fixed'][big].mean(),'mean joint error',r['joint'][big].mean(),'wins/losses',sum(diff[big]>0),sum(diff[big]<0))
print('gap to oracle blocked by same inputs fraction',(r['pattern_oracle']-r['oracle']).mean()/(r['fixed']-r['oracle']).mean())

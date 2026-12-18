"""Post hoc diagnostics. Reuse original data loading, scoring, and split."""
from pathlib import Path
src=Path(__file__).with_name('discovery.py').read_text(encoding='utf8')
prefix=src.split('def grow(')[0]
# Instrument loader to retain the observable "is a string" bit for the 32 visible results.
prefix=prefix.replace('X=[];', 'S=[]; X=[];').replace('X.append(obs', "S.append([x.startswith('s') for x in obs]); X.append(obs")
exec(compile(prefix,'discovery.py','exec'))
S=np.asarray(S,float)
report('full',X)
report('meanEquality',X.mean(1,keepdims=True))
report('meanType',S.mean(1,keepdims=True))
report('twoMeans',np.column_stack([X.mean(1),S.mean(1)]))
# Test-only lower bound for deterministic answers based on identical X rows.
# The best unrestricted score within each group is its weighted outcome variance.
_,group=np.unique(X[te],return_inverse=True,axis=0)
group=group.ravel()
weights=1./np.bincount(gid)[gid]
print('distinct test codes',len(set(group)))
for task,target in [('primary',Y[te]),('transfer',T[te])]:
    floor=np.zeros_like(target)
    conflicted=0
    for g in np.unique(group):
        sel=group==g
        outcomes=target[sel]
        if np.any(np.ptp(outcomes,axis=0)>0):conflicted+=int(sel.sum())
        floor[sel]=np.average(outcomes,axis=0,weights=weights[sel])
    print(task,'rows in conflicting groups',conflicted,'oracle lower bound %.6f'%macro(((floor-target)**2).mean(1)).mean())

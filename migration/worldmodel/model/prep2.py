import pickle, time
from common2 import *
t0 = time.time()
A1, M1, s1 = load_set('data/t_train.jsonl', seen_keys=set()); print('mix train kept', len(M1), dict(s1), '%.0fs' % (time.time() - t0), flush=True)
k1 = set(m['key'] for m in M1)
A2, M2, s2 = load_set('data/t_largetrain.jsonl', seen_keys=set(k1)); print('big train kept', len(M2), dict(s2), '%.0fs' % (time.time() - t0), flush=True)
A = {k: np.concatenate([A1[k], A2[k]]) for k in A1}; M = M1 + M2
trainkeys = set(m['key'] for m in M)
np.savez('data/v2_train.npz', **A); print('train total', len(M), 'moves avg %.1f' % A['slen'].mean(), 'big share %.0f%%' % (100 * len(M2) / len(M)))
for name in ['test', 'large', 'real']:
    B, Mm, sk = load_set('data/t_%s.jsonl' % name if name != 'real' else 'data/real.jsonl')
    if name == 'real':
        for m in Mm: m['seen'] = m['key'] in trainkeys
    else:
        keep = [i for i, m in enumerate(Mm) if m['key'] not in trainkeys]; B = {k: v[keep] for k, v in B.items()}; Mm = [Mm[i] for i in keep]
    print(name, 'kept', len(Mm), dict(sk))
    for m in Mm: del m['key']
    np.savez('data/v2_%s.npz' % name, **B); pickle.dump(Mm, open('data/v2_%s.meta.pkl' % name, 'wb'))

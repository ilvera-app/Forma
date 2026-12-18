import pickle, time, json
from common2 import *
def keys_of(path):
    ks = set()
    for l in open(path):
        r = json.loads(l)
        if 'cant' in r: continue
        ks.add((tuple(r['sig']), r['ret'], tuple(r['toks']), tuple(r['nums'])))
    return ks
block = set()
for n in ['t_test', 't_large', 't_chaintest']: block |= keys_of('data/%s.jsonl' % n)
train_keys = keys_of('data/t_train.jsonl') | keys_of('data/t_largetrain.jsonl') | keys_of('data/t_big2.jsonl')
A2, M2, sk = load_set('data/t_chain.jsonl', seen_keys=block | train_keys)
print('chain functions kept', len(M2), dict(sk))
old = dict(np.load('data/v3_train.npz'))
A = {k: np.concatenate([old[k], A2[k]]) for k in old}
np.savez('data/v4_train.npz', **A); print('v4 train total', len(A['slen']))
B, Mm, sk = load_set('data/t_chaintest.jsonl')
keep = [i for i, m in enumerate(Mm) if m['key'] not in (train_keys | set(m2['key'] for m2 in M2))]
B = {k: v[keep] for k, v in B.items()}; Mm = [Mm[i] for i in keep]
for m in Mm: del m['key']
print('chain held-out kept', len(Mm), dict(sk))
np.savez('data/v2_chaintest.npz', **B); pickle.dump(Mm, open('data/v2_chaintest.meta.pkl', 'wb'))

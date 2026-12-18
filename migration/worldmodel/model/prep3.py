import pickle, time
from common2 import *
t0 = time.time()
old = dict(np.load('data/v2_train.npz'))
# keys of everything that must stay unseen (held-out sets) and of the old training set (re-derived from the jsonl files)
def keys_of(path):
    ks = set()
    for l in open(path):
        r = json.loads(l)
        if 'cant' in r: continue
        ks.add((tuple(r['sig']), r['ret'], tuple(r['toks']), tuple(r['nums'])))
    return ks
block = set()
for n in ['t_test', 't_large']: block |= keys_of('data/%s.jsonl' % n)
train_keys = keys_of('data/t_train.jsonl') | keys_of('data/t_largetrain.jsonl')
A2, M2, sk = load_set('data/t_big2.jsonl', seen_keys=block | train_keys)
print('new big functions kept', len(M2), dict(sk), '%.0fs' % (time.time() - t0))
A = {k: np.concatenate([old[k], A2[k]]) for k in old}
np.savez('data/v3_train.npz', **A)
print('train total', len(A['slen']), 'moves avg %.1f' % A['slen'].mean(), 'big share %.0f%%' % (100 * (A['slen'] > 16).mean()))

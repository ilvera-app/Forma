import pickle, time, sys
from common import *
t0 = time.time()
sets = {}
for name, path, lim in [('train', 'data/t_train.jsonl', None), ('test', 'data/t_test.jsonl', None), ('large', 'data/t_large.jsonl', None), ('real', 'data/real.jsonl', None)]:
    A, meta, sk = load_set(path, lim, maxlen=True)
    print(name, 'kept', len(meta), 'skipped', dict(sk), '%.0fs' % (time.time() - t0), flush=True)
    sets[name] = (A, meta)
# held-out must not overlap with training: remove any held-out example whose (signature, tokens, numbers) is in the training set
trainkeys = set(m['key'] for m in sets['train'][1])
for m in sets['real'][1]: m['seen'] = m['key'] in trainkeys
for name in ['test', 'large']:
    A, meta = sets[name]
    keep = [i for i, m in enumerate(meta) if m['key'] not in trainkeys]
    print(name, 'overlap with training removed:', len(meta) - len(keep), 'left', len(keep))
    A = {k: v[keep] for k, v in A.items()}; meta = [meta[i] for i in keep]
    sets[name] = (A, meta)
for name, (A, meta) in sets.items():
    for m in meta: del m['key']
    np.savez('data/%s.npz' % name, **A)
    pickle.dump(meta, open('data/%s.meta.pkl' % name, 'wb'))
A = sets['train'][0]
print('real functions also present in training (identical tokens, numbers): %d of %d' % (sum(m['seen'] for m in sets['real'][1]), len(sets['real'][1])))
print('train: enc len avg %.1f max %d ; moves avg %.1f max %d' % (A['tlen'].mean(), A['tlen'].max(), A['slen'].mean(), A['slen'].max()))

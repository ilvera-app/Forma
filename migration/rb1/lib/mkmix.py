"""mkmix.py: pools for the G2 mix at data sizes D1 (25%), D2 (50%), D3 (100%): same composition, nested subsets.
Components (dir : pool): real2 (all 70.5k, 2 spec variants), realcall (all call items + NEG negatives), g2a + g2b (factory, call items kept), distill (separate).
usage: python mkmix.py
Writes data/pools/mix_{comp}_{D1|D2|D3}.npy and prints sizes."""
import numpy as np, os, json
D = (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/gpu2/data/'); O = D + 'pools/'; r = np.random.RandomState(11)
def comp(name, ids):
    ids = r.permutation(ids)
    for tag, f in [('D1', 0.25), ('D2', 0.5), ('D3', 1.0)]: np.save(O + 'mix_%s_%s.npy' % (name, tag), np.sort(ids[:int(len(ids) * f)]))
    return len(ids)
sizes = {}
n = len(np.load(D + 'real2/off.npy')) - 1; sizes['real2'] = comp('real2', np.arange(n))
nc = np.load(D + 'realcall/ncall.npy'); callids = np.where(nc > 0)[0]; neg = np.where(nc == 0)[0]; neg = r.permutation(neg)[:int(os.environ.get('NEG', 6000))]
sizes['realcall'] = comp('realcall', np.concatenate([callids, neg]))
for g in ['g2a', 'g2b']:
    if os.path.exists(D + g + '/off.npy'): sizes[g] = comp(g, np.arange(len(np.load(D + g + '/off.npy')) - 1))
print(sizes, 'total', sum(sizes.values()))
json.dump(sizes, open(D + 'mix_sizes.json', 'w'))

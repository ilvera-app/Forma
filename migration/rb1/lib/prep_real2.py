"""prep_real2.py (G2): the 90k REAL items again, but keep BOTH visible-row variants of the spec vector (ZB[:,0] and ZB[:,1]) -> Z.npy (N,2,Dz).
Same dedupe / hold-out filters as G1 (gpu/lib/prep_fact.py). Items kept = same as G1 src 0 (70,550). usage: python prep_real2.py out_dir"""
import sys, os, json, pickle, numpy as np
import m16lib as L
from common import *
import prep2 as P2
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
voc = load_vocab(); P2.voc = voc
held = pickle.load(open(DATA + '/held.pkl', 'rb'))['held']; hkeys = set(); hskel = set()
for r in held:
    hkeys.add(P2.tree_key(r['scope'], r['out'], r['tree']))
    if len(r['steps']) >= 8: hskel.add(P2.skel(r['tree']))
d = pickle.load(open((__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/model/m16b/out/train_AB.pkl'), 'rb'))
seen = set(); A = []; SC = []; Z = []
for i, r in enumerate(d['train']):
    k = P2.tree_key(r['scope'], r['out'], r['tree']); sk = P2.skel(r['tree'])
    if k in seen or k in hkeys or (len(r['steps']) >= 8 and sk in hskel): continue
    seen.add(k); arr, sc = P2.steps_arr(r['tree'], r['scope'], r['out']); A.append(arr); SC.append(sc)
    Z.append(np.clip(np.nan_to_num(d['ZB'][i].astype(np.float32), nan=0.0, posinf=1.0, neginf=-1.0), -60000, 60000).astype(np.float16))
off = np.concatenate([[0], np.cumsum([len(a) for a in A])]).astype(np.int64)
np.save(out + '/steps.npy', np.concatenate(A)); np.save(out + '/off.npy', off); np.save(out + '/scope.npy', np.stack(SC)); np.save(out + '/Z.npy', np.stack(Z))
np.save(out + '/src.npy', np.zeros(len(A), np.int8)); np.save(out + '/size.npy', np.array([len(a) for a in A])); print('real items', len(A), np.stack(Z).shape)

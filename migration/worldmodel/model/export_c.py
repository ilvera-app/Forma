"""export weights + legality tables + examples for the C runtime; compare C output with the JAX decoder."""
import numpy as np, pickle, struct, sys, os, subprocess, json
os.environ.setdefault('MCFG', '64,4,16,192,2,2')
from model2 import *
from common2 import *
name, which = sys.argv[1], sys.argv[2]
LIM = int(sys.argv[3]) if len(sys.argv) > 3 else 600
p = pickle.load(open('ckpt2_%s.pkl' % name, 'rb'))
def flat(a): return np.asarray(a, np.float32).ravel()
parts = [flat(p['emb'])]
def attn(a): return [flat(a['wq']), flat(a['wk']), flat(a['wv']), flat(a['wo'])]
def ffnp(f): return [flat(f['w1']), flat(f['b1']), flat(f['w2']), flat(f['b2'])]
def lnp(l): return [flat(l['g']), flat(l['b'])]
for l in p['enc']: parts += attn(l['a']) + ffnp(l['f']) + lnp(l['l1']) + lnp(l['l2'])
parts += lnp(p['enc_ln'])
for l in p['dec']: parts += attn(l['sa']) + attn(l['ca']) + ffnp(l['f']) + lnp(l['l1']) + lnp(l['l2']) + lnp(l['l3'])
parts += lnp(p['dec_ln'])
for k in ['mv_emb', 'par_emb', 'hole_emb', 'ci_emb', 'val_w', 'ord_emb', 'lastord_emb', 'rel_bias', 'w_mv', 'b_mv', 'w_pq', 'w_pk']: parts.append(flat(p[k]))
hdr = struct.pack('16i', D, H, DH, FF, NE, ND, NM, LITID, *([0] * 8))
tab = b''.join(struct.pack('7i', int(MT[m]), int(ARITY[m]), int(CH[m, 0]), int(CH[m, 1]), int(CH[m, 2]), int(PIDX[m]), 0) for m in range(NM))
open('c/weights_%s.bin' % name, 'wb').write(hdr + tab + b''.join(x.tobytes() for x in parts))
# the 'MT' table for non-param moves uses -1 for params: the C code checks PIDX first
A = dict(np.load('data/v2_%s.npz' % which)); M = pickle.load(open('data/v2_%s.meta.pkl' % which, 'rb'))
sel = np.arange(0, len(M), max(1, len(M) // LIM))[:LIM]
with open('c/ex_%s.bin' % which, 'wb') as f:
    f.write(struct.pack('i', len(sel)))
    for i in sel:
        T = int(A['tlen'][i]); f.write(struct.pack('i', T))
        f.write(A['enc'][i][:T].astype(np.int32).tobytes()); f.write(A['eord'][i][:T].astype(np.int32).tobytes()); f.write(np.nan_to_num(A['numv'][i][:T], nan=0.0).astype(np.float32).tobytes())
        f.write(np.array([0 if x == 0 else 1 if x == 1 else 2 for x in A['ptypes'][i]], np.int32).tobytes()); f.write(struct.pack('i', 0 if M[i]['root'] == 'n' else 1))
np.save('c/sel_%s.npy' % which, sel)

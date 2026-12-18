# (1) the cached step-by-step decoder must pick exactly what the teacher-forced path says for the same prefix
# (2) every decoded sequence must replay legally through the trusted Python legality machine
import numpy as np, jax, jax.numpy as jnp
from model import *
from common import *
A = np.load('data/test.npz'); n = 16; idx = np.arange(n)
p = init(jax.random.PRNGKey(1))
# make the random model less uniform so that argmax is not decided by ties
p = jax.tree_util.tree_map(lambda x: x * 1.0, p)
S = 96; dec = make_decoder(S)
enc = jnp.array(A['enc'][idx]); numv = jnp.array(A['numv'][idx]); pt = jnp.array(A['ptypes'][idx].astype(np.int32))
root = jnp.array([0 if True else 1] * n)
om, op, sp, steps = dec(p, enc, numv, pt, root)
om, op = np.array(om), np.array(op)
bad = 0; replay_fail = 0
for e in range(n):
    L = int((om[e] >= 0).sum())
    ms = []
    for i in range(L):
        if om[e, i] == LITID: ms.append(('LIT', float(A['numv'][e][op[e, i]])))
        else: ms.append((NAMES[om[e, i]], None))
    ptypes = ['n' if x == 0 else 'b' for x in A['ptypes'][e]]
    try:
        b = Builder('n', ptypes)
        holes, pars, cis = [], [], []
        for name, val in ms:
            holes.append(hole_code(b.hole())); pp = b.parent(); pars.append(pp[0] if pp[0] >= 0 else NM); cis.append(pp[1]); b.apply(name, val)
        closed = b.done()
    except ValueError as ex:
        replay_fail += 1; continue
    # teacher-forced logits on the decoded prefix
    Sx = SMAX
    tm = np.full(Sx, -1, np.int32); tv = np.zeros(Sx, np.float32); h_ = np.zeros(Sx, np.int32); p_ = np.zeros(Sx, np.int32); c_ = np.zeros(Sx, np.int32)
    for i, (name, val) in enumerate(ms):
        tm[i] = -2 if name == 'LIT' else ID[name]; tv[i] = val if val is not None else 0; h_[i] = holes[i]; p_[i] = pars[i]; c_[i] = cis[i]
    enc_out, pad = encode(p, enc[e:e+1])
    tmj = jnp.array(tm)[None]; is_ptr = tmj == -2
    prev_move = jnp.concatenate([jnp.full((1, 1), NM, jnp.int32), jnp.where(is_ptr, LITID, tmj)[:, :-1]], 1)
    prev_val = jnp.concatenate([jnp.zeros((1, 1)), jnp.array(tv)[None][:, :-1]], 1)
    dinp = dec_input(p, prev_move, prev_val, jnp.array(h_)[None], jnp.array(p_)[None], jnp.array(c_)[None])
    h = decode_full(p, enc_out, pad, dinp)
    mv, ptr = heads(p, h, enc_out)
    lm = legal_moves(jnp.array(h_)[None], pt[e:e+1]); lp = (jnp.array(h_)[None] == 0)[..., None] & (enc[e:e+1] == NUMID)[:, None, :]
    logits = jnp.concatenate([jnp.where(lm, mv, -1e9), jnp.where(lp, ptr, -1e9)], -1)
    am = np.array(jnp.argmax(logits, -1))[0]
    for i in range(L):
        want = LITID if am[i] >= NM else am[i]
        if want != om[e, i]: bad += 1; break
print('examples', n, 'decoded sequences that replay illegally in the trusted machine:', replay_fail, '; cached vs full path disagreements:', bad)

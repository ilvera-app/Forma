import jax, jax.numpy as jnp, numpy as np, math, functools
import os
from common2 import VOC, VID, NUMID, NM, ID, MOVES, NAMES, LITID, MAXORD

D, H, DH, FF, NE, ND = [int(x) for x in os.environ.get('MCFG', '64,4,16,192,2,2').split(',')]
NV = len(VOC)
# static tables for the legality mask (hole type: 0 number, 1 true/false)
MT = np.zeros(NM, np.int32)            # result type of each move; for param moves, -1 (decided by the signature)
ARITY = np.zeros(NM, np.int32); CH = np.zeros((NM, 3), np.int32)
for n, (rt, kids) in MOVES.items():
    i = ID[n]; MT[i] = -1 if (n[0] == 'P' and n[1:].isdigit()) else (0 if rt == 'n' else 1)
    ARITY[i] = len(kids)
    for j, k in enumerate(kids): CH[i, j] = 0 if k == 'n' else 1
PIDX = np.full(NM, -1, np.int32)
for j in range(8): PIDX[ID['P%d' % j]] = j
MT_j, ARITY_j, CH_j, PIDX_j = jnp.array(MT), jnp.array(ARITY), jnp.array(CH), jnp.array(PIDX)
NOLIT = np.ones(NM, bool); NOLIT[LITID] = False          # LIT is replaced by the pointer into the source
NOLIT_j = jnp.array(NOLIT)

def legal_moves(hole, ptypes):
    """hole [...], ptypes [B,8] broadcast -> [..., NM] bool.  The model can only choose what the legality machine allows."""
    h = hole[..., None]
    base = (MT_j == h)
    pt = jnp.take_along_axis(ptypes, jnp.clip(PIDX_j, 0, 7)[None, :].repeat(ptypes.shape[0], 0), axis=1)     # [B,NM]
    pt = pt.reshape(pt.shape[:1] + (1,) * (hole.ndim - 1) + pt.shape[1:])
    isp = (PIDX_j >= 0)
    ok = jnp.where(isp, pt == h, base)
    return ok & NOLIT_j

def sinus(n, d):
    pos = np.arange(n)[:, None]; i = np.arange(d // 2)[None, :]
    a = pos / (10000 ** (2 * i / d)); return jnp.array(np.concatenate([np.sin(a), np.cos(a)], 1), jnp.float32)
SIN = sinus(512, D)

def init(key):
    ks = iter(jax.random.split(key, 200))
    nrm = lambda *s: jax.random.normal(next(ks), s, jnp.float32) * (1.0 / math.sqrt(s[0]))
    def attn(): return dict(wq=nrm(D, D), wk=nrm(D, D), wv=nrm(D, D), wo=nrm(D, D))
    def ffn(): return dict(w1=nrm(D, FF), b1=jnp.zeros(FF), w2=nrm(FF, D), b2=jnp.zeros(D))
    def lnp(): return dict(g=jnp.ones(D), b=jnp.zeros(D))
    p = dict(emb=jax.random.normal(next(ks), (NV, D)) * 0.1,
             enc=[dict(a=attn(), f=ffn(), l1=lnp(), l2=lnp()) for _ in range(NE)], enc_ln=lnp(),
             dec=[dict(sa=attn(), ca=attn(), f=ffn(), l1=lnp(), l2=lnp(), l3=lnp()) for _ in range(ND)], dec_ln=lnp(),
             mv_emb=jax.random.normal(next(ks), (NM + 1, D)) * 0.1, par_emb=jax.random.normal(next(ks), (NM + 1, D)) * 0.1,
             hole_emb=jax.random.normal(next(ks), (2, D)) * 0.1, ci_emb=jax.random.normal(next(ks), (3, D)) * 0.1,
             val_w=nrm(6, D), ord_emb=jax.random.normal(next(ks), (MAXORD, D)) * 0.1, lastord_emb=jax.random.normal(next(ks), (MAXORD + 1, D)) * 0.1, rel_bias=jnp.zeros(33), w_mv=nrm(D, NM), b_mv=jnp.zeros(NM), w_pq=nrm(D, D), w_pk=nrm(D, D))
    return p

def ln(x, p): m = x.mean(-1, keepdims=True); v = ((x - m) ** 2).mean(-1, keepdims=True); return (x - m) * jax.lax.rsqrt(v + 1e-5) * p['g'] + p['b']
def split(x): return x.reshape(x.shape[:-1] + (H, DH))
def mha(q_in, k_in, v_in, p, mask):
    q, k, v = split(q_in @ p['wq']), split(k_in @ p['wk']), split(v_in @ p['wv'])
    s = jnp.einsum('...qhd,...khd->...hqk', q, k) / math.sqrt(DH)
    s = jnp.where(mask[..., None, :, :], s, -1e9)
    a = jax.nn.softmax(s, -1)
    o = jnp.einsum('...hqk,...khd->...qhd', a, v)
    return o.reshape(o.shape[:-2] + (D,)) @ p['wo']
def ffn(x, p): return jax.nn.gelu(x @ p['w1'] + p['b1']) @ p['w2'] + p['b2']

def val_feat(v):
    a = jnp.abs(v)
    return jnp.stack([jnp.ones_like(v), (v == 0).astype(jnp.float32), (v == 1).astype(jnp.float32), jnp.log1p(a) / 10.0, ((v != jnp.floor(v))).astype(jnp.float32), (a >= 256).astype(jnp.float32)], -1)

def encode(p, tok, eord):
    pad = tok == 0
    x = p['emb'][tok] + SIN[:tok.shape[1]] + jnp.where((tok == NUMID)[..., None], p['ord_emb'][eord], 0.0)
    mask = (~pad)[:, None, :] & jnp.ones((1, tok.shape[1], 1), bool)
    for l in p['enc']:
        h = ln(x, l['l1']); x = x + mha(h, h, h, l['a'], mask)
        x = x + ffn(ln(x, l['l2']), l['f'])
    return ln(x, p['enc_ln']), pad

def dec_input(p, prev_move, prev_val, hole, par, ci, last1):
    x = p['mv_emb'][prev_move] + p['par_emb'][par] + p['hole_emb'][hole] + p['ci_emb'][ci] + p['lastord_emb'][last1]
    x = x + jnp.where((prev_move == LITID)[..., None], val_feat(prev_val) @ p['val_w'], 0.0)
    return x

def decode_full(p, enc_out, pad, dinp):
    """teacher forced: dinp [B,S,D] already includes the structure features."""
    S = dinp.shape[1]
    x = dinp + SIN[:S]
    cm = jnp.tril(jnp.ones((S, S), bool))[None]
    xm = (~pad)[:, None, :] & jnp.ones((1, S, 1), bool)
    for l in p['dec']:
        h = ln(x, l['l1']); x = x + mha(h, h, h, l['sa'], cm)
        h = ln(x, l['l2']); x = x + mha(h, enc_out, enc_out, l['ca'], xm)
        x = x + ffn(ln(x, l['l3']), l['f'])
    return ln(x, p['dec_ln'])

def heads(p, h, enc_out, eord, last1):
    mv = h @ p['w_mv'] + p['b_mv']
    pq = h @ p['w_pq']; pk = enc_out @ p['w_pk']
    ptr = jnp.einsum('...sd,...td->...st', pq, pk) / math.sqrt(D)
    rel = jnp.clip(eord[:, None, :] - (last1[..., None] - 1) + 16, 0, 32)
    return mv, ptr + p['rel_bias'][rel]

def loss_fn(p, b):
    enc_out, pad = encode(p, b['enc'], b['eord'])
    tm = b['tgt_move']                                  # >=0 move id ; -2 pointer ; -1 padding
    stepmask = tm != -1
    is_ptr = tm == -2
    prev_move = jnp.concatenate([jnp.full((tm.shape[0], 1), NM, jnp.int32), jnp.where(is_ptr, LITID, tm)[:, :-1]], 1)
    prev_val = jnp.concatenate([jnp.zeros((tm.shape[0], 1)), b['tgt_val'][:, :-1]], 1)
    hole, par, ci = b['hole'].astype(jnp.int32), b['par'].astype(jnp.int32), b['cidx'].astype(jnp.int32)
    last1 = b['last1'].astype(jnp.int32)
    dinp = dec_input(p, prev_move, prev_val, hole, par, ci, last1)
    h = decode_full(p, enc_out, pad, dinp)
    mv, ptr = heads(p, h, enc_out, b['eord'], last1)
    isnum = (b['enc'] == NUMID)
    lm = legal_moves(hole, b['ptypes'].astype(jnp.int32))
    lp = (hole == 0)[..., None] & isnum[:, None, :]
    logits = jnp.concatenate([jnp.where(lm, mv, -1e9), jnp.where(lp, ptr, -1e9)], -1)
    tmove = jax.nn.one_hot(jnp.where(tm >= 0, tm, 0), NM, dtype=bool) & (tm >= 0)[..., None]
    tptr = is_ptr[..., None] & isnum[:, None, :] & (b['eord'][:, None, :] == b['tgt_ord'].astype(jnp.int32)[..., None])
    tgt = jnp.concatenate([tmove, tptr], -1)
    lse_all = jax.nn.logsumexp(logits, -1)
    lse_t = jax.nn.logsumexp(jnp.where(tgt, logits, -1e9), -1)
    nll = (lse_all - lse_t) * stepmask
    pred = jnp.argmax(logits, -1)
    hit = jnp.take_along_axis(tgt, pred[..., None], -1)[..., 0] & stepmask
    return nll.sum() / stepmask.sum(), (hit.sum() / stepmask.sum())

# ---------------- greedy decoding with a cache, one move per step, the whole loop compiled ----------------
def make_decoder(S):
    def step_fn(p, enc_out, pad, ckv, st):
        """one move for a batch.  st holds the tree state (stack of open holes) and the cache."""
        B = enc_out.shape[0]
        i = st['i']
        sp = st['sp']
        top = jnp.clip(sp - 1, 0, S - 1)
        hole = jnp.take_along_axis(st['stk_t'], top[:, None], 1)[:, 0]
        par = jnp.take_along_axis(st['stk_p'], top[:, None], 1)[:, 0]
        ci = jnp.take_along_axis(st['stk_c'], top[:, None], 1)[:, 0]
        x = dec_input(p, st['prev_move'], st['prev_val'], hole, par, ci, st['last1']) + SIN[i]
        x = x[:, None, :]                                           # [B,1,D]
        kc, vc = st['kc'], st['vc']
        valid = (jnp.arange(S)[None, :] <= i)[:, None, :]          # [1,1,S]
        for li, l in enumerate(p['dec']):
            h = ln(x, l['l1'])
            k = split(h @ l['sa']['wk']); v = split(h @ l['sa']['wv'])
            kc = kc.at[li, :, i].set(k[:, 0]); vc = vc.at[li, :, i].set(v[:, 0])
            q = split(h @ l['sa']['wq'])
            s = jnp.einsum('bqhd,bkhd->bhqk', q, kc[li]) / math.sqrt(DH)
            s = jnp.where(valid[:, None], s, -1e9)
            o = jnp.einsum('bhqk,bkhd->bqhd', jax.nn.softmax(s, -1), vc[li]).reshape(B, 1, D) @ l['sa']['wo']
            x = x + o
            h = ln(x, l['l2'])
            q = split(h @ l['ca']['wq'])
            s = jnp.einsum('bqhd,bkhd->bhqk', q, ckv[li][0]) / math.sqrt(DH)
            s = jnp.where((~pad)[:, None, None, :], s, -1e9)
            o = jnp.einsum('bhqk,bkhd->bqhd', jax.nn.softmax(s, -1), ckv[li][1]).reshape(B, 1, D) @ l['ca']['wo']
            x = x + o
            x = x + ffn(ln(x, l['l3']), l['f'])
        hdec = ln(x, p['dec_ln'])[:, 0]
        mv, ptr = heads(p, hdec[:, None, :], enc_out, st['eord'], st['last1'][:, None]); mv = mv[:, 0]; ptr = ptr[:, 0]
        lm = legal_moves(hole, st['ptypes'])
        isnum = (st['enc'] == NUMID)
        lp = (hole == 0)[:, None] & isnum
        logits = jnp.concatenate([jnp.where(lm, mv, -1e9), jnp.where(lp, ptr, -1e9)], -1)
        g = jax.random.gumbel(jax.random.fold_in(st['key'], i), logits.shape) * st['temp'][:, None]
        a = jnp.argmax(logits + g, -1)
        active = sp > 0
        is_ptr = a >= NM
        move = jnp.where(is_ptr, LITID, a)
        pos = jnp.where(is_ptr, a - NM, -1)
        newlast = jnp.where(is_ptr, jnp.take_along_axis(st['eord'], jnp.clip(pos, 0, st['numv'].shape[1] - 1)[:, None], 1)[:, 0] + 1, st['last1'])
        val = jnp.where(is_ptr, jnp.take_along_axis(st['numv'], jnp.clip(pos, 0, st['numv'].shape[1] - 1)[:, None], 1)[:, 0], 0.0)
        # pop the hole, push the children of the chosen move (last child first, so the first child is on top)
        nsp = sp - 1
        stk_t, stk_p, stk_c = st['stk_t'], st['stk_p'], st['stk_c']
        ar = ARITY_j[move]
        bi = jnp.arange(B)
        for cj in (2, 1, 0):
            push = active & (cj < ar)
            idx = jnp.clip(nsp, 0, S - 1)
            stk_t = jnp.where(push[:, None] & (jnp.arange(S)[None, :] == idx[:, None]), CH_j[move, cj][:, None], stk_t)
            stk_p = jnp.where(push[:, None] & (jnp.arange(S)[None, :] == idx[:, None]), move[:, None], stk_p)
            stk_c = jnp.where(push[:, None] & (jnp.arange(S)[None, :] == idx[:, None]), cj, stk_c)
            nsp = nsp + push.astype(jnp.int32)
        nsp = jnp.where(active, nsp, sp)
        return dict(st, i=i + 1, sp=nsp, stk_t=stk_t, stk_p=stk_p, stk_c=stk_c, kc=kc, vc=vc,
                    last1=jnp.where(active, newlast, st['last1']), prev_move=jnp.where(active, move, st['prev_move']), prev_val=jnp.where(active, val, st['prev_val']),
                    out_move=st['out_move'].at[:, i].set(jnp.where(active, move, -1)), out_pos=st['out_pos'].at[:, i].set(jnp.where(active, pos, -1)))
    @jax.jit
    def decode(p, enc_tok, eord, numv, ptypes, root, key, temp):
        B = enc_tok.shape[0]
        enc_out, pad = encode(p, enc_tok, eord)
        ckv = []
        for l in p['dec']:
            ckv.append((split(enc_out @ l['ca']['wk']), split(enc_out @ l['ca']['wv'])))
        st = dict(i=jnp.int32(0), sp=jnp.ones(B, jnp.int32), stk_t=jnp.zeros((B, S), jnp.int32).at[:, 0].set(root), stk_p=jnp.zeros((B, S), jnp.int32).at[:, 0].set(NM),
                  stk_c=jnp.zeros((B, S), jnp.int32), kc=jnp.zeros((ND, B, S, H, DH)), vc=jnp.zeros((ND, B, S, H, DH)),
                  prev_move=jnp.full((B,), NM, jnp.int32), prev_val=jnp.zeros(B), out_move=jnp.full((B, S), -1, jnp.int32), out_pos=jnp.full((B, S), -1, jnp.int32),
                  ptypes=ptypes, enc=enc_tok, eord=eord, numv=numv, last1=jnp.zeros(B, jnp.int32), key=key, temp=temp)
        def cond(st): return (st['i'] < S) & jnp.any(st['sp'] > 0)
        def body(st): return step_fn(p, enc_out, pad, ckv, st)
        st = jax.lax.while_loop(cond, body, st)
        return st['out_move'], st['out_pos'], st['sp'], st['i']
    return decode

import json, math, sys, numpy as np
from collections import Counter
sys.path.insert(0, (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/model'))
from moves import *

VOC = (['PAD', 'SEP', 'SIGn', 'SIGb', 'RETn', 'RETb', 'NUM', 'NAME', 'OTHER', 'UNK'] + ['P%d' % i for i in range(8)] + ['L%d' % i for i in range(10)]
       + list('(){},;.[]') + ['=>', '+', '-', '*', '/', '%', '<', '>', '<=', '>=', '===', '!==', '==', '!=', '!', '&&', '||', '?', ':', '=', '**']
       + ['return', 'const', 'if', 'else', 'function', 'true', 'false', 'NaN', 'Infinity', 'let', 'var', 'async', 'new'])
VID = {w: i for i, w in enumerate(VOC)}
NUMID = VID['NUM']
TMAX, SMAX = 192, 96
MAXORD = 40
LITID = ID['LIT']

def enc_tokens(sig, ret, toks):
    t = ['SIGn' if s == 'number' else 'SIGb' for s in sig] + ['RETn' if ret == 'number' else 'RETb', 'SEP'] + list(toks)
    return [VID.get(w, VID['UNK']) for w in t]

def hole_code(h): return 0 if h == 'n' else 1

def build_steps(ms, ptypes):
    """replay with the legality machine; for each step: hole type, parent move id, child index."""
    b = Builder('n' if False else 'n', ptypes)  # placeholder, replaced below
    return None

def steps_of(ms, root, ptypes):
    b = Builder(root, ptypes)
    holes, pars, cis = [], [], []
    for name, val in ms:
        holes.append(hole_code(b.hole())); p = b.parent(); pars.append(p[0] if p[0] >= 0 else NM); cis.append(p[1])
        b.apply(name, val)
    assert b.done()
    return holes, pars, cis

def canon(ms, nums):
    """canonical alignment: each number move points at an ordinal (k-th number in the source). Pick the first equal value after the previous pointer, else the first equal value."""
    pos = {}
    for k, v in enumerate(nums): pos.setdefault(float(v), []).append(k)
    prev = -1; ords = []; lasts = []
    for name, val in ms:
        lasts.append(prev + 1)
        if name == 'LIT':
            c = pos[float(val)]; nxt = [k for k in c if k > prev]; k = nxt[0] if nxt else c[0]
            ords.append(k); prev = k
        else: ords.append(-1)
    return ords, lasts

def load_set(path, limit=None, maxlen=True, seen_keys=None):
    """-> dict of numpy arrays + kept records (as small dicts) ; counts of what had to be skipped."""
    skipped = Counter(); keep = []
    enc, numv, ptp, mv, tv, hl, pr, ci, plen, tlen, meta = [], [], [], [], [], [], [], [], [], [], []
    eo, to, lo = [], [], []; seen_local = set()
    for n, l in enumerate(open(path)):
        if limit and n >= limit: break
        r = json.loads(l)
        if 'cant' in r: skipped['lifter cant'] += 1; continue
        pt = ['n' if x == 'num' else 'b' for x in r['ptypes']]
        if len(pt) > MAXP: skipped['too many params'] += 1; continue
        et = enc_tokens(r['sig'], r['ret'], r['toks']); 
        if len(et) > TMAX and maxlen: skipped['source too long'] += 1; continue
        root = 'n' if r['obj']['t'] == 'num' else 'b'
        ms = obj_to_moves(r['obj'])
        if len(ms) > SMAX and maxlen: skipped['too many moves'] += 1; continue
        nums = r['nums']
        if len(nums) > MAXORD: skipped['too many numbers'] += 1; continue
        key = (tuple(r['sig']), r['ret'], tuple(r['toks']), tuple(nums))
        if seen_keys is not None:
            if key in seen_keys or key in seen_local: skipped['duplicate'] += 1; continue
            seen_local.add(key)
        nv = {}
        for v in nums: nv[float(v)] = 1
        ok = True; tvals = []
        for name, val in ms:
            if name == 'LIT':
                if float(val) not in nv: ok = False; break
        if not ok: skipped['literal not in source'] += 1; continue
        h, p, c = steps_of(ms, root, pt)
        ords, lasts = canon(ms, nums)
        e = np.zeros(TMAX if maxlen else max(len(et), 1), np.int16); e[:len(et)] = et
        nvv = np.full(e.shape[0], np.nan, np.float32); eor = np.zeros(e.shape[0], np.int8)
        k = 0
        for i, w in enumerate(et):
            if w == NUMID: nvv[i] = nums[k]; eor[i] = k; k += 1
        S = SMAX if maxlen else max(len(ms), 1)
        m_ = np.full(S, -1, np.int16); t_ = np.zeros(S, np.float32); h_ = np.zeros(S, np.int8); p_ = np.zeros(S, np.int8); c_ = np.zeros(S, np.int8)
        to_ = np.full(S, -1, np.int8); lo_ = np.zeros(S, np.int8)
        for i, (name, val) in enumerate(ms):
            to_[i] = ords[i]; lo_[i] = lasts[i]
            if name == 'LIT': m_[i] = -2; t_[i] = np.float32(val)       # -2: pointer step
            else: m_[i] = ID[name]
            h_[i] = h[i]; p_[i] = p[i]; c_[i] = c[i]
        pp = np.full(8, 2, np.int8)
        for i, x in enumerate(pt): pp[i] = 0 if x == 'n' else 1
        eo.append(eor); to.append(to_); lo.append(lo_); enc.append(e); numv.append(nvv); ptp.append(pp); mv.append(m_); tv.append(t_); hl.append(h_); pr.append(p_); ci.append(c_); plen.append(len(ms)); tlen.append(len(et))
        meta.append({'src': r['src'], 'sig': r['sig'], 'ret': r['ret'], 'obj': r['obj'], 'nums': nums, 'toks': r['toks'], 'ptypes': pt, 'root': root,
                     'key': key})
    A = dict(enc=np.stack(enc), numv=np.stack(numv), ptypes=np.stack(ptp), tgt_move=np.stack(mv), tgt_val=np.stack(tv), hole=np.stack(hl), par=np.stack(pr), cidx=np.stack(ci),
             slen=np.array(plen, np.int32), tlen=np.array(tlen, np.int32), eord=np.stack(eo), tgt_ord=np.stack(to), last1=np.stack(lo))
    return A, meta, skipped

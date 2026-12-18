"""remap.py (W1): old G2 vocabulary (136 tokens, 24 types) -> W1 vocabulary. Index maps for tokens, types, Z columns; warm start of the net; remap of old training arrays."""
import json, os, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); W1 = os.path.dirname(HERE)
OLD = json.load(open(os.environ.get('REMAP_OLD') or (W1 + '/data/old_meta.json')))

def maps(voc):
    tn = {t: i for i, t in enumerate(voc.toks)}; ty = {t: i for i, t in enumerate(voc.types)}
    tokmap = np.array([tn[t] for t in OLD['toks']] + [voc.V], np.int64)       # old id (incl NONE=V_old) -> new id
    typemap = np.array([ty[t] for t in OLD['types']] + [voc.NT], np.int64)    # old type id (incl NT_old = none) -> new
    return tokmap, typemap

def zmap(voc, Dz_new):
    """old Z column -> new Z column (len Dz_old)"""
    NTo, NTn = OLD['NT'], voc.NT; _, typemap = maps(voc); cols = []
    for b in range(7):
        for j in range(NTo + 1): cols.append(b * (NTn + 1) + typemap[j])
    base_o = 7 * (NTo + 1); base_n = 7 * (NTn + 1)
    for j in range(OLD['Dz'] - base_o): cols.append(base_n + j)
    cols = np.array(cols, np.int64); assert len(cols) == OLD['Dz'] and cols.max() < Dz_new
    return cols

def feat_map(voc):
    """old node-feature column -> new column (Dn_old,)"""
    from net import Dims
    class D0: pass
    Vo, NTo = OLD['V'], OLD['NT']; Vn, NTn = voc.V, voc.NT
    tokmap, typemap = maps(voc); cols = []
    def blk(n, f, off_new, size_new):
        for j in range(n): cols.append(off_new + f(j))
    dn = Dims(voc, 1)
    # order: par gp sib (V+1 each), T, slot, dep, b (3*(NT+1)), pend, ns, bag(V)
    for k, off in enumerate([dn.o_par, dn.o_gp, dn.o_sib]): blk(Vo + 1, lambda j: tokmap[j], off, Vn + 1)
    blk(NTo, lambda j: typemap[j], dn.o_T, NTn)
    blk(8, lambda j: j, dn.o_slot, 8); blk(16, lambda j: j, dn.o_dep, 16)
    for k in range(3): blk(NTo + 1, lambda j: typemap[j], dn.o_b + k * (NTn + 1), NTn + 1)
    blk(13, lambda j: j, dn.o_pend, 13); blk(25, lambda j: j, dn.o_ns, 25)
    blk(Vo, lambda j: tokmap[j], dn.o_bag, Vn)
    return np.array(cols, np.int64), dn

def warm_start(voc, Dz_new, old_path, out_path, seed=0):
    import torch, tnet2 as T
    ck = torch.load(old_path, map_location='cpu', weights_only=False); sd = ck['sd']
    fcols, dn = feat_map(voc); dm = T.Dims(voc, Dz_new); assert dm.Dn == dn.Dn
    net = T.TNet(dm, ck['H'], ck['layers'], call=ck.get('call', False))
    tokmap, typemap = maps(voc); zc = zmap(voc, Dz_new); new = net.state_dict(); g = torch.Generator().manual_seed(seed)
    with torch.no_grad():
        Wn = torch.zeros_like(new['Wn.weight']); Wn[:, torch.from_numpy(fcols)] = sd['Wn.weight']; new['Wn.weight'].copy_(Wn)
        Wz = torch.zeros_like(new['Wz.weight']); Wz[:, torch.from_numpy(zc)] = sd['Wz.weight']; new['Wz.weight'].copy_(Wz)
        W3 = torch.randn_like(new['W3.weight'], generator=g) * 0.02; b3 = torch.full_like(new['W3.bias'], float(sd['W3.bias'].mean()) - 1.0)
        tm = torch.from_numpy(tokmap[:OLD['V']]); W3[tm] = sd['W3.weight']; b3[tm] = sd['W3.bias']; new['W3.weight'].copy_(W3); new['W3.bias'].copy_(b3)
        for k in sd:
            if k in ('Wn.weight', 'Wz.weight', 'W3.weight', 'W3.bias'): continue
            if k == 'Wk.weight':
                Wk = torch.zeros_like(new[k]); Wk[:, torch.from_numpy(zc)] = sd[k]; new[k].copy_(Wk)
            else: new[k].copy_(sd[k])
    net.load_state_dict(new)
    T.save(net, out_path, {'warm_from': old_path})
    return net

def remap_steps(S, voc):
    """old steps array (S,13 int16) -> new ids. cols: par gp sib slot T dep b0 b1 b2 b3 pend ns tgt"""
    tokmap, typemap = maps(voc); Vo = OLD['V']; S = np.asarray(S).astype(np.int64).copy()
    for c in (0, 1, 2): S[:, c] = tokmap[S[:, c]]
    S[:, 4] = typemap[S[:, 4]]
    for c in (6, 7, 8, 9): S[:, c] = typemap[S[:, c]]
    t = S[:, 12]; S[:, 12] = np.where(t < Vo, tokmap[np.minimum(t, Vo)], voc.V + (t - Vo))
    return S.astype(np.int16)

def remap_dir(src, dst, voc, Dz_new, chunk=4000):
    os.makedirs(dst, exist_ok=True); zc = zmap(voc, Dz_new); tokmap, typemap = maps(voc)
    S = np.load(src + '/steps.npy', mmap_mode='r'); out = np.empty(S.shape, np.int16)
    for a in range(0, len(S), 2000000): out[a:a + 2000000] = remap_steps(S[a:a + 2000000], voc)
    np.save(dst + '/steps.npy', out)
    for f in ('off.npy', 'size.npy', 'src.npy', 'ncall.npy', 'ci.npy'):
        if os.path.exists(src + '/' + f): np.save(dst + '/' + f, np.load(src + '/' + f))
    sc = np.load(src + '/scope.npy').astype(np.int64); np.save(dst + '/scope.npy', typemap[sc].astype(np.int16))
    if os.path.exists(src + '/cret.npy'): np.save(dst + '/cret.npy', typemap[np.load(src + '/cret.npy').astype(np.int64)].astype(np.int16))
    Z = np.load(src + '/Z.npy', mmap_mode='r'); N, K, _ = Z.shape
    Zn = np.lib.format.open_memmap(dst + '/Z.npy', mode='w+', dtype=np.float16, shape=(N, K, Dz_new))
    for a in range(0, N, chunk):
        z = np.zeros((min(chunk, N - a), K, Dz_new), np.float16); z[:, :, zc] = Z[a:a + chunk]; Zn[a:a + chunk] = z
    Zn.flush()
    if os.path.exists(src + '/ZC.npy'):
        ZC = np.load(src + '/ZC.npy'); z = np.zeros((len(ZC), Dz_new), np.float16); z[:, zc] = ZC; np.save(dst + '/ZC.npy', z)
    if os.path.exists(src + '/meta.json'): open(dst + '/meta.json', 'w').write(open(src + '/meta.json').read())

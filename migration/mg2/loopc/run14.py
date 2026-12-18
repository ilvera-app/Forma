"""run14.py: M14 runs. usage: python run14.py <set> <shard> <nshards> <out.jsonl> [limit] [mode]
sets: layer | long30 | long100 | union4 | union10 | union20 ; mode: real (default) | sim (simulated checker of M10 on the same graphs) | oracleprop (diagnostic: true proposals)"""
import sys, os, json, time, glob, pickle, numpy as np
import feats10 as F, net10 as N, model10 as M, diff10 as DF
import diff14 as D14
from client import Srv
import dec as DEC

HERE = (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/model/m16c')
MODEL = os.environ.get('M14_MODEL', os.path.join(HERE, '..', 'm10', 'runs', 'd128_final.npz'))
ALL = pickle.load(open(os.path.join(HERE, '..', 'm10', 'cache', 'all.pkl'), 'rb')); DD = ALL['D']; V = ALL['V']
sigtok = pickle.load(open(os.path.join(HERE, 'cache', 'sigtok.pkl'), 'rb'))
sigbank = json.load(open(os.path.join(HERE, 'cache', 'sigbank.json'))); sigok = set(sigbank)

def index_files():
    items = {}   # set -> list of (id, file, idx)
    D2 = sorted(glob.glob(os.path.join(F.D2DIR, 'd2_heldout_*.json')))
    for f in D2:
        d = json.load(open(f))
        for i, g in enumerate(d['graphs']):
            if '/layer/' in g['id']: items.setdefault('layer', []).append((g['id'], f.replace(chr(92), '/'), i))
    for nm, f in (('long30', os.path.join(F.SPEC, 'long30_heldout.json')), ('long100', os.path.join(F.SPEC, 'long100_heldout.json')),
                  ('long30', os.path.join(F.XDATA, 'long30x_heldout.json')), ('long100', os.path.join(F.XDATA, 'long100x_heldout.json'))):
        d = json.load(open(f))
        for i, g in enumerate(d['graphs']): items.setdefault(nm, []).append((g['id'], f.replace(chr(92), '/'), i))
    return items

def make_projects(items, which):
    if which in ('layer', 'long30', 'long100'): return [dict(id=a, parts=[[b, c]]) for a, b, c in items[which] if a != 'd2/layer/heldout/95/0']
    k = int(which.replace('union', '')); rs = np.random.RandomState(5); L = items['layer']; out = []
    cnt = {4: 8, 10: 6, 20: 3}[k]
    for u in range(cnt):
        sel = rs.choice(len(L), k, replace=False); out.append(dict(id='%s/%d' % (which, u), parts=[[L[j][1], L[j][2]] for j in sel]))
    return out

def truth_graphs():
    G = {}
    for g in DD['heldout_d'] + DD['heldout'] + DD['heldout_x']: G[g.id] = g
    return G

def sim_roots_full(R, g):
    nodes = g.nodes; full = 0
    def ok(i):
        if i not in R.validset: return True
        return i in R.accepted and all(ok(c) for c in nodes[i].kids)
    for r in g.roots:
        if ok(r): full += 1
    return full

if __name__ == '__main__':
    which, shard, nsh, outp = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    limit = int(sys.argv[5]) if len(sys.argv) > 5 else 10 ** 9
    mode = sys.argv[6] if len(sys.argv) > 6 else 'real'
    P, cfg, extra = M.load(MODEL)
    items = index_files(); projs = make_projects(items, which)
    EX = [int(x) for x in os.environ.get('EXCL', '').split(',') if x]
    projs = [p for i, p in enumerate(projs) if not any(i % e == 0 for e in EX)] if EX else projs
    projs = projs[int(os.environ.get('OFF', 0))::int(os.environ.get('STEP', 1))]
    projs = [p for i, p in enumerate(projs) if i % nsh == shard][:limit]
    TG = truth_graphs() if mode == 'sim' or os.environ.get('SIMALSO') else None
    srv = None
    if mode == 'real':
        srv = Srv(); srv.call('init', sigbank=os.path.join(HERE, 'cache', 'sigbank.json').replace(chr(92), '/'))
    dec = DEC.Realiser(os.environ['DEC_NET'], max_calls=int(os.environ.get('DEC_MAX', 10 ** 9))) if os.environ.get('DEC_NET') else None
    for pi, p in enumerate(projs):
        if dec is not None: dec.tried = set(); dec.st['calls_proj_start'] = dec.st['calls']; dec.pkey = p['id']
        D14.PKEY[0] = p['id']
        t0 = time.time(); rec = dict(id=p['id'], set=which)
        if mode == 'real':
            try: srv.call('clearextra')
            except Exception: pass
        if os.environ.get('CUTLOG'): open(os.environ['CUTLOG'], 'a', encoding='utf8').write(json.dumps(dict(k='proj', id=p['id'])) + chr(10))
        if mode == 'real':
            try:
                res = D14.run_project(P, cfg, V, sigtok, sigok, srv, p['parts'], seed=pi, dec=dec)
                for _cr in range(int(os.environ.get('CEXROUND', 0))):
                    nb = [x for x in res['fin'] if x['built'] and not x['own_ok']]
                    if not nb: break
                    if dec is not None: dec.tried = set(); dec.st['calls_proj_start'] = dec.st['calls']
                    r2 = D14.run_project(P, cfg, V, sigtok, sigok, srv, p['parts'], seed=pi, dec=dec)
                    print('  cex round', _cr + 1, p['id'], 'right', sum(1 for x in res['fin'] if x['right']), '->', sum(1 for x in r2['fin'] if x['right']), 'wrong', r2['wrong'], flush=True)
                    if sum(1 for x in r2['fin'] if x['right']) >= sum(1 for x in res['fin'] if x['right']) and r2['wrong'] == 0: res = r2
                if dec is not None: res['dec'] = {k: v for k, v in dec.st.items() if not k.endswith('ids')}
            except Exception as e:
                import traceback; traceback.print_exc(); srv.close(); srv = Srv(); srv.call('init', sigbank=os.path.join(HERE, 'cache', 'sigbank.json').replace(chr(92), '/')); continue
            fin = res['fin']; nf = len(fin)
            rec.update(res)
            rec.update(n_roots=nf, built=sum(1 for x in fin if x['built']), claimed=sum(1 for x in fin if x['own_ok']), right=sum(1 for x in fin if x['right']), wrong=res['wrong'])
        else:
            if p['id'] in TG: g = TG[p['id']]
            else:
                raw = [json.load(open(f))['graphs'][ix] for f, ix in p['parts']]
                g = F.build_graph(F.union_json(raw, p['id']), which, 'heldout')
            Rr, hist = DF.parallel(P, cfg, V, g, seed=pi)
            st = DF.rounds_stats(hist); rec.update(n_nodes=len(g.nodes), n_roots=len(g.roots), roots_full=sim_roots_full(Rr, g), rounds=len(hist) - 1, R_last=st['R_last'],
                                                   cut=hist[-1]['cut'], leaf=hist[-1]['leaf'], time=sum(h['time'] for h in hist))
        rec['wall'] = time.time() - t0
        with open(outp, 'a') as f: f.write(json.dumps(rec) + '\n')
        print(which, pi + 1, '/', len(projs), p['id'], rec.get('n_nodes'), 'roots', rec.get('n_roots'), 'built', rec.get('built'), 'right', rec.get('right'), 'wrong', rec.get('wrong'), 'R_last', rec.get('R_last'), round(rec['wall']), 's', flush=True)
    if srv: srv.close()

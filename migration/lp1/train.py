"""lp1/train.py: offline RL (Monte-Carlo return, tree-boosted Q) from the logged runs of the TRAIN libraries only.
usage: python train.py [--lambda 120] > prints what was learned; writes policy_model.json"""
import json, glob, os, sys, collections
import numpy as np
import learn

HERE = os.path.dirname(os.path.abspath(__file__)) + '/'
SPLIT = json.load(open(HERE + 'split.json'))
OLD_FEATS = ['k_lifted', 'k_rec', 'k_typed', 'k_tr', 'k_dyn', 'k_dr', 'k_proof', 'rec_n', 'lift_n', 'facts', 'violated', 'bugs', 'n_num', 'n_str', 'n_bool', 'n_other', 'ret_num',
             'ret_str', 'ret_bool', 'ret_other', 'throws', 'n_params', 'dyn_claim_n', 'dyn_claim_bad', 'rs_lines', 'rs_loops', 'rs_branch', 'rs_math', 'rs_str', 'rs_regex', 'rs_calls', 'lib_nfns']
NEW_FEATS = [f for f in OLD_FEATS if not f.startswith('dyn_claim')]
SK = {None: 0, 'ok': 1, 'fail': 2, 'candidate': 3, 'none': 4, 'absent': 5, 'refuted': 6, 'clean': 7, 'unresolved': 8, 'no-cases': 9, 'skipped': 10,
      'PROVEN': 11, 'UNKNOWN': 12, 'BOUNDED': 13, 'REFUTED': 14, 'SKIPPED': 10}
OPT = ('prove', 'replay_dyn', 'print_dyn', 'flag_bug')
LAMBDA = 1 / 120.0   # one reward point = 120 seconds of compute


def node_reward(n):
    return (1.0 * n['gate'] + 1.0 * (n['level'] == 'PROVEN' and n['form'] == 'typed') + 0.5 * (n['form'] == 'typed')
            + 0.3 * (bool(n['flagged']) and n['bugs'] > 0))


def skip_valid(k, f):
    if k == 'prove':
        return f['typed'] == 'candidate' and f['proof'] is None
    if k == 'replay_dyn':
        return f['typed_replay'] == 'clean' and f['dyn'] == 'candidate' and f['dyn_replay'] is None
    if k == 'print_dyn':
        return f['typed'] == 'candidate' and f['dyn'] is None
    if k == 'flag_bug':
        return bool(f['intent']) and not f['flagged']
    return False


def vec_at(n, st):
    fv = dict(zip(OLD_FEATS if len(n['fvec']) == len(OLD_FEATS) else NEW_FEATS, n['fvec']))
    fv['k_lifted'] = SK.get(st['lifted'], 0); fv['k_rec'] = 0 if st['rec'] is None else 1 + int(bool(st['rec']))
    fv['k_typed'] = SK.get(st['typed'], 0); fv['k_tr'] = SK.get(st['typed_replay'], 0); fv['k_dyn'] = SK.get(st['dyn'], 0)
    fv['k_dr'] = SK.get(st['dyn_replay'], 0); fv['k_proof'] = SK.get(st['proof'], 0)
    return [fv[k] for k in NEW_FEATS]


FAMILY = {'prove': ('prove',), 'replay_dyn': ('replay_dyn',), 'print_dyn': ('print_dyn', 'replay_dyn'), 'flag_bug': ('flag_bug',)}


def component(k, n):
    """the part of the node reward that skill k can change (credit assignment; the other skills' choices are noise for k)"""
    if k == 'prove':
        return 1.0 * (n['level'] == 'PROVEN' and n['form'] == 'typed')
    if k == 'flag_bug':
        return 0.3 * (bool(n['flagged']) and n['bugs'] > 0)
    return 1.0 * n['gate'] + 0.5 * (n['form'] == 'typed')


def rows_from_runs(libs, tags=None, lam=LAMBDA):
    out = collections.defaultdict(list)
    for p in sorted(glob.glob(HERE + 'runs/*/*.json')):
        d = json.load(open(p))
        if d['lib'] not in libs or (tags and d['tag'] not in tags):
            continue
        for n in d['nodes']:
            acts = n['acts']
            for i, a in enumerate(acts):
                sk = a['skill']; skipped = sk.startswith('skip_'); base = sk[5:] if skipped else sk
                if base not in OPT or not skip_valid(base, a['state']):
                    continue
                fam = FAMILY[base]
                rtg = component(base, n) - lam * sum(b['cost'] for b in acts[i:] if b['skill'].replace('skip_', '') in fam)
                out[base].append((vec_at(n, a['state']) + [1.0 if skipped else 0.0], rtg, d['lib'], n['id'], d['tag']))
    return out


def main():
    lam = LAMBDA
    R = rows_from_runs(set(SPLIT['train']), lam=lam)
    M = {}
    for k in OPT:
        rows = R.get(k, [])
        na = sum(1 for r in rows if r[0][-1] == 1.0)
        print(f'{k}: {len(rows)} training rows ({na} skip, {len(rows) - na} do), {len(set(r[3] for r in rows))} nodes')
        if len(rows) < 6 or na == 0 or na == len(rows):
            print('   not enough of both arms: no model for', k, '(rule-v1 default stays)')
            continue
        X = [r[0] for r in rows]; y = [r[1] for r in rows]
        M[k] = learn.fit(X, y, rounds=30, lr=0.15, depth=3, min_leaf=5)
        M[k]['feats'] = NEW_FEATS + ['skip']
        # in-sample decisions per node
        dec = collections.defaultdict(list)
        for x, yy, lib, nid, tag in rows:
            if x[-1] == 0.0:
                qd, qs = learn.q(M[k], x[:-1])
                dec[nid].append(qs > qd)
        sk = sum(1 for v in dec.values() if sum(v) * 2 > len(v))
        print(f'   in-sample: policy skips {sk} of {len(dec)} nodes')
        cnt = collections.Counter()
        def walk(t):
            if 'j' in t:
                cnt[M[k]['feats'][t['j']]] += 1; walk(t['l']); walk(t['r'])
        for t in M[k]['trees']:
            walk(t)
        print('   most used features:', cnt.most_common(6))
    json.dump(M, open(HERE + 'policy_model.json', 'w'))


if __name__ == '__main__':
    main()

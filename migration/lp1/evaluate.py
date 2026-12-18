"""lp1/evaluate.py <ruletag> <learnedtag> : per-library table, totals, pass lines (see PASS_LINES.md)"""
import json, sys, os
HERE = os.path.dirname(os.path.abspath(__file__)) + '/'
SPLIT = json.load(open(HERE + 'split.json'))


def load(tag, lib):
    p = HERE + f'runs/{tag}/{lib}.json'
    return json.load(open(p)) if os.path.exists(p) else None


def metrics(d):
    ns = d['nodes']
    return dict(n=len(ns), exact=sum(1 for x in ns if x['typed_clean'] or x['dyn_clean']), exact_dyn=sum(1 for x in ns if x['dyn_clean']), typed=sum(1 for x in ns if x['typed_clean']),
                proven=sum(1 for x in ns if x['form'] == 'typed' and x['level'] == 'PROVEN'), gate=sum(1 for x in ns if x['gate']),
                refuted=sum(1 for x in ns if x['refuted']), notmig=sum(1 for x in ns if x['form'] in ('none', None)),
                flagged=sum(1 for x in ns if x['flagged'] and x['bugs'] > 0), wrong=sum(1 for x in ns if x['gate'] and x['form'] == 'typed' and not x['typed_clean']),
                compute=d['node_cost_s'] + d['lib_cost_s'], node_compute=d['node_cost_s'], wall=d['wall_s'], builds=bool(d['crate_builds']))


KEYS = ['n', 'exact', 'exact_dyn', 'typed', 'proven', 'gate', 'refuted', 'notmig', 'flagged', 'wrong', 'compute', 'node_compute', 'wall']


def table(rt, lt, libs):
    L = ['| library | n | exact (any form) R / L | exact (translator) R / L | typed R / L | proven R / L | gate pass R / L | refuted R / L | not migrated R / L | bugs flagged R / L | compute s R / L | wall s R / L |',
         '|---|---|---|---|---|---|---|---|---|---|---|---|']
    TR = dict.fromkeys(KEYS, 0); TL = dict.fromkeys(KEYS, 0); ok = True; builds = True
    for lib in libs:
        a, b = load(rt, lib), load(lt, lib)
        if not a or not b:
            L.append(f'| {lib} | missing run | | | | | | | | | | |'); ok = False; continue
        m, k = metrics(a), metrics(b)
        builds &= k['builds']
        for x in KEYS:
            TR[x] += m[x]; TL[x] += k[x]
        L.append(f"| {lib} | {m['n']} | {m['exact']} / {k['exact']} | {m['exact_dyn']} / {k['exact_dyn']} | {m['typed']} / {k['typed']} | {m['proven']} / {k['proven']} | {m['gate']} / {k['gate']} | {m['refuted']} / {k['refuted']} | {m['notmig']} / {k['notmig']} | {m['flagged']} / {k['flagged']} | {m['compute']:.0f} / {k['compute']:.0f} | {m['wall']:.0f} / {k['wall']:.0f} |")
    L.append(f"| TOTAL | {TR['n']} | {TR['exact']} / {TL['exact']} | {TR['exact_dyn']} / {TL['exact_dyn']} | {TR['typed']} / {TL['typed']} | {TR['proven']} / {TL['proven']} | {TR['gate']} / {TL['gate']} | {TR['refuted']} / {TL['refuted']} | {TR['notmig']} / {TL['notmig']} | {TR['flagged']} / {TL['flagged']} | {TR['compute']:.0f} / {TL['compute']:.0f} | {TR['wall']:.0f} / {TL['wall']:.0f} |")
    return '\n'.join(L), TR, TL, builds


def lines(TR, TL, builds):
    r = []
    def add(n, txt, cond):
        r.append(f"{n}. {txt}: {'PASS' if cond else 'FAIL'}")
    add(1, f"compute learned {TL['compute']:.0f}s <= rule {TR['compute']:.0f}s (per-function skills only: learned {TL['node_compute']:.0f}s vs rule {TR['node_compute']:.0f}s)", TL['compute'] <= TR['compute'])
    add(2, f"gate pass learned {TL['gate']} >= rule {TR['gate']}", TL['gate'] >= TR['gate'])
    add(3, f"PROVEN learned {TL['proven']} >= rule {TR['proven']}", TL['proven'] >= TR['proven'])
    add(4, f"typed learned {TL['typed']} >= rule {TR['typed']}", TL['typed'] >= TR['typed'])
    add(5, f"exact (any clean form) learned {TL['exact']} >= rule {TR['exact']}", TL['exact'] >= TR['exact'])
    add(6, f"refuted learned {TL['refuted']} <= rule {TR['refuted']}; wrong-but-passing {TL['wrong']}", TL['refuted'] <= TR['refuted'] and TL['wrong'] == 0)
    add(7, f"bugs flagged learned {TL['flagged']} >= rule {TR['flagged']}", TL['flagged'] >= TR['flagged'])
    add(8, 'all crates build', builds)
    return '\n'.join(r)


if __name__ == '__main__':
    rt, lt = sys.argv[1], sys.argv[2]
    for name, libs in (('HELD-OUT (6 libraries)', SPLIT['test']), ('TRAIN (14 libraries)', SPLIT['train'])):
        t, TR, TL, b = table(rt, lt, libs)
        print('###', name, '  (each cell: rule-v1 / learned)\n')
        print(t, '\n')
        print(lines(TR, TL, b), '\n')

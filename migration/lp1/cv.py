"""leave-libraries-out cross validation on the TRAIN libraries only: choose model settings without touching the test libraries"""
import collections, itertools, numpy as np, json
import train, learn
libs = sorted(train.SPLIT['train'])
R = train.rows_from_runs(set(libs))
folds = [libs[i::4] for i in range(4)]
configs = [dict(rounds=r, lr=lr, depth=d, min_leaf=ml) for r, lr, d, ml in [(20, 0.2, 1, 5), (40, 0.2, 2, 3), (40, 0.2, 2, 8), (30, 0.15, 3, 5), (15, 0.3, 2, 8)]]
margins = [0.0, 0.05, 0.15]
res = collections.defaultdict(lambda: [0.0, 0])
for cfg in configs:
    for m in margins:
        tot = 0.0; rule = 0.0; orc = 0.0; cnt = 0
        for k in train.OPT:
            rows = R.get(k, [])
            for f in folds:
                tr = [r for r in rows if r[2] not in f]; te = [r for r in rows if r[2] in f]
                if len(tr) < 6 or len({r[0][-1] for r in tr}) < 2 or not te:
                    continue
                M = learn.fit([r[0] for r in tr], [r[1] for r in tr], **cfg)
                by = collections.defaultdict(lambda: [[], []])
                for x, y, lib, nid, tag in te:
                    by[nid][int(x[-1])].append((x, y))
                for nid, (do, sk) in by.items():
                    if not do or not sk:
                        continue
                    x = do[0][0][:-1]
                    qd, qs = learn.q(M, x)
                    ydo = np.mean([y for _, y in do]); ysk = np.mean([y for _, y in sk])
                    tot += ysk if qs > qd + m else ydo; rule += ydo; orc += max(ydo, ysk); cnt += 1
        res[(json.dumps(cfg), m)] = (tot / max(cnt, 1), rule / max(cnt, 1), orc / max(cnt, 1), cnt)
for k, v in sorted(res.items(), key=lambda kv: -kv[1][0]):
    print(k, 'model %.3f  always-do(rule) %.3f  oracle %.3f  n=%d' % v)

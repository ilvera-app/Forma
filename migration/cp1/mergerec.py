"""cp1/mergerec.py: merge per-function recordings (made one function per process, each with a wall limit) into rec/<lib>.*; functions that hit the wall limit are listed as not recorded.
usage: python mergerec.py lib fn1 fn2 ..."""
import sys, json, hashlib, os
CP = (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[1].as_posix()) + '/cp1/')
lib = sys.argv[1]; fns = sys.argv[2:]
sha = lambda s: hashlib.sha256(s.encode('utf8')).hexdigest()
lines = []; per = {}; header = None; notrec = []
for f in fns:
    p = CP + f'tmp/rec_{lib}_{f}/{lib}.cases.jsonl'
    if not os.path.exists(p): notrec.append(f); continue
    L = open(p, encoding='utf8').read().split('\n')
    header = header or L[0]
    lines += [x for x in L[1:] if x.strip()]
    per.update(json.load(open(CP + f'tmp/rec_{lib}_{f}/{lib}.stats.json')))
body = '\n'.join(lines) + '\n'
open(CP + f'rec/{lib}.cases.jsonl', 'w', encoding='utf8').write(header + '\n' + body)
lock = json.load(open(CP + f'tmp/rec_{lib}_{fns[0]}/{lib}.lock.json')) if os.path.exists(CP + f'tmp/rec_{lib}_{fns[0]}/{lib}.lock.json') else {}
fp = json.loads(header)['$header']['source']['all']
lock = dict(lib=lib, source_fingerprint=fp, recording_sha256=sha(header + '\n' + body), n_cases=len(lines), per_fn={k: dict(cases=v['cases'], status=v['status']) for k, v in per.items()}, not_recorded_time_limit=notrec)
json.dump(lock, open(CP + f'rec/{lib}.lock.json', 'w'), indent=1); json.dump(per, open(CP + f'rec/{lib}.stats.json', 'w'), indent=1)
print(lib, len(lines), 'cases', len(per), 'functions; not recorded:', notrec)

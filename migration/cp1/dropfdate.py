"""cp1/dropfdate.py: one-off clean-up of the recordings. A trap value made a pseudo-Date (prototype FDate, no date slot) by a clone bug of lw1's clone() under the pinned Date class;
every case that holds it is DROPPED (counted in the lock as dropped_pseudo_date). Inputs/outputs of all other cases are untouched. Lock re-written."""
import json, glob, hashlib, os
CP = (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[1].as_posix()) + '/cp1/')
sha = lambda s: hashlib.sha256(s.encode('utf8')).hexdigest()
tot = 0
for p in sorted(glob.glob(CP + 'rec/*.cases.jsonl')):
    lib = os.path.basename(p).split('.')[0]
    L = open(p, 'rb').read().decode('utf8').split('\n')
    keep = [L[0]]; drop = 0; perfn = {}
    for line in L[1:]:
        if not line.strip(): continue
        if '"$p":"FDate"' in line: drop += 1; continue
        keep.append(line)
    for line in keep[1:]:
        fn = json.loads(line)['fn']; perfn[fn] = perfn.get(fn, 0) + 1
    body = '\n'.join(keep) + '\n'
    open(p, 'wb').write(body.encode('utf8'))
    lp = CP + f'rec/{lib}.lock.json'; lock = json.load(open(lp)); lock['recording_sha256'] = sha(body); lock['n_cases'] = len(keep) - 1; lock['dropped_pseudo_date'] = lock.get('dropped_pseudo_date', 0) + drop
    for k in lock.get('per_fn', {}): lock['per_fn'][k]['cases'] = perfn.get(k, 0)
    json.dump(lock, open(lp, 'w'), indent=1); tot += drop; print(lib, 'dropped', drop, 'kept', len(keep) - 1)
print('total dropped', tot)

"""cp1/relock.py: normalise the recorder's own false 'pollutes' entries (a NaN comparison bug, fixed in lib/pins.mjs) and re-write the lock. Logged in out/relock.log. Only the 'pollutes' field is touched; inputs and outputs are not."""
import json, glob, hashlib
CP = 'C:/Users/ilver/Desktop/AI/cp1/'
sha = lambda s: hashlib.sha256(s.encode('utf8')).hexdigest()
log = []
for p in sorted(glob.glob(CP + 'rec/*.cases.jsonl')):
    import os; lib = os.path.basename(p).split('.')[0]
    L = open(p, encoding='utf8').read().split('\n'); out = [L[0]]; changed = 0; real = {}
    for line in L[1:]:
        if not line.strip(): continue
        if '"pollutes"' in line:
            c = json.loads(line); pol = [x for x in c['pollutes'] if x != 'fn:Number.NaN(changed)']
            if len(pol) != len(c['pollutes']): changed += 1
            if pol: c['pollutes'] = pol; real[c['fn']] = pol[:3]
            else: del c['pollutes']
            line = json.dumps(c, ensure_ascii=True, separators=(',', ':'))
        out.append(line)
    if changed:
        body = '\n'.join(out) + '\n'; open(p, 'w', encoding='utf8', newline='
').write(body)
        lp = CP + f'rec/{lib}.lock.json'; lock = json.load(open(lp)); lock['recording_sha256'] = sha(body); lock['relocked'] = 'pollutes field normalised (NaN compare bug)'; json.dump(lock, open(lp, 'w'), indent=1)
    log.append(f'{lib}: cases changed {changed}; real pollution: {json.dumps(real)[:300]}'); print(log[-1])
open(CP + 'out/relock.log', 'w').write('\n'.join(log))

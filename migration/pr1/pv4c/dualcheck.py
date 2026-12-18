"""PV4: re-check with cvc5 every UNSAT answer that z3 gave inside a PROVEN verdict (files from dual.py).
usage: python dualcheck.py [FUNC_TAG ...]  -> data4/dual_results.json  {tag: {n, unsat, sat, unknown, error, files:{name: result}}}
A function is DUAL-CONFIRMED only when every file is answered 'unsat' by cvc5 (an error / timeout / unsupported = NOT confirmed; sat = DISAGREEMENT)."""
import lowprio, os, sys, json, subprocess, time
H = os.path.dirname(os.path.abspath(__file__))
CVC5 = os.path.join(H, 'tools', 'cvc5dl', 'cvc5-Win64-x86_64-static', 'bin', 'cvc5.exe')
ROOT = os.path.join(H, 'data4', 'goals'); RES = os.path.join(H, 'data4', 'dual_results.json')
TL = int(os.environ.get('DUAL_TL', '60000'))
res = json.load(open(RES)) if os.path.exists(RES) else {}
tags = sys.argv[1:] or sorted(os.listdir(ROOT))
for tag in tags:
    d = os.path.join(ROOT, tag)
    if not os.path.isdir(d): continue
    r = res.setdefault(tag, {'files': {}})
    for f in sorted(os.listdir(d)):
        if f in r['files'] and r['files'][f] in ('unsat', 'sat'): continue
        try:
            src = open(os.path.join(d, f)).read() ; src = __import__('re').sub(r'seq\.nth_[iu]', 'seq.nth', src); tmp = os.path.join(H, 'data4', '_tmp_cvc.smt2'); open(tmp, 'w').write(src)
            p = subprocess.run([CVC5, '--tlimit=%d' % TL, tmp], capture_output=True, text=True, timeout=TL / 1000 + 30)
            o = (p.stdout.strip().split('\n') or [''])[0].strip(); e = p.stderr.strip()[:80]
            r['files'][f] = o if o in ('unsat', 'sat', 'unknown') else ('error:' + (o + e)[:90])
        except subprocess.TimeoutExpired: r['files'][f] = 'unknown'
    fs = r['files']; r['n'] = len(fs)
    for k in ('unsat', 'sat', 'unknown'): r[k] = sum(1 for v in fs.values() if v == k)
    r['error'] = sum(1 for v in fs.values() if v.startswith('error'))
    print(tag, {k: r[k] for k in ('n', 'unsat', 'sat', 'unknown', 'error')}, flush=True)
    json.dump(res, open(RES, 'w'), indent=0)

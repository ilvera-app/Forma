"""PV4: the three PV3 index lemmas (clamp_idx, rel_idx, code_at) re-proven with z3 AND cvc5, plus a DRUP/drat-trim certificate. Also the four exact rounding lemmas (certificates only when small enough).
usage: python lemmas4/index_dual.py [names]"""
import sys, os, json, time, subprocess
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(H)); sys.path.insert(0, H)
import lowprio
from z3 import *
import lemmas3, certify
OUT = os.path.join(H, '..', 'data4'); CVC5 = os.path.join(H, '..', 'tools', 'cvc5dl', 'cvc5-Win64-x86_64-static', 'bin', 'cvc5.exe')
res = {}
names = sys.argv[1:] or ['clamp_idx', 'rel_idx', 'code_at']
for n in names:
    goal = And(ULT(lemmas3.nb, BitVecVal(2 ** 32, 64)), lemmas3.L[n]())
    r = {}
    s = Solver(); s.set('timeout', 600000); s.add(goal); t = time.time(); r['z3'] = str(s.check()); r['z3_secs'] = round(time.time() - t, 1)
    p = os.path.join(OUT, 'lemma3_%s.smt2' % n); s2 = Solver(); s2.add(goal); open(p, 'w').write('(set-logic ALL)\n' + s2.to_smt2())
    t = time.time(); r['cvc5'] = subprocess.run([CVC5, '--tlimit=900000', p], capture_output=True, text=True, timeout=1000).stdout.split()[0]; r['cvc5_secs'] = round(time.time() - t, 1)
    r['cert'] = certify.certify('lemma3_' + n, goal, os.path.join(OUT, 'certs'))
    r['verdict'] = 'PROVEN-2' if (r['z3'] == 'unsat' and r['cvc5'] == 'unsat') else 'NOT'
    res[n] = r; print(n, r, flush=True)
    json.dump(res, open(os.path.join(OUT, 'lemmas3_dual.json'), 'w'), indent=1)

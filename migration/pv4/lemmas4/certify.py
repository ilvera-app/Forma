"""PV4: machine-checkable certificate for a pure FP / bit-vector goal.
z3 turns the goal into CNF (fpa2bv, bit-blast, tseitin-cnf); a SAT solver (glucose4 from python-sat) solves it and writes a DRUP proof;
drat-trim (separate C program, compiled from the public source) re-checks the proof. UNSAT + 's VERIFIED' = certificate.
Trusted: the CNF encoding of z3 (fpa2bv/bit-blast) and drat-trim. NOT trusted: the SAT solver.
usage (module): certify(name, goal_expr, outdir) -> dict"""
import os, sys, time, subprocess
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(H))
import lowprio
from z3 import *
from pysat.solvers import Solver
DRAT = os.path.join(H, '..', 'tools', 'dratdl', 'drat-trim.exe')
def certify(name, goal, outdir, timeout=3000, solver_name='glucose4'):
    os.makedirs(outdir, exist_ok=True); res = {'name': name}
    t0 = time.time()
    g = Goal(); g.add(goal)
    t = Then('simplify', 'propagate-values', 'fpa2bv', 'simplify', 'bit-blast', 'simplify', 'tseitin-cnf')
    sub = t(g)[0]
    dim = sub.dimacs()
    lines = [l for l in dim.split('\n') if l and not l.startswith('c')]
    hdr = lines[0].split(); nv, nc = int(hdr[2]), int(hdr[3])
    clauses = [[int(x) for x in l.split()[:-1]] for l in lines[1:]]
    res.update(vars=nv, clauses=len(clauses), cnf_secs=round(time.time() - t0, 1))
    cnf_path = os.path.join(outdir, name + '.cnf'); open(cnf_path, 'w').write('p cnf %d %d\n' % (nv, len(clauses)) + '\n'.join(' '.join(map(str, c)) + ' 0' for c in clauses) + '\n')
    t1 = time.time()
    s = Solver(name=solver_name, bootstrap_with=clauses, with_proof=True)
    sat = s.solve()
    res['sat'] = bool(sat); res['sat_secs'] = round(time.time() - t1, 1)
    if sat: res['verdict'] = 'SAT (goal NOT proven)'; return res
    proof = s.get_proof(); pp = os.path.join(outdir, name + '.drup')
    open(pp, 'w').write('\n'.join(proof) + '\n'); res['proof_lines'] = len(proof)
    t2 = time.time()
    p = subprocess.run([DRAT, cnf_path, pp, '-t', str(timeout)], capture_output=True, text=True, timeout=timeout + 60)
    out = p.stdout
    res['drat_secs'] = round(time.time() - t2, 1); res['drat'] = [l for l in out.split('\n') if l.startswith('s ') or 'VERIFIED' in l][:2]
    res['verdict'] = 'CERTIFIED' if 's VERIFIED' in out else 'NOT-VERIFIED'
    return res
if __name__ == '__main__':
    import lemmas3, json
    out = {}
    for n in sys.argv[1:]:
        f = lemmas3.L[n]
        from sem import BitVec as _b
        nb = lemmas3.nb
        goal = And(ULT(nb, BitVecVal(2 ** 32, 64)), f())
        out[n] = certify('lemma3_' + n, goal, os.path.join(H, '..', 'data4', 'certs')); print(n, out[n], flush=True)

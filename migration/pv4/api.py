"""Simple call for the gate (cp1): verify(lib, name, rust_file) -> dict(verdict, bounds, counterexample, why).
verdict is one of PROVEN / BOUNDED / REFUTED / UNKNOWN. Needs the function in sx1 terms (data/terms.json) and printed typed Rust (ty1 dialect).
CLI: python api.py LIB NAME RUST_FILE [BOUND] [TYPES_CSV RET]"""
import subprocess, json, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))


def verify(lib, name, rust_file, bound=4, types_csv='', ret='', timeout=600):
    cmd = [sys.executable, 'rust_p2.py', 'one', str(bound), lib, name, os.path.abspath(rust_file)]
    if types_csv or ret: cmd += [types_csv, ret]
    env = dict(os.environ, OMP_NUM_THREADS='2')
    try:
        p = subprocess.run(cmd, cwd=HERE, capture_output=True, text=True, timeout=timeout, env=env)
    except subprocess.TimeoutExpired:
        if os.name == 'nt':  # the timed-out prover can leave its test exe running forever (seen 2026-11-28)
            subprocess.run(['taskkill', '/F', '/IM', 'one_%s_*' % lib], capture_output=True)
        return {'verdict': 'UNKNOWN', 'bounds': None, 'counterexample': None, 'why': 'timeout'}
    for ln in p.stdout.splitlines():
        if ln.startswith('P2RESULT '): return json.loads(ln[9:])
    return {'verdict': 'UNKNOWN', 'bounds': None, 'counterexample': None, 'why': 'no result: ' + p.stderr[-200:]}


if __name__ == '__main__':
    a = sys.argv
    print(json.dumps(verify(a[1], a[2], a[3], int(a[4]) if len(a) > 4 else 4, a[5] if len(a) > 5 else '', a[6] if len(a) > 6 else ''), indent=1))

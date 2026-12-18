"""e2e prover glue (PR2). Runs the pv4 prover (pv4/rust_p2.py, file NOT changed) with the glue the e2e loop needs:
  1. big stack + high recursion limit (same as pv4/big.py)            -> no RecursionError on deep terms
  2. types given as a JSON list (record types keep their ',')          -> PR1 fix P2
  3. compile against the t4 helper library (e2e/runtime/rt4, built from t4/ty1/rt/rtlib.rs) -> PR1 bucket P1
  4. plant mode on any file/types: PV_RES = JSON rows, PV_RDIR = folder of prover-layout .rs files
  5. Rust-side models of the t4-only helpers (e2e/pv_t4helpers.py), each listed in pr2/TRUST_ADD.md
The glue only rewrites path/argument lines of rust_p2.py in memory (each must match exactly once); proof rules are untouched.
usage: python pv_glue.py one BOUND LIB NAME RS_FILE TYPES_JSON RET      |   python pv_glue.py plant BOUND - NPLANT (env PV_RES, PV_RDIR, P2ONLY, P2TAG)"""
import sys, os, threading, json
PV4 = (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[1].as_posix()) + '/pv4')
E2E = (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[1].as_posix()) + '/e2e/')
RT4 = os.environ.get('PV_RTDIR', E2E + 'runtime/rt4')
sys.path.insert(0, (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[1].as_posix()) + '/n9')); import race; race.install()
os.chdir(PV4)
sys.path.insert(0, PV4)
sys.path.insert(1, E2E)
sys.setrecursionlimit(1000000)
threading.stack_size(128 * 1024 * 1024)

src = open(PV4 + '/rust_p2.py', encoding='utf-8').read()
SUBS = [
    ("RES = json.load(open('../t3/ty1/out/results.json', encoding='utf-8'))",
     "RES = json.load(open(os.environ.get('PV_RES', '../t3/ty1/out/results.json'), encoding='utf-8'))"),
    ("RDIR = 'rust'; T3DIR = '../t3/ty1/out/rust'; RTDIR = '../t3/ty1/out/rtlib'",
     "RDIR = os.environ.get('PV_RDIR', 'rust'); T3DIR = '../t3/ty1/out/rust'; RTDIR = %r" % RT4),
    ("types = sys.argv[6].split(',') if len(sys.argv) > 6 and sys.argv[6] else (row['types'] if row else None)",
     "types = (json.loads(sys.argv[6]) if sys.argv[6].startswith('[') else sys.argv[6].split(',')) if len(sys.argv) > 6 and sys.argv[6] else (row['types'] if row else None)"),
    # PR4 (e2e/pv_pr4.py): Vec parameters as symbolic sequences (reduce rewrite + loop invariant also when a Vec parameter is present)
    ("    f = D['funcs'][idx]" + chr(10), "    f = __import__('pv_pr4').prep_js(D['funcs'][idx], row['types'])" + chr(10)),
    ("and os.environ.get('NOINV') != '1' and primonly:", "and os.environ.get('NOINV') != '1' and (primonly or __import__('pv_pr4').ACTIVE[0]):"),
]
for a, b in SUBS:
    if src.count(a) != 1:
        print('P2RESULT ' + json.dumps({'verdict': 'UNKNOWN', 'why': 'glue: pv4/rust_p2.py changed, line not found: ' + a[:60]}))
        sys.exit(0)
    src = src.replace(a, b)
code = compile(src, PV4 + '/rust_p2.py', 'exec')
sys.argv = ['rust_p2.py'] + sys.argv[1:]


def go():
    try:
        import pv_t4helpers
        pv_t4helpers.install()
        exec(code, {'__name__': '__main__', '__file__': PV4 + '/rust_p2.py'})
    except SystemExit:
        pass
    except BaseException:
        import traceback; traceback.print_exc()


t = threading.Thread(target=go); t.start(); t.join()

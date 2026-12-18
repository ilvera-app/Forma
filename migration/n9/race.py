"""N9: race z3 and cvc5 on every z3 Solver.check() (no learning). Hook: z3.Solver.check is replaced (install()).
Rules (sound):
 - z3 runs in-process (thread). If it is not done after GRACE s, cvc5 is started on the same assertions (SMT-LIB2).
 - cvc5 'unsat' first  -> z3 is interrupted, answer unsat.   z3 first -> cvc5 is killed, z3's answer is used.
 - cvc5 'sat' is NEVER used alone: we wait for z3 (it has the model). z3 unsat vs cvc5 sat = DISAGREEMENT -> 'unknown' + loud log.
 - cvc5 unknown / error / timeout is ignored (never a verdict). A timeout is never 'unsat'.
 - cvc5 never gets more time than z3's own timeout. Off switch: env RACE=0."""
import os, sys, re, time, json, subprocess, threading, tempfile
import z3
H = os.path.dirname(os.path.abspath(__file__))
CVC5 = (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[1].as_posix()) + '/pv4/tools/cvc5dl/cvc5-Win64-x86_64-static/bin/cvc5.exe')
GRACE = float(os.environ.get('RACE_GRACE', '0.3'))
DEFAULT_MS = int(os.environ.get('RACE_DEFAULT_MS', '60000'))
LOG = os.environ.get('RACE_LOG', H + '/out/race_log.jsonl')
DIS = os.environ.get('RACE_DIS', H + '/out/race_disagree.log')
_orig_check = z3.Solver.check
_orig_set = z3.Solver.set
IDLE = 0x40 | 0x08000000 if os.name == 'nt' else 0
STAT = {'checks': 0, 'raced': 0, 'cvc5_won': 0, 'z3_won': 0, 'disagree': 0, 'cvc5_sat_wait': 0}
_tmpdir = tempfile.mkdtemp(prefix='n9race_')

def _set(self, *a, **k):
    if len(a) == 2 and a[0] == 'timeout':
        try: self._n9_ms = int(a[1])
        except Exception: pass
    return _orig_set(self, *a, **k)

def _log(rec):
    try: open(LOG, 'a').write(json.dumps(rec) + '\n')
    except Exception: pass

def _run_cvc5(txt, ms):
    p = os.path.join(_tmpdir, 'g%d_%d.smt2' % (os.getpid(), threading.get_ident() % 100000))
    src = '(set-logic ALL)\n' + re.sub(r'seq\.nth_[iu]', 'seq.nth', txt)
    open(p, 'w').write(src)
    return subprocess.Popen([CVC5, '--tlimit=%d' % max(ms, 1), p], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, creationflags=IDLE), p

def _cvc5_answer(proc):
    try: o = proc.stdout.read()
    except Exception: o = ''
    w = (o.strip().split('\n') or [''])[0].strip()
    return w if w in ('unsat', 'sat') else 'unknown'

def check(self, *assumptions):
    if os.environ.get('RACE') == '0' or assumptions:
        return _orig_check(self, *assumptions)
    STAT['checks'] += 1
    ms = getattr(self, '_n9_ms', DEFAULT_MS)
    try: txt = self.to_smt2()
    except Exception: return _orig_check(self)
    res = []
    def work():
        try: res.append(_orig_check(self))
        except BaseException as e: res.append(e)
    t0 = time.time()
    th = threading.Thread(target=work); th.start(); th.join(GRACE)
    if not th.is_alive():
        r = res[0]
        if isinstance(r, BaseException): raise r
        return r
    STAT['raced'] += 1
    try: proc, path = _run_cvc5(txt, ms - int(GRACE * 1000))
    except Exception:
        th.join(); r = res[0]
        if isinstance(r, BaseException): raise r
        return r
    cv = None            # cvc5 answer once finished
    try:
        while th.is_alive():
            if cv is None and proc.poll() is not None:
                cv = _cvc5_answer(proc)
                if cv == 'unsat':
                    z3.main_ctx().interrupt(); th.join()
                    r = res[0]
                    if isinstance(r, BaseException): raise r
                    if r == z3.sat:      # z3 finished sat in the same instant
                        return _disagree(self, txt, ms, 'z3 sat / cvc5 unsat', t0)
                    STAT['cvc5_won'] += 1
                    _log({'ms': ms, 'winner': 'cvc5', 'z3': str(r), 'cvc5': cv, 's': round(time.time() - t0, 3)})
                    return z3.unsat
                if cv == 'sat': STAT['cvc5_sat_wait'] += 1
            th.join(0.02)
        r = res[0]
        if isinstance(r, BaseException): raise r
        if cv is None:
            if proc.poll() is not None: cv = _cvc5_answer(proc)
        STAT['z3_won'] += 1
        if cv is not None and ((cv == 'sat' and r == z3.unsat) or (cv == 'unsat' and r == z3.sat)):
            return _disagree(self, txt, ms, 'z3 %s / cvc5 %s' % (r, cv), t0)
        if cv == 'sat' and r == z3.unknown:
            pass   # cvc5 sat alone is not used (no model): stays unknown
        _log({'ms': ms, 'winner': 'z3', 'z3': str(r), 'cvc5': cv, 's': round(time.time() - t0, 3)})
        return r
    finally:
        try:
            if proc.poll() is None: proc.kill()
            proc.wait(5)
        except Exception: pass
        try: os.remove(path)
        except Exception: pass

def _disagree(self, txt, ms, what, t0):
    STAT['disagree'] += 1
    keep = os.path.join(H, 'out', 'DISAGREE_%d.smt2' % int(time.time() * 1000))
    try: open(keep, 'w').write(txt)
    except Exception: pass
    msg = '!!! N9 SOLVER DISAGREEMENT (%s) -> UNKNOWN. goal saved: %s' % (what, keep)
    sys.stderr.write(msg + '\n'); sys.stderr.flush()
    try: open(DIS, 'a').write(msg + '\n')
    except Exception: pass
    _log({'ms': ms, 'winner': 'DISAGREE', 'what': what})
    return z3.unknown

def install():
    z3.Solver.check = check; z3.Solver.set = _set

import atexit
atexit.register(lambda: _log({'STAT': STAT, 'pid': os.getpid()}))

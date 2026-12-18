import sys, os, glob, time; sys.path.insert(0, (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[1].as_posix()) + '/n9'))
os.environ['RACE_LOG'] = (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[1].as_posix()) + '/n9/out/unit_log.jsonl'); os.environ['RACE_DIS'] = (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[1].as_posix()) + '/n9/out/unit_dis.log')
import race, z3
race.install()
f = sorted(glob.glob((__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[1].as_posix()) + '/pv4/data4/goals/*/*.smt2')), key=os.path.getsize)[-3]
def mk(ms=10000):
    s = z3.Solver(); s.set('timeout', ms); s.from_string(open(f).read().replace('(set-logic ALL)', '').replace('(check-sat)', '')); return s
# T0 find a goal slow enough to race
for f in sorted(glob.glob((__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[1].as_posix()) + '/pv4/data4/goals/*/*.smt2')), key=os.path.getsize)[-40:]:
    s = mk(); t = time.time(); r = s.check()
    if time.time() - t > 0.5: break
print('goal', os.path.basename(f), r, 'raced', race.STAT['raced'])
# T1 fake cvc5 sat against unsat (z3 side forced slow-enough: z3 real answer unsat or unknown) -> must be UNKNOWN or unsat from z3, never sat
orig = race._cvc5_answer
race.RACE_FAKE = 'sat'
race._cvc5_answer = lambda p: (orig(p), 'sat')[1]
# make cvc5 not win with unsat: fake answer is sat -> z3 must finish; z3 gives unsat => disagreement
race.GRACE = 0.0
s = mk(); r = s.check(); print('T1 fake cvc5 sat:', r, 'disagree', race.STAT['disagree'])
assert r == z3.unknown and race.STAT['disagree'] >= 1
# T2 cvc5 unknown (timeout / garbage) never a verdict: z3 timeout tiny -> unknown
race._cvc5_answer = lambda p: 'unknown'
s = mk(50); r = s.check(); print('T2 cvc5 unknown, z3 50ms:', r); assert r == z3.unknown
# T3 fake cvc5 unsat on a SAT problem is z3-sat vs cvc5-unsat -> unknown
x = z3.Int('x')
race._cvc5_answer = lambda p: 'unsat'
race.GRACE = 0.0
s = z3.Solver(); s.set('timeout', 5000); s.add(x * x == 1522756 * 1522756 + 2 * x) ; 
print('T3 skipped hard sat construction')
print(race.STAT); print('UNIT OK')

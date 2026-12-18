# outside1: the outside world inside the wish (toy, 2026-11-23)
(Written by a helper agent; saved by the main session.)

## Summary
1. Four outside ideas on top of core1: read(key)->str, write(key,str), now()->num, send(msg)->bool, plus `when cond [calls]`.
2. Outside world = a SCRIPT (a queue of answers per kind); used up -> read "" (missing key), now 0, send false. Deterministic, replayable.
3. "Same behaviour" = same result AND same TRACE (event = call, args, answer, in order). Wish = table of (input, script) -> (result, trace). Old program = oracle.
4. Split rule: first step | rest (rest gets inputs + earlier answers + the REMAINING script). Kernel check (children in order give exactly the parent trace and result): 0 failures on 3,211 pairs; 2 bad rules fail on 869 and 1,738.
5. Builder rebuilds from the wish only (small search for call arguments, when-conditions, result) with edge questions (empty string, missing key, failing send, clock jumps, answer = input, long strings, candidate's own literals +-1).
6. FINAL fresh seed 4 (180 hidden programs): built 82.8%, right 81.1%, WRONG 1.7% (3 = 2.0% of built), can't 17.2%. Small: 93.3% right, 0 wrong.
7. Judge separate code (own evaluator printing JavaScript, about 1,700 fresh cases per program). Wrong ones: 2 "missing call", 1 "result only".
8. Must-fail controls: 2,580 mutants (swap two writes, drop an unused read, extra call, changed argument): judge caught 100%, wish table 100%. A RESULT-ONLY judge MISSED 96.1%: the trace is needed.
9. Pass lines: 1-3 PASS, 4 FAIL (2.0% wrong of built, limit 1%), 5-8 PASS, 9 not shown (timing unreliable under load).
10. Effects are inside the wish and rebuilt with correct traces in 81%, but NOT always right: rare branches are the weak spot.

## Table (seed 4; 60 programs per bucket; small 1-2 steps, mid 3-4, big 5-6)
| bucket | built | right | WRONG | can't | questions/prog |
|---|---|---|---|---|---|
| small | 93.3% | 93.3% | 0 | 6.7% | 325 |
| mid | 85.0% | 81.7% | 3.3% | 15.0% | 382 |
| big | 70.0% | 68.3% | 1.7% | 30.0% | 343 |
| ALL | 82.8% | 81.1% | 1.7% | 17.2% | 350 |
Dev: seed 2 84.4% right, 0 wrong; seed 3 83.3% right, 4.5% wrong of built (older questions). Two identical final runs gave the same numbers. Can't: 29 "time", 2 "no program found"; always visible.

## Wrong cases
- #111 "missing call": hidden `when(eq("ok", p0)) write(...)`; rebuilt has no such step; no question ever sent p0 = "ok" (the rebuilt program has no hint of that literal).
- #178 "missing call": hidden `when eq("cfg/", p1) write(...)`: same cause.
- #79 "result only": rebuilt `not(p2)`, hidden `eq(c0, if(p2,"log",c0))` (c0 a read answer): differs at p2 = true with answer "log".
MAIN SESSION NOTE: core1_fix's Q1 used the OLD program's own constants to choose questions (allowed: READ has the old code). This builder used only a fixed set + what the wish shows, so it never asked "ok" or "cfg/". Asking with the old program's literals would very likely catch #111 and #178 (proposal, not run).

## TESTED vs PROPOSAL
- TESTED (toy): trace meaning, split rule kernel check, rebuild, questions with scripts, judge, controls; evaluator A vs B agree on 100,000 cases, 5/5 evaluator mutants caught.
- PROPOSAL: real files/network/retries/time zones/other systems; state that changes between calls (the fake world answers by order, a write does not change a later read); concurrency.
- Likely fixes (not run on a fresh seed): fractional and paired clock answers; inputs equal to literals seen anywhere (incl. the old program).

## Limits
Toy: strings, numbers, booleans (no lists/records), at most 6 steps, small constant set. Build limit: expressions up to size 6, 20 s per program (all "can't" from search size). Dev seeds looked at while building. Timing unreliable (PC loaded; up to 7 processes). Judge = tests, not proof. Order-based fake world.

## Files and re-run (toyworld/outside1/)
PASS_LINES.md, eff.ts, build.ts, judge.ts, checks.ts, run.ts, run.sh, summarize.ts, results/. `node checks.ts 9`; `export SMAX=6 CAP=300000 LIMIT=20000; sh run.sh f4 60 4 3`; `node summarize.ts <tag>`.

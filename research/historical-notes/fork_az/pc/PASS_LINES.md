# PC PASS LINES (written BEFORE any result, 2026-12-06)
Path C: start from ZERO. Only the 14 primitives (and or xor add mul sub andn shl shr sar slt sltu neg not) + leaves (inputs, small constants, same leaf set as t2). No helpers.
Worlds: U6 (1 input, 6 bit), U8 (1 input, 8 bit; the 6 width-specific tasks), B4 (2 inputs, 4 bit), T3 (3 inputs, 3 bit). Same 40 bit-trick tasks as fork_az/taste/t2.
Learned concept = pattern with <=2 holes, body 2-5 primitive ops, costs 1 step when used. Accepted only if it shortens solutions of HELD-OUT solved tasks (gain >= 2 steps, >= 2 tasks).
Curriculum = random programs (primitives + current concepts) -> exact gate (new behaviour, not trivial = needs >= 3 steps now, solved by the current system within budget).
Systems: LEARNED (from zero), PLAIN (primitives only, same budget), RANDOM (random fragments of the same training trees, same count + body sizes, 3 draws per seed), TEXTBOOK (hand library given up front).
Budget: equal candidate budget per world for all systems (same memory cap). 3 seeds for LEARNED and RANDOM.
"Unreachable set" U = of the 40 tasks, those PLAIN does not solve at the final budget (computed from the PLAIN run, which is a baseline, not a result of the method).
"Solved" = engine found a program AND it passes exhaustive wide check AND masked-shift check (strict, like t2). A concept-using program is expanded to primitives before the check.

- PC-0 (early kill): after round 1 (from zero) LEARNED library lets the system solve >= 1 held-out random task (certified: PLAIN with full 4-op enumeration does not solve it) that PLAIN at the same budget does not. If not: STOP, report fail.
- PC-1 (main): after >= 3 rounds from zero, LEARNED solves >= 3 tasks of U (verified strictly), in all 3 seeds (min over seeds >= 3).
- PC-2: LEARNED beats PLAIN on held-out random certified (min >= 5 ops) tasks: solve count >= 1.5x PLAIN and difference > 0 in 3/3 seeds.
- PC-3: LEARNED beats RANDOM: on the same held-out set, LEARNED seed-mean > RANDOM mean + 2 sd (sd over RANDOM draws, 9 libs), and on U count LEARNED mean >= RANDOM mean + 1.
- PC-4 (ladder): report per witness-size band (5-6, 7-8, 9-10, 11-12) solve rate for every system. Pass if LEARNED reaches a band PLAIN has < 10% in, with >= 30% solved there, in 3/3 seeds.
- PC-5 (from-zero cost): report TEXTBOOK vs LEARNED on U and held-out. No pass line; plain numbers.
- PC-6 (honesty): every learned concept listed with body; mark trivial composites (equal to a function reachable in <= 2 plain ops) and known textbook idioms. Lines about "new concepts" count only non-trivial ones.
- Any line missed = FAIL, reported as FAIL. Pass lines are not changed after seeing numbers; changes of design after seeing numbers are listed as such.

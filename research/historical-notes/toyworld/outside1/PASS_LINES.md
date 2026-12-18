# outside1 pass lines (written BEFORE the final run; not to be changed)

Setting: effect ideas read(key)->str, write(key,str), now()->num, send(str)->bool (+ `when` = run calls only if a condition holds).
Outside world = a SCRIPT of answers (queue per kind). Wish = table (input, script) -> (result, trace). Trace event = (call, args, answer).
Hidden programs: 3 buckets (small 1-2 steps, mid 3-4, big 5-6), N per bucket, seeded. Dev seeds 2 and 3 may be looked at; the FINAL run is fresh seed 4 only.
Judge = judge.ts (own evaluator that prints JavaScript and runs it with its own fake world, own inputs and scripts, >= 1,500 fresh cases per program).
"Wrong" = built but differs from the hidden program on any judge case in result OR in the trace (call kind, argument, answer, order, count).

1. Counts add up (built = right + wrong; + can't = all). 0 built programs fail their own table / own questions.
2. Evaluator check: evaluator A (hand) and B (printed JavaScript, node) agree on >= 100,000 random (program, input, script) cases: 0 mismatches. 5 of 5 evaluator mutants caught.
3. Split rule (prefix | suffix, children run in order on the remaining script): kernel check fails 0 times over >= 2,000 (program, cut) pairs; both bad-rule controls (suffix restarts the script; suffix runs before prefix) fail on > 0 pairs.
4. FINAL seed: wrong-of-built <= 1% overall and 0 in the small bucket.
5. FINAL seed: right >= 60% of all programs, small bucket right >= 90%.
6. Every WRONG program is listed with its class (extra call / missing call / reordered / wrong argument / wrong answer use / result only / other) and the first differing case, and looked at.
7. Must-fail controls on hidden programs (mutants: swap two adjacent writes; drop a read whose answer is unused; add an extra call; change a call argument): the judge catches >= 99% of mutants whose calls really differ,
   and 100% of them are also caught by comparing against the wish table of the original. A judge that compares only the RESULT (ignores the trace) misses >= 50% of these mutants (shows the trace is needed).
8. Judge inputs/scripts come from judge.ts only (it does not import the question generator); >= 1,500 cases per program.
9. Total wall time of the final run under 30 minutes with at most 4 processes.

# outside2 pass lines (written BEFORE the final runs; not to be changed)

Part A = outside1 world (order-based script) with better QUESTIONS (old program's literals, neighbours, pairs, fractional/paired clock, read answers = literals).
Part B = stateful world (key-value store): write(k,v) changes a later read(k); script = INITIAL store (function key->value) + now/send answers.
Final runs: A on seed 4 and fresh seed 5 (60 per bucket, 180 programs); B on fresh seed 6 (60 per bucket). Baseline = outside1 questions run by the same code (OLDQ=1) on seed 5.
Judges: judge.ts (outside1's, unchanged logic) AND judge2.ts (NEW, separate code: every literal of the hidden program + neighbours, pairs across params, literal read answers, fractional/paired clocks). WRONG = differs on either judge.

A1. Counts add up (built = right + wrong; + can't = all); 0 built programs fail their own wish table.
A2. Seed 5 (fresh): wrong-of-built = 0 (both judges), small bucket 0 wrong.
A3. Seed 4: wrong-of-built <= 1%.
A4. Can't (all programs): not more than 3 points above outside1 on seed 4 (17.2% -> at most 20.2%) and not more than 3 points above the OLDQ baseline on seed 5.
A5. Right (all programs) on seed 5 not more than 3 points below the OLDQ baseline on seed 5.
A6. Every WRONG program is listed with class and first differing case, and looked at.
A7. The hidden "ok" / "cfg/" cases (seed 4 #111, #178) are no longer wrong (right or can't).
B1. Counts add up; 0 built programs fail their own wish table.
B2. Dependence: >= 50% of B hidden programs have at least one read that returns a value written earlier in the same run (checked on 200 random runs each); the stateful world really differs from the order-based world on them.
B3. Evaluator check: stateful world A (eff.ts) vs judge's own stateful world agree on >= 50,000 random cases, 0 mismatches.
B4. FINAL seed 6: wrong-of-built <= 1% overall and 0 in small bucket.
B5. FINAL seed 6: right >= 60% of all programs; can't <= 35%.
B6. Must-fail controls: mutant = swap a write with a later dependent read (same key, moved before the write). Of mutants that really differ in the stateful world: judge catches 100%, wish table (30 rows) catches 100%. The same mutants under the OLD order-based world are missed by an order-based judge on > 0 (shows why the stateful world is needed).
B7. Every B WRONG program is listed with class and first differing case, and looked at.
B8. Wall time of the final runs under 60 minutes total, at most 4 processes.

# TASTE-EFF report (2026-12-07). Everything here is a PROPOSAL, measured once.

## One line
Efficiency CAN be measured exactly enough to be a taste axis, but different GROWTH CLASSES are rare in real twins (0 of 87 pairs in the clean sets, about 4 of 40 in loose auto-twins). Plain SPEED gaps (2x or more) are common (about half of the hand-named pairs). The idea "more efficient asymptotically = what a reader calls better" could NOT be tested as written (too few pairs).

## What I built (all in fork_az/guided/eff/)
- PROFILER (prof.js, fit.py, cls.py). Runs under node --permission (no writes, no child process, empty env, network blocked), one process, Idle priority, time limit per call.
  - STEP COUNTER: source is rewritten (TypeScript parser) to count loop turns and function calls, plus built-in calls weighted by the size they touch (indexOf, slice, concat, sort, spread, Object.keys ...). Deterministic. Blind spots: regex backtracking, native code (JSON.parse, btoa), for-in key collection.
  - WALL CLOCK: calibrated batches, 3-9 batches per size, minimum taken, warm-up, copies of the input only when the function changes its input, bootstrap over batches for confidence. Also heap growth per call (reported, not used for rulings).
  - Sizes n, 2n, 4n ... (string length, array length, object keys, number magnitude). Many input shapes (random, repeated, spaces inside, quote characters, nested, sorted ...). Class = worst shape.
  - Classes: C constant, L log, S sqrt, N linear (n log n merged on purpose), Q quadratic, K cubic, E exponential. Fit = relative-error least squares + BIC; a 3-microsecond gate calls tiny growth constant.
- Twin sets: 207 hand-named members (t1), strict twin = same group, other package family, other source, IDENTICAL result on all 2,206 inputs (8 probe domains 1,252 + pd edge battery 954), two clean runs. Result: 13 twin sets, 38 functions, 45 pairs.
- Boolean exact search in C (bexact.c) and bit-trick comparison (bit_cmp.py).

## Pass lines (PASS_LINES.md, written first) and results
| line | needed | got | result |
|---|---|---|---|
| S1 false positives | 0 of 8 constant dummies above C, both modes | 0 of 8 (wall, 2 runs) and 0 of 8 (steps) | PASS |
| S2 accuracy (29 synthetic, not 30: I wrote 29) | >= 85% | main mode 29/29 against my labels. BUT one label was wrong: q_slice_loop (s.slice(i) in a loop) I labelled quadratic; V8 measures linear in both wall runs; my step counter prices slice as a copy. Against measured truth 28/29. Wall alone 24/29 (misses: 3 log functions below the 3-microsecond gate, 1 noisy join, the slice label). Steps alone 28/29 (regex backtracking is invisible to the counter; I fixed "regex = wall mode" in advance in an_synth.py but after seeing the pilot) | PASS, with the caveats |
| S3 shuffled sizes | real class survives <= 10% of shuffles | mean 4.5%, max 9% | PASS |
| S4 determinism | steps 100%, wall same class twice >= 90% | steps identical 29/29 and 143/143 real; wall 28/29 synthetic, 139/143 real | PASS |
| S5 steps vs wall agree on real functions | >= 80% | 125/139 = 90%. Disagreements are the blind spots: native btoa/JSON.parse (steps say C, wall N) and upperCaseFirst (steps say N because slice is priced as copy, wall says C: the counter is WRONG there) | PASS |
| D1 data | >= 10 twin sets with >= 2 profilable members | 13 sets | PASS (thin) |
| F2 hand check of 20 profiler-found differences: >= 16 real | needed 16 of 20 | only 15 exist to check (4 hand-named pairs, 2 refactor pairs, 9 loose pairs); 5 real | FAIL |
| B2 textbook covered by the front | 20/20 | 20/20 at 7 gates (at 6 gates only 18/20: two_of4 and one_of4 need 7). | PASS |
| R2 taste ruling vs growth class (30 pairs) | >= 80% agree | only 3 pairs had both a real class difference and a blind ruling (all 3 tie, ties count as disagree) = 0/3. Not testable. | FAIL |
Tuning disclosure: I ran a pilot synthetic wall run first. After it I changed the harness (reuse input when not modified, warm-up), set the 3-microsecond gate, and fixed the counter weights (slice, spread, Object.keys). So S1-S5 are not fully blind.

## Part 2: real twins (how many contain different growth classes?)
- 13 clean hand-named twin sets, 45 pairs, 171 pair-shape comparisons: 10 flagged in 4 pairs (base64 btoa vs loop, escape-html vs html-escaper, two JSON parser pairs). I read all: 0 real. Every one is a counter blind spot (native code, regex) or wall noise. So: 0 of 45 pairs, 0 of 13 sets.
- Refactor rewrites (pl: 472 of 1,012 old/new pairs are identical on >= 1,000 inputs; random 80 sampled, 42 had a profilable shape, 285 pair-shapes): 5 flagged shapes in 2 pairs, 0 real (object-inspect: same code, noise; dot-prop isEmptyObject: for-in vs Object.keys, both linear in wall, counter blind to key collection).
- Loose auto-twins (random 40 of the 184 pd clean pairs, many NOT really the same job): 239 pair-shapes, 9 pairs with a class difference in BOTH wall runs, same direction. Hand check: 5 real, 4 noise.
  - REAL, same job: upper-case-first (constant) vs @ironarachne/words capitalize (linear: it spreads the whole string with [...word] to get the first letter). normalize-space-x normalizeSpace (QUADRATIC on text 'a' + many spaces + 'b': 0.30 ms at n=512, 157 ms at n=8192, a regex-trim pitfall) vs nhb-toolbox trimString (linear). pathe extname (normalizes the whole path first) vs path-browserify extname (scans from the end, early exit). underscore.string quote (join copies) vs valibot _stringify (template, no copy): real but microseconds.
  - Real class difference but NOT the same job: sinon restoreObject vs assertWrap.
  - Noise: inflection pluralize pair, pretty-format pair, sqlstring pair, trim-right pair (same class, 70x constant gap).
  - Also found: trim-right-x trimRight2016 and string-extended trimRight are both quadratic on the spaces shape (same class as each other, so no difference between them).
- Plain answer: growth-class differences between real twins are RARE: 0 of 87 pairs in the clean sets, about 4 real of 40 in loose pairs, and every real one needed an adversarial input shape (spaces inside, whole-string spread). In the clean sets only constant factors differ.
- Constant factors are common: of 154 pair-shapes above 20 microseconds, 45 have a gap of 2x or more in both wall runs (8 of 13 sets), 17 have 5x or more (5 sets), 4 have 10x or more (all base64: native vs hand loop). Of 38 measured pairs, 18 have a median gap of 2x or more. (Run-to-run noise is real: lodash.isequal on trees moved 2.4x between runs.)

## Part 3: exact worlds
- Boolean (and, or, xor, not; each op cost 1): 20 classic functions on 3-4 variables, exact search of every circuit up to 7 gates (3 vars: 1.7e9 candidates; 4 vars: 3e10), exact tree-min and depth-min by dynamic programming. Front = (tree ops, depth, DAG ops). Every front point (22) re-checked on ALL rows by an independent evaluator: 0 wrong. File bool_report.json, b3_c7.out, b4_c7.out.
| function | textbook (tree, depth, DAG) | exact tree-min / depth-min | Pareto front found | cheaper? |
|---|---|---|---|---|
| maj3 | 5,3,5 | 4 / 3 | (4,3,4) | yes |
| mux | 4,3,4 | 3 / 3 | (3,3,3) | yes |
| xor3 | 2,2,2 | 2 / 2 | (2,2,2) | no |
| exactly-1-of-3 | 14,5,11 | 4 / 3 | (4,3,4) | yes |
| exactly-2-of-3 | 11,5,11 | 4 / 3 | (4,3,4) | yes |
| all-equal-3 | 8,4,8 | 4 / 3 | (4,3,4) | yes |
| implication chain | 5,3,5 | 4 / 3 | (4,3,4) | yes |
| not-all-equal-3 | 8,4,8 | 3 / 2 | (3,2,3) | yes |
| parity4 | 3,3,3 | 3 / 2 | (3,2,3) | yes (depth) |
| 2-bit equal | 5,3,5 | 4 / 3 | (4,3,4) | yes |
| 2-bit less | 8,4,8 | 6 / 4 | (6,4,6) | yes |
| 2-bit >= | 9,5,9 | 6 / 4 | (7,4,6) and (6,5,6) | yes |
| 2-bit add, bit 1 | 3,2,3 | 3 / 2 | (3,2,3) | no |
| 2-bit add, carry | 5,3,5 | 5 / 3 | (5,3,5) | no |
| at-least-2-of-4 | 11,6,11 | 7 / 3 | (7,3,7) | yes |
| exactly-1-of-4 | 27,7,18 | 7 / 3 | (7,3,7) | yes |
| (a&b)^(c&d) | 3,2,3 | 3 / 2 | (3,2,3) | no |
| (a or b)&(c or d) | 3,2,3 | 3 / 2 | (3,2,3) | no |
| (a&b) or (b&c) or (c&d) | 5,3,5 | 4 / 3 | (4,3,4) | yes |
| a?b:(c^d) | 5,3,5 | 5 / 3 | (5,3,5) and (5,4,4) | no (trade-off only) |
- Count strictly cheaper than my textbook (not worse on any axis, better on one): 14 of 20. Plain caveat: my textbooks for several are naive sums of products; the cheaper forms are well-known simplifications. NOTHING NEW was found. A real trade-off front (more than one point) exists for only 2 of 20 (2-bit >=, a?b:(c^d)). Cost trade-offs between axes are rare; the minimum on one axis is usually also the minimum on the others.
- Control (shuffled rows, same number of ones): classics have mean tree-min 4.2 and depth-min 2.8; random tables with the same count of ones 4.6 and 3.0. In this tiny world the classics are barely simpler than random functions.
- Bit tricks (t2 and pe programs, pe masked-shift judge, both shift rules, widths 8/16/32/64 where generic; axes tree ops, depth, DAG ops, latency-weighted DAG with mul=3, slt=2): 45 distinct found programs: 16 fail the judge (shift or width artefacts, known), 23 equal to a textbook, 5 trade-offs, 1 worse, 0 strictly better. Trade-offs: min, max, minu, maxu use one mul (4 ops vs textbook 5, but weighted 7 vs 6); addovf 4 ops vs 6 but weighted 6 vs 5. (My first script said "strictly better" for lowzero; that was wrong: an equal textbook form exists. Fixed.) No new bit trick, no cheaper trick.

## Part 4: taste rulings (an ASSUMPTION, not a result)
- I (a model, not a human) ruled 45 hand-named pairs blind from the code, and a 20-pair loose sample (all ties), hashes in rulings.sha, before any real profile result was looked at.
- Pairs with different growth classes and a blind ruling: 3, all ties = 0/3 agree. Needed 30. FAIL / not testable.
- Substitute (NOT what was asked): rulings vs plain speed. 38 pairs measured. Pairs with a gap of 2x or more: 18; my ruling picked the faster one in 15, called tie in 3, disagreed 0. With a gap of 1.2x or more: 23 agree, 1 disagree, 12 tie. Bias: I know which libraries are fast, so this is not blind to lore. For the two real cases I had not ruled (capitalize, normalizeSpace), my after-the-fact view (not blind) is that a reader prefers the constant/linear one. Only a human ruling decides this.

## Verdict (one line)
Efficiency is exactly measurable (deterministic step counts + calibrated wall clock, controls pass), but as a growth-class axis it almost never separates real twins; as a speed-factor and "bad input shape" axis it separates about half of them.

## 3 best next ideas
1. Make the axis (class, constant factor, worst input shape) and use adversarial shapes (spaces inside text, long repeats, whole-string spread) as a BUG-style probe: all real finds here were of this kind (quadratic regex trim, [...word] spread).
2. Fix the counter blind spots (regex steps by a small matcher, native-call cost table, for-in) so the deterministic number matches the wall clock; then ask the owner to rule 30 real pairs (speed gap vs class) to test the taste claim with a human.
3. Boolean/bit worlds: widen to 5 variables with a Pareto front per intent cube and put (tree, depth, DAG) into the arena as score; today only 2 of 20 classics have a real trade-off, so find families where fronts are wide.

## What would make me drop this line
If a bigger clean set (100+ hand-named twin sets) still shows under 2% robust class differences, and a human ruling on 30 speed-gap pairs agrees with "faster is better" no more than a coin flip.

## Safety and limits (plain)
Third-party code only under node --permission, no writes or child processes, cleared environment, network blocked, per-call time limits, 1 process at a time at Idle priority, node heap cap 2 GB, disk C stayed above 100 GB free. No downloads, no money. Did not touch Ilvera OS, e2e/, pv4/, night*/, fork_az/work or the Lean kernel (all inputs read only). One attempt to run a debug job without the sandbox was refused by the permission system and was not retried. My own processes are stopped.
Thin spots: twin sets are only 13 (hand-named, big libraries, mostly wrappers); loose pairs include non-twins; 3 timing runs per case at most; wall clock noise up to 2.4x between runs; counter model is mine and wrong for slice.

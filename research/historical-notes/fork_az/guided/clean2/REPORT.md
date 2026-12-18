# CLEAN2 report (2026-12-10). Plain words. One seed, one run, one rater for the hand part.
Goal: the real error rate of the stored pieces, and where wrong data hides. Target: 99.99% right (0.01% wrong).

## Short answer
- NOT near 99.99%. My best honest number is about 1% of delivered pieces wrong or unsupported (range 0.5% to 1.5%), so about 100 times too high. It is a rough sum of three parts, not one clean measurement.
- The 9.5% "label drift" is NOT 9.5% wrong data. 89% of it is the labelling rule (hard cut-offs), 3.5% is noise, only 0.7% of units show a real change.
- Wrong data hides in 3 places: (1) false twin claims that only show on rare valid strings (95 delivered pieces now, 0.69%), (2) a small weak group (351 pieces, 2.6% of store) with 12% wrong (too slow, 1 differs from original), (3) pieces the original cannot check (14% of store: the original throws on nearly everything I tried).
- A clean claim of 0.01% needs about 30,000 clean audits. Our store has only 13,759 delivered pieces, so it means checking about 10,700 of them (78%) with zero found, and the checks must catch real faults. Today the checks catch only about half.

## Step 1: fresh-input drift (10,109 functions, 480 stored inputs vs 200 fresh)
Control: my recorder reproduced PRED1's number: 962 of 10,108 units (9.52%) change at least one of 9 labels.
| cause | units | share of the 962 | real behaviour? |
|---|---|---|---|
| "at most 2 distinct answers" flips (a rare answer is or is not in the sample) | 436 | 45.3% | no: depends on sample size |
| hard cut-off flip, the rate moved less than 5 points (95% / 50% rules) | 395 | 41.1% | no: recording rule |
| output cut at 100 chars (constant label) | 25 | 2.6% | no: recording |
| clock / random / zone dependent | 34 | 3.5% | noise (already quarantined) |
| moderate shift 5-20 points | 50 | 5.2% | yes, mild |
| large shift 20+ points (rare answers on other inputs) | 22 | 2.3% | yes |
| no fresh result | 0 | 0 | (1 unit in all) |
Real: 72 units = 0.71% of all. Recording artefact: 856 (89%). Noise: 34 (3.5%).
Nondeterminism over all 10,109 (3 re-runs): 369 units (3.65%) differ: 364 clock/random/zone, 5 flaky on identical re-run, 0 order/state. 66% of them have Date/random/locale words in the source; 2.6% of the stable ones do. Of the 369, 368 are ALREADY quarantined by PROVE2. Delivered and nondeterministic: 1 unit of 9,518. So PROVE2's quarantine caught this cause.
Examples: spacetime today/now (clock); nano-string-utils singularize (rate 0.96 to 0.94, a pure cut-off flip); decodeHex (returns an object on 2% of inputs only on the old sample); number-theory prime functions never reached here.
Not found in this data: truncation/timeouts as a drift cause (1 unit), typed-input cause (all 480 and 200 inputs are strings; typed inputs are step 2). The 10,109 units have no behaviour twins among themselves, so I could not test class drift here (done on conf data in step 4).

## Step 2: typed-input splits (conf2 data, 1,140 good classes)
Control: I get the same 488 of 1,140 = 42.8%. 444 of them split ONLY on typed inputs, not on new strings. The most splitting inputs: undefined, -0, false, 0, null, new Number(5), NaN, 1n.
Definition of valid input (mine): a string, plus any type that one member really ACCEPTS and computes with (type branch with a result, String()/Number() on the main argument, JSDoc type). Throwing, returning undefined or passing the value through is NOT acceptance. A class is "not safely interchangeable" if members differ on an input that at least one member accepts, or if the members are different functions whose string answers agree only because strings are outside their real domain.
I read 60 random classes, with real outputs of each member on the splitting inputs (out/an2c.txt, labels out/an2_labels.json).
| class (n=60) | count | share [Wilson 95%] |
|---|---|---|
| I irrelevant: only failure style differs on input nobody accepts (0, null, [] into a string function) | 36 | 60% [47, 71] |
| R real: a member accepts that type and the others differ (json-pointer escape number, isIndex 2**53, pad2, escapeHtml with coerce, miToMs 1e-7) | 10 | 16.7% [9, 28] |
| W wrong domain: different functions or array/object functions; equal on strings only by accident (first, concat, defaults 82 members, max, sample) | 12 | 20% [12, 32] |
| unclear | 2 | 3.3% |
Share of units (class sizes count; big W classes weigh a lot): R+W = 58% [33, 77] of units in typed-split classes. Typed-split classes hold 2,613 of 6,095 class units. So about 25% [14, 33] of the units in twin classes (about 10% of all 14,871 units) are not safely interchangeable beyond strings. R alone: about 2% of all units. Most of the "43%" is harmless by count, but it is NOT zero: the big W classes show that "same fingerprint" on strings says little for non-string functions.
Limits: one rater (me), my own definition, 60 classes only. A second rater may move R/W by several points.

## Step 3: error rate with intervals
Error unit: a delivered piece that, on a valid input (a string), differs from the original package, or is too slow, or is not repeatable. Twin claims are counted separately (below).
Audit: stratified random sample, 450 delivered pieces, 337 original packages fetched (584 with dependencies, tarballs only, deleted after). Fresh inputs: 3,446 strings (conf1 pool + conf2 strings; not used by PROVE1/2 checks). Both run under node --permission with fixed clock and random.
| stratum (store size) | n | wrong | original informative and equal | original silent (vacuous) | no result | rate [Clopper-Pearson 95%] |
|---|---|---|---|---|---|---|
| T2 equal to original (11,481) | 200 | 0 | 194 | 1 | 5 | 0.0% [0, 1.8] |
| T1 original silent before (1,927) | 150 | 0 | 2 | 141 | 7 | 0.0% [0, 2.4] |
| weak: T0+, no result, other (351) | 100 | 12 | 48 | 8 | 32 | 12% [6.4, 20] |
12 wrong = 11 too slow (prime/number-theory functions) + 1 differs from original (cockatiel noop.onSuccess on one input; I did not find why). No result = missing dependencies (react, an unpublished package), fetch failures, batch crashes.
Weighted estimate over the store: 0.31%, but ALL of it comes from the 351 weak pieces. Strata with 0 found: upper 95% bound 1.8% / 2.4%: this sample is too small to resolve 0.1%. Together with PROVE2's 0 of 2,687 (upper 0.14%) the T2 group is under 0.1% against the ORIGINAL.
Hard fact: for 141 of 150 "T1 vacuous" pieces the original still throws or gives under 3 answers on all 3,446 new strings. For these 14% of the store the original is NOT a usable oracle. Another oracle is needed (tests, hand specs).
Twin claims (conf1+conf2 data, not the original): of 1,139 good classes, 70 (6.1%) split on fresh valid strings. 487 delivered pieces sit in them; 95 differ from their class majority (0.69% of delivered). This is a LOWER bound: the 20-input battery sees about 75-80% of known false twins.
Other checks: PROVE2 audit 3b after fixes: 14 of 3,200 = 0.44% [0.26, 0.73], 10 twin disagreement + 4 slow.
Best honest estimate (rough sum, parts overlap little): twin claims ~0.7-0.9% + weak/slow group ~0.3% + original-differential under 0.1% + nondeterminism ~0.01% = about 1% (0.5% to 1.5%). The target 0.01% is about 100 times lower.
How many audits for 99.99% (0 found, 95% confidence): n = ln(0.05)/ln(1-0.0001) = 29,956 clean audits (46,050 at 99%). If 1 bad is found: 47,700; if 2: 63,100. This is because to be sure rare errors (1 in 10,000) are absent you must look at around 3 per 1/rate. Our store: 0.01% of 13,759 is 1.4 pieces. Without replacement, 10,700 clean audits (78% of the store) prove at most 1 bad. If an audit sees a real fault with probability 0.5 (PROVE2 planted faults: about 45-50% detection on new fault families), you need about 60,000 audit-equivalents. So the audit tool must catch about 100% of faults first; the number of audits is the second problem.

## Step 4: cheap triage score (one score for who to audit first)
Score = logistic or small boosted trees on: BIO2 label-free belief; in class/size; conflict (disagreement with class majority on a battery of 20 inputs chosen from TRAINING classes only); drift causes (step 1: other clock/seed/zone, repeat, order, rate shift, source words). Folds: 5, each keeps a whole provenance group and a whole twin class together (10,112 groups, largest 134 units). Lift = share of all bad found by auditing the top 10% (1,487 units). Random = 10%. Control (features shuffled) = 8.8-9.0%.
| target | belief only | + conflict | + drift | all cheap | all + typed (not cheap) |
|---|---|---|---|---|---|
| all bad (1,112) lift10 / AUC | 46% / .72 | 72% / .88 | 60% / .89 | 83% [80, 87] / .94 | 84% / .94 |
| false-twin bad (449) | 18% / .59 | 84% / .96 | 37% / .85 | 84% [78, 89] / .96 | 86% / .97 |
| other bad (clock, random, replay, slow) (663) | 69% / .86 | 70% / .87 | 89% / .95 | 88% [86, 92] / .95 | 88% |
Gradient trees (GB); logistic is within 1-2 points. Battery of 20 inputs alone: test recall of false-twin classes 74-88% per fold (false alarm under 1.3%), higher than CONF2's 42% at 10 inputs, but not comparable: 20 inputs not 10, and the 3,446 inputs include banks written after the missed families were known (tuned, optimistic).
The honest limits: (1) these labels are PROVE2's quarantine. The drift and conflict scores copy the way PROVE2 found bad pieces (clock re-run, class split), so the lift measures how well I re-find known kinds cheaply, not how well I find new kinds. (2) Population B (pieces PROVE1 had NOT quarantined, 196 bad = 1.4%): drift finds 88% in the top 10% (re-finds clock/random); conflict adds nothing there (56% vs belief 58%); belief alone 58% in top 10%, 35% in the top 1%. (3) No score has been tested on bad pieces nobody labelled. The best use: audit the top 10% first (finds ~5-8x more than random per audit).

## Step 5: the state of "no wrong data"
- Honest estimate today: about 1% wrong or unsupported among delivered pieces (0.5-1.5%). The 99.99% goal is NOT reached. Not close.
- What is solid: nondeterminism is handled (1 of 9,518 delivered); against the ORIGINAL the T2 group is under 0.1%; the big old 9.5% drift number was mostly a labelling rule.
- What is open: (a) twin claims (0.7%+): 70 classes with 95 pieces now; (b) 14% of the store has no usable oracle; (c) 351 weak pieces at 12%; (d) non-string behaviour: a quarter of twin-class pieces are not safely interchangeable beyond strings.
What it takes to reach 0.01%:
1. Fix the known: quarantine or split the 70 classes (95 pieces), the 11 slow ones, re-check class claims on 3,446+ inputs (about 2 CPU-hours, no money).
2. A better oracle for the 14% silent pieces: tests from the packages or hand specs.
3. Make claims on "valid input" explicit (stored type per piece), then twin claims on that type only.
4. Audit tool must detect close to 100% of fault families (now about 50% on unseen families). Then ~30,000 clean audit-equivalents or a census of the 13,759 pieces by several independent input makers. A rate this low is only believable as "every piece checked", not as a sample.
Cheapest next steps (in order): (i) quarantine the 95 pieces and the 11 slow ones, re-sample 450 pieces (about 1 hour); (ii) run the 20-input battery plus typed split on all classes and send the top 10% triage to the hand check; (iii) find an oracle for 141 silent pieces by running package tests (needs a plan, no download beyond libraries).

## Files and honesty notes
- clean2/: an1.py (step 1), an2a-d.py (step 2), audit_draw.py, audit_run.py, difforig3.js, an3.py (step 3), an4.py, an4b.py, an5.py (step 4), run3.py + dump3.js + box.js (3 re-runs), out/*.txt = the printed tables.
- Pass lines were written AFTER the numbers (see PASS_LINES.md): not pre-set.
- One unit of the audit (cockatiel) stays unexplained. Package download: 584 npm tarballs, deleted. Nothing outside clean2/ changed except the log lines in fork_az/MASTER.md.
- Every number is from my scripts; I looked at examples (an1.txt, an2c.txt, audit list). The 60-class reading is one rater. The estimate of "about 1%" is a sum of different measurements, not one sample.

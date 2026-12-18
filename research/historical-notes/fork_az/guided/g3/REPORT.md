# G3 REPORT: intent loop v1 with a noisy human (2026-12-07)
Plain words. Pass lines were written first (PASS_LINES.md). Everything here is a PROPOSAL tested in a simulation. The "human" is a program with made-up mistakes (assumptions below). No real person was tested.

## Verdict (one line)
The loop finds the right function 97-99% of the time even with a wrong-answer rate up to 20%, and stays honest about mistakes. But it needs about 12 questions (line said 8), it does NOT beat the baselines 2x, and the neat "negotiation" baseline is cheaper (2.6 questions) when its judge is perfect. L1 FAIL, L4 FAIL. L2, L3, L5, L6, L7, L8 PASS.

## What I built (files in fork_az/guided/g3/)
- Data: 3,343-function text pool (night2/a). The fork_az/pd edge battery (254 nasty inputs: empty, spaces, nbsp, unicode, percent, ...) was run on EVERY pool function (run_edge.py; pd had only 551). It worked for 2,263 functions (1,080 timed out or failed to load: dropped, said plainly). These 2,263 form 1,543 behaviour classes on 450 old + 254 edge = 704 inputs. Group-held-out: the target's package family is removed from the library.
- Strong checker ("right function") = agrees on >= 98% of the old probes AND on >= 98% of the edge inputs (error = error counts as same). Weak checker (J-A) = 90% of old probes.
- Targets: 1,037 of 2,263 functions have a strong twin in another family (45.8%). 300 random ones used (seed 7).
- Loop (sim.py): machine starts from a vague one-line request (the function's NAME words, e.g. "no case"; there are no docs in the data). One question at a time: it picks the input that splits the remaining candidates best, and shows up to 3 different outputs (A/B/C) with a plain-words difference ("A cuts the end, B keeps it"). Human picks, or says "neither", "don't know", "either is fine". When the top 3 answers cover under half of the chance, it asks an OPEN question instead ("what should it give?" - human types the output). It commits when one group of near-twins has >= 90% chance, then asks 3 CHECK inputs (human says right/wrong); majority "wrong" = reject and go on. Cap 40 questions.
- Human model (all ASSUMPTIONS): wrong answer 0/5/10/20% of the time; "I don't know" 10%; "either is fine" half of the time the target's output is not shown; taste stand-in (30% of picks: the human takes the option whose function "handles more inputs", not the true output). Machine knows the noise rate.
- Edge battery only. I did NOT run the E6 breaker stream on the text pool (not done; said plainly). "Units" were not used (no unit set for this pool).

## Honest history (not rounded)
1. First version (pick A/B/C only, commit on one class): 300 targets, NO noise: right 93%, mean 19.9 questions. That already fails L1. Cause: on a spread-out question the target's output is often not among the 3 shown ("neither" teaches little), and near-twins split the chance.
2. I then added two changes AFTER seeing this: open question when the 3 shown answers are weak, and "commit when the near-twin group has 90%". Results below are for this changed version (v1.1). Pass lines were not changed. So v1.1 was tuned on the same 300 targets for one failure; not a clean held-out test.
3. A slow run was killed and the sim was sped up (ignoring tiny chances). Numbers below are from the final run only.

## Results, text pool, 300 targets, strong checker. "right" = final answer is a strong twin. Questions = asked + 3 checks. 95% error bars by bootstrap over targets.
| who | wrong-answer rate | right | mean questions |
|---|---|---|---|
| LOOP | 0% (and no don't-know) | 99.0% [97.7,100] | 11.9 [11.0,12.8] |
| LOOP | 0% + 10% don't know | 99.0% | 12.7 [11.7,13.6] |
| LOOP | 5% + dk | 98.3% [97.0,99.7] | 13.5 [12.5,14.6] |
| LOOP | 10% + dk | 99.0% [97.7,100] | 14.8 [13.7,15.9] |
| LOOP | 20% + dk | 97.0% [95.0,98.7] | 17.8 [16.5,19.0] |
| LOOP taste stand-in | 5% + dk + 30% taste picks | 96.0% [93.7,98.0] | 13.7 [12.7,14.7] |
| LOOP, flat start (no description) | 0% | 99.0% | 13.9 [12.8,14.9] |
| CONTROL: human answers always wrong | 100% | 0.0% | (7.8) |
| R random input | 0 / 10 / 20% | 96.3 / 93.0 / 89.0% | 22.4 / 24.6 / 26.2 |
| F fixed list | 0 / 10 / 20% | 95.7 / 91.3 / 86.7% | 22.4 / 23.6 / 24.5 |
| JA negotiation (perfect judge of the whole function) | 0 / 5 / 10 / 20% | 100 / 93 / 85 / 72.7% | 2.6 / 2.8 / 2.6 / 2.5 |
Cost of a wrong ending counted as 40 questions: baseline / loop = R 1.86 (0%), 1.66 [1.55,1.78] (10%), 1.46 (20%); F 1.88, 1.62 [1.52,1.73], 1.39; JA 0.21, 0.55 [0.45,0.65] (10%), 0.70 (20%).
Open questions: loop asks 1.1-1.4 open questions per session (the first question is almost always open). A real human must be able to type an exact output. 20% of sessions at 10% noise needed the full 25 loop questions before checking (long tail: functions that are "return the text nearly unchanged" cannot be told apart by few inputs; "clamp" is one).

## Pass lines
| line | needed | got | result |
|---|---|---|---|
| L1 noise-free | right >= 95% AND mean questions <= 8 | 99.0% but 11.9 questions | **FAIL** (questions) |
| L2 10% wrong + 10% don't know | right >= 90%, questions <= 2x noise-free, wrong < 5% | 99.0%, 1.24x (unpaired 95% 1.12..1.39), 1.0% wrong | PASS |
| L3 verification catches wrong first commits (10% noise) | >= 50% of >= 20 cases | 21 wrong first commits, 18 recovered (86%) | PASS |
| L4 loop beats each baseline 2x (10% noise), lower bound >= 1.5 | R, F, JA all >= 2.0 | R 1.66, F 1.62, JA 0.55 | **FAIL** (all three) |
| L5 description start cuts questions >= 10% | | 14.2% [11.3,17.0] | PASS |
| L6 taste stand-in right >= 85% | | 96.0% | PASS (stand-in is my assumption) |
| L7 strong checker rejects weak "clamp" cases | >= 8 of 10 hand-looked are really different | 10 of 10 (weak_hand10.txt) | PASS |
| L8 exact boolean world | see below | see below | PASS (small n) |
| Control C | right <= 10% | 0.0% | PASS (test is not broken) |

Notes, not rounded:
- L4: the loop uses about 40% fewer questions than random or fixed list, not 2x. The honest reason: random inputs on this pool are already informative (t3 saw 7.5x with exact answers and a 60-question cap; here the human answers by picking, and the cap plus the 3 checks cost the loop a fixed 3).
- JA is cheaper than the loop at every noise level in question COUNT, but it asks a stronger human: the human must judge a whole proposed function. With 10% noise JA is wrong 15% of the time (27% at 20%) because one wrong "accept" ends it. The loop is wrong 1-3%. So: JA = fast and fragile, loop = slower and robust. I did not make a rule that says which is better.
- Weak vs strong checker (400 random targets): weak accepts 15,906 candidate classes, strong accepts 4,470. 72% of weak accepts are not strong. All 10 I looked at (weak_hand10.txt) are really different functions (e.g. immutable.fromJS vs stripTags; js-name-escape unescape vs escape). J's problem is real and fixed by the edge battery. At 10% noise: R/F end on a weak-right-but-strong-wrong function in 19/24 sessions; loop in 3.
- Wrong final answers (loop): 1.0% (0%), 1.7% (5%), 1.0% (10%), 3.0% (20%). First commit wrong: 21 of 300 at 10% noise; checks fixed 18 of them.
- Taste: with 30% taste picks the first commit is wrong in 52 of 300 sessions (vs 24 at the same noise without), checks still fix most. This is only a stand-in. It says nothing about real taste (earlier work: taste is not predicted by code features).
- The "right" verdict here is "98% twin on 704 recorded inputs", NOT a proof. For real functions that is the strongest check we have (recorded-probe equivalence).

## Exact boolean world (fork_az/work2/bool10.bin: 331,590 six-variable functions, size <= 10; the human answers one of 64 rows; the final verdict = all 64 rows equal = exact proof of equality)
Library = all 331,590 functions, flat start (no learned prior). Question = one row. Wrong-answer model as above. n=300 for 0% and 5%, n=100 for the rest (time).
| who | wrong answers | right | mean questions |
|---|---|---|---|
| LOOP | 0% | 100% (300) | 24.6 |
| LOOP | 5% + dk | 95.3% [93.0,97.7] (300) | 33.5 |
| LOOP | 10% + dk | 97.0% [93,100] (100) | 46.0 (1.87x of noise-free) |
| LOOP | 20% + dk | 89.0% [83,95] (100) | 86.4 |
| R random row | 0 / 10% | 100 / 83% | 54.7 / 100.4 |
| JA negotiation | 0 / 10% | 100 / 19% | 15.6 / 8.8 |
| control (always wrong) | 100% | 0% | 116.8 |
L8: noise-free exact right 100%, every verdict an exact equality: PASS. At 10% noise wrong 3% (< 5), questions 1.87x (<= 2): PASS but only 100 targets (the 95% range for wrong goes to 7%) and at 5% noise with 300 targets wrong is 4.7%, right at the edge. At 20% it is 11% wrong. In this world loop is 2.2x fewer questions than random (noise-free) and 2.2x at 10%. JA is cheap noise-free (15.6) but collapses with noise (81% wrong at 10%). About 18 yes/no answers are the minimum to pick one of 331,590 functions, so 24.6 is near the floor.

## Five example sessions (plain words, real output; full text in transcripts.txt)
1. Target change-case:noCase, request "no case". Q1 open: human types "c windows system32 c windows system32". Q2: A "looc reb" (no-case) or B "looc reb ü"; difference "A cuts the end, B keeps it"; human picks B. 3 checks all yes. Committed after 5 questions. RIGHT.
2. Target decomment:text, request "text". Q1 open (human writes the output), Q2 and Q3 "neither" (the shown capital-letter variants are wrong), Q4 open. 3 checks: yes, NO, yes (the no was a noise or real error; majority yes). Committed jsonc-parser stripComments after 7 questions. RIGHT.
3. Target "slash", request "slash". First commit was an error-class function (output looks like {klass:...}). The 3 checks all said NO, so it rejected, asked 5 more questions (A/B pickings between pluralize / clean-stack / upath), checked again (3 yes) and committed pathe toNamespacedPath after 14 questions. RIGHT; the first commit was wrong and the check caught it.
4. Target glob:unescape (20% noise). Q1 open answer was noisy. Q2 "don't know". Q3 human wrongly picked the object-like output. Checks: yes, yes (both noise), no. Majority yes: committed ajv stringify. WRONG. This is how a wrong commit looks: two wrong "yes" in a row (4% chance each time at 20%).
5. Target decomment:text with taste picks (5% noise). Q1 "I don't know", Q2 open, then picks and one "either". At Q7 the human picks "src*.ts" (the stripped one) correctly. Checks yes, yes, no. Committed jsonc-parser stripComments after 11 questions. RIGHT.

## What this does NOT show
- No real human. The "human" is my code; mistakes are random and independent. Real mistakes repeat and are biased; my taste stand-in is one made-up rule.
- Machine knows the noise rate; the description uses function names (generous), no docs.
- Library always contains a strong twin of the target (45.8% of the pool qualifies; the rest were not tested). Open pool and other function shapes (numbers, lists, many inputs) not covered. 1,080 of 3,343 pool functions had no edge data and were left out.
- v1.1 was changed after a failure on the same targets. Only one random seed per condition; error bars are over targets.
- R/F ratios 1.4-1.9 are not 2; I do not round them up.
- Question counts include 3 checks (about 3.3 of the 11.9). "Questions" for a person means different effort: picking is easy, typing exact output (about 1 per session, the first) is hard.

## 3 best next ideas (all untested)
1. Make the first question not open: show the 3 most likely outputs plus "something else: type it", and measure how often typing is still needed. Also test a human who gives "roughly" outputs (cut text, case-insensitive).
2. Mix JA and the loop: propose the best function and show 3 concrete input->output examples, human only says "yes that is it / no" (cheap) and falls back to questions when "no". Test with biased, repeating mistakes.
3. Add real docs/descriptions (one line per function) and the E6 breaker stream to the strong checker; run on held-out packages whose twin is NOT guaranteed to exist (the "nothing in the library fits" case: the loop must say so).

## What would make me drop this line
If with a real person (typing outputs, repeated biased mistakes) the open question cannot be answered or the right-rate falls under 90%; or if a rule-based "propose + counterexample" with a perfect judge stays 4x cheaper and a real judge can be got.

## Machine rules kept
CPU Idle priority, 2 python processes at most (other forks kept the PC at 75-98% CPU anyway; my jobs were slow because of that). node only under --permission with no writes/child processes, cleared environment, network blocked (pd/run_pool.js). No downloads, no money. Disk C 105 GB free. Nothing outside fork_az/guided/g3 changed (read-only use of night2, pd, work2). All my processes ended.

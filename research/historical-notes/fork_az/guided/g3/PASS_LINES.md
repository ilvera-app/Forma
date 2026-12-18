# G3 PASS LINES (written BEFORE any result), 2026-12-07
Data: night2/a pool 3,343 text functions (450 old probes) + edge battery (254 inputs, fork_az/pd/doms2.json[0]) run on every pool function (pd had 551, g3/run_edge.py ran the rest). "Units" not used (no unit set found for text pool). Candidates = behaviour classes (same output on all ~704 inputs). Group-held-out = target's package family removed from candidates (a class stays only if it has a member from another family).
STRONG checker ("right function"): found class rep agrees with target on >= 98% of old probes valid for target AND on >= 98% of the 254 edge inputs (throw == throw counts as agree). WEAK checker (J-A): >= 90% of old probes only. Targets: 300 random pool functions that have a STRONG twin outside their family (if fewer exist, all; report count and share).
Human model (assumptions, all labelled): wrong answer with prob eps in {0,5,10,20}% (a random other shown option); "I don't know" with prob 10% (no info, still costs a question); "either is fine" 50% of the time the target's output is not among the shown options (no info); vague start = description built from function/package NAME words (no docs exist in data); taste stand-in (ASSUMPTION): with prob 30% the human picks the option whose function "handles more inputs" instead of the true output.
Loop: one question = one input x, shows up to 3 different outputs (A/B/C) + plain-words difference, human picks. Commit when top class posterior >= 0.9 or 25 questions; then VERIFY: 3 more inputs (chosen to catch the runner-up), human says right/wrong; reject if no >= yes and no >= 1. Total questions = loop questions + verify inputs. Cap 40 total; at cap commit best (counts wrong if not strong twin).
Baselines (same human, same update/commit/verify rule): R random input; F fixed input list (global entropy order); JA negotiation (propose best, human gives one random counterexample or accepts if strong twin; rounds = questions; noisy: eps chance wrong accept / bogus counterexample). Cap counts as 40.
Lines (all must hold; a miss is a FAIL):
 L1 noise-free (eps 0, no dk): right for >= 95% of targets, mean total questions <= 8.
 L2 eps 10% + dk 10%: right >= 90%, mean total questions <= 2.0 x noise-free mean, wrong final commits < 5%.
 L3 verification: of first commits that are wrong at eps 10%, verify rejects >= 50% (need >= 20 such cases, else "not testable", not a pass).
 L4 at eps 10% + dk 10%: loop mean questions <= 0.5 x each of R, F, JA (ratio >= 2, bootstrap 95% lower bound >= 1.5, paired over targets).
 L5 vague-start: description prior cuts mean questions by >= 10% vs flat prior (eps 0).
 L6 taste stand-in (30% by taste, eps 5%): right >= 85%.
 L7 weak-probe fix: (info + line) of pairs accepted by WEAK but not by STRONG, hand-look at 10; the strong checker must reject the "clamp"-type cases (>=8 of 10 are really different).
 L8 exact boolean world (6-var truth tables, fork_az/work2/bool10.bin, exact verdict = all 64 rows equal = proof): eps 0 right 100% and every verdict is an exact equality; eps 10%+dk 10%: wrong commits < 5%, questions <= 2x noise-free.
 Control C: human answers at random (eps 100%): right <= 10% (test is not broken).
Early kill: noise-free L1 fails -> stop and report.

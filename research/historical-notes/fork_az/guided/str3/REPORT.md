# STR3 report (2026-12-08). Short and plain.
Pass lines were written first: PASS_LINES.md. All numbers: progress.md, gap3_report.txt, res/*.txt, res_r/sum_guess3.txt. Nothing in str2, str1, learn1, prove1, e2e, pv4, night*, g2, grow1, algo1 or Lean was changed (str3 is a copy plus new files).

## Answer
NO. Putting the real structure inside the logic did NOT make the three product tests positive: 183 questions, real guesser and picker all stay at zero. What became very positive is the zero-shot output prediction on the 725 real functions, but that gain comes from training on REAL programs with their exactly measured behaviour, not from the interleaving.

## What was built
- Interleaved generator (lang3.py, build3.py): core logic from the landscape, rendered as real-style statements: flat temp variables or one reassigned variable, if/return chains where both branches are live, loops that equal a builtin (per-character upper/lower/copy), option flags that default on, early returns, option defaults, and calls to REAL T1+ helper functions that do part of the work. Behaviour is defined AFTER composition (Python step semantics, helper results tabulated by node, class = fingerprint).
- 39,273 programs (4,430 train behaviours x up to 10 variants, 250 val, 520 test behaviours x 8). Every one checked: Python vs node (own vm context per program, no require/process, no writes) on all 1,381 inputs. Wrong stored: 0. Dropped before storing and counted: helper gave a non-string 55, syntax 1. 10,142 programs use a real helper.
- Real training programs (realprep3.py, inst.js): G2 T1+ units that run on strings, one clean type, not constant, no equal text to any test function, packages disjoint from all 1,798 night2 families (0 overlap). 1,983 candidates, 1,013 run standalone with outputs equal to the measured behaviour; 882 train, 131 (other packages) held out. Inner trace labels come from an instrumented run (expressions wrapped, vm without require/process): 5,922 labelled inner nodes.
- Arms (K=10, 3,000 steps, same net as str1/str2): itr (interleaved + real, trace first), iroot (output only), itr_noreal (interleaved only), ishuf (shuffled labels), rtr (real programs only). Controls from str2: wrapper scaffold, plain, untrained.

## F: form (line F2: median 17-28, depth <= 7, label <= .096, shape <= .046)
| set | nodes median | depth | label dist | shape dist |
|---|---|---|---|---|
| real units | 22 | 6 | 0 | 0 |
| str2 wrapper | 28 | 8 | .092 | .050 |
| str3 interleaved, all | 31 | 8 | .131 | .061 |
| str3, no helper | 25 | 7 | .199 | .061 |
| str3, with real helper | 48 | 12 | .094 | .151 |
F2 FAIL. Size and depth are right for programs without a helper, but their labels are far from real; the helper programs have real labels but are too deep. F3 PASS (0 wrong). Honest finding: flattening into temps does NOT lower depth in this graph (each temp adds a level); only the reassigned variable and if/return chains help.

## X: exact world (520 never-seen behaviours, interleaved test form, MRR)
itr .811, iroot .725, itr_noreal .839, shuffled .111, str2 wrapper .575, str2 plain .330. X1 PASS. Trace minus output-only +.086. The str2 wrapper net loses on this form too.

## T1: zero-shot on 725 real functions (gain over majority, 3 seeds, family bootstrap)
| arm | all 725 | 237 novel behaviours |
|---|---|---|
| itr | +0.273 [.238,.304] | +0.316 [.276,.353] |
| rtr (real programs only) | +0.263 [.243,.282] | +0.253 [.210,.296] |
| iroot (2 seeds) | +0.253 | +0.282 |
| itr_noreal | +0.116 [.059,.157] | +0.242 |
| str2 wrapper | +0.102 [.061,.134] | +0.150 |
| plain | -0.023 | +0.119 |
Paired: itr minus str2 wrapper +0.171 [.147,.193] (novel +0.166). itr minus shuffled +0.364. itr minus rtr +0.010 [-.020,.035] on all 725, +0.063 [.039,.085] on novel. itr minus itr_noreal +0.157 (novel +0.073 [.034,.109]). itr_noreal minus wrapper +0.014 [-.008,.036] (novel +0.093 [.060,.128]).
Leak checks: 502 of 725 have the exact behaviour of some real program (272 are identity), so I report the 237 whose behaviour is not in the training set; 5% have a training source with token overlap > .8 (none equal); novel and no near-duplicate: itr +0.315 [.276,.355]. T1 PASS.
Plain reading: the big gain comes from real programs. Interleaving alone is not significant on all 725. Interleaving adds a small gain on top of real programs only on novel behaviours (+0.06).

## T2 / T3 / T4 (the product tests)
- T2, 183 questions (words .329, raw .346, Qwen3 .544, raw+Qwen3 .534): net vector alone .02-.16, not above untrained (.058/.105). Fusion minus raw: -.016..+.040, all CIs include 0; on raw+Qwen3 -.040..+.020, all CIs include 0. FAIL.
- T3, real guesser, 3 seeds (exec-only throws .675/.679/.696, identity .773/.785/.794): itr pretrain minus exec-only throws -.005/+.025/-.020, identity +.032/-.007/-.016. Not +.01 on both heads in 2 of 3 seeds. All control arms the same noise. FAIL.
- T4, picker (twin+vote shortest 39.2 on T1, 10.3 on T2): itr 37.4 (-1.8 [-5.7,2.1]); best T2 11.0 (+0.7 [-1.2,2.6]); none reach +1.0 with CI above 0. Leak variant (no use of the target's own label: vote only, shortest 36.2/7.9): same picture, no gain. Because the net never beats shortest, the leak test could not change the verdict. Picker and 183 were run with seed 0 nets (183 also seeds 1-2). FAIL.

## Honest verdict
Interleaving the structure inside the logic fixed the form gap in the exact world and made the zero-shot test strongly positive, but only when real programs are in the training set; real programs alone give almost the same number. The three product tests (retrieval, guesser, picker) did not move. By my own rule (F2, F3, T1 and one of T2/T3/T4) the verdict is NO.
Next small step (proposal, untested): the real signal is in real programs with measured behaviour, so grow that pool (970 of the 1,983 candidate units did not run standalone, probably because they need module-level helpers; running them inside their unit file would add them) and test whether retrieval needs a different target than output features (for example predicting equality of behaviour between two programs directly).

## Resources
CPU only, BelowNormal, at most 3 processes, RAM under 2 GB each, disk C stayed above 100 GB. Third-party code only parsed (TypeScript) or run in a vm context without require/process under node --permission, no writes, cleared environment (the permission flag does not block the network by itself; the code run there had no network access). No money, no other machine, Ilvera OS untouched. Aid index: landscape programs and labels 100% self-made and verified by execution; outside input: the real G2 T1+ function pool and cached embeddings.
Files: lang3.py, build3.py, realprep3.py, inst.js, runh.js, jseval3.js, snet3.py, train3.py, zero3.py, eval_x3.py, sum_guess3.py, gap3.py.

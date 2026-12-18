# STR1 report (2026-12-08). Short and plain.
Pass lines were written first: PASS_LINES.md. All numbers are on held-out data. Tables: progress.md and res/*.txt.

## Answer
NO. A string/list landscape does NOT fix the real-code gap. It works in its own exact world and teaches the net what the blocks do there. On real code it does not help retrieval, the real guesser or the picker. Cause found: it is not the vocabulary any more, it is the FORM of real code (103 nodes per real function, guards, helpers) versus my 7-node programs.

## What was built (all in fork_az/guided/str1)
- A small exact string/list language (concat, slice, charAt, case, trim, repeat, replace, replaceAll, split, join, reverse, sort, map, filter, fold as reduce / loop / recursion, includes, indexOf, compare, if). Domain: all strings over {a, B, space, -} up to length 5 plus 16 special strings (unicode, tabs, final sigma): 1,381 inputs.
- Two evaluators: Python and real JavaScript (node --permission, no writes, clean env). On 600 random programs they agreed on 599; the one miss was an invalid variable-shadowing case, now excluded.
- Landscape: enumeration with behaviour dedupe (size up to 8: about 150k behaviour classes) + 14 law rewrites (replaceAll vs split-join, reduce vs loop vs recursion, filter-map swap, not/and/or, includes vs indexOf, trim split, ...) + subtree swaps inside a class. 5,200 behaviours, 81,867 programs, about 16 programs per behaviour.
- Audit (S3): every stored program re-checked on the whole domain by BOTH evaluators: 0 wrong of 81,867. (10,588 candidates were dropped before storing because they did not keep the behaviour.)
- Net: graph net on the REAL graph vocabulary of night2/a (labels like M=slice, BIN=+, edges obj/a0/x), names stripped. Heads: output features of the whole program and of every inner part (trace) on 40 probe strings.

## Exact world results (test = 520 behaviours never in train, 4,145 larger programs)
Retrieval of same-behaviour programs, MRR, all positives / only structurally different positives. Token bag .609/.032, untrained .642/.114.
| arm | MRR |
|---|---|
| trace-first, K=10 | .940/.438 (seed 1: .942/.453) |
| output only | .910/.419 (seed 1: .929/.431) |
| shuffled labels (control) | .513/.091 (below untrained: control works) |
| shallow twins, K=10 | .872/.344 |
| scaffolded landscape, trace | .931/.440 |
- S1: trace minus output-only = +.030 [.021,.039] / +.020 [.006,.034] seed 0; +.013 / +.022 seed 1. Positive but BELOW the +.05 line: FAIL. Deep minus shallow twins = +.067 / +.094 (CI above 0): PASS. Trace and deep both clearly beat shuffled and untrained. The trace gain is much smaller than in the boolean world (.675 vs .406): here output-only is already strong.
- S2 curve, variants per behaviour (trace): K=1 .777/.268, K=3 .922/.422, K=10 .940/.438, K=20 .942/.449. Rises, then flat (K=20 minus K=10 = -.002 [-.008,.004]). Not exponential. (K=30 not run: only 20 verified programs per behaviour exist.)
- S3 audit: PASS (0 wrong).
- S4 trace: the trace head predicts inner values of held-out programs well above the most common answer: +.46 mean over 7 heads (it is ~.93 right vs ~.36 for the majority guess). PASS.

## Real data (what the owner asked)
Facts on coverage: of 6,845 real functions, 3,060 could be run alone on my domain; 725 return one clean type and are not constant; 417 of those (only 39 distinct behaviours, 272 are the identity) equal a program in my language on the whole domain. Only 27 of the 183 test questions are such functions.
- R1 183 same-meaning questions (words .329, raw .346, Qwen3 .544): net alone .05-.10 (predicted behaviour .049, graph vector .099). Fusion with raw: +.005/+.014; untrained +.015/+.034; shuffled +.029/+.019; all CIs include 0. On top of raw+Qwen3: -.013..+.007. With scaffolds: .081/.103, same story. FAIL.
- R2 real guesser, 3 seeds (throws/identity). Exec-only .675/.773, .679/.785, .696/.794. With landscape pretrain (trace): .671/.804, .675/.796, .684/.773. Trace minus exec-only: throws -.004/-.003/-.012; identity +.031/+.011/-.021. Shuffled-landscape pretrain is as good or better. FAIL. (My exec-only baseline is weaker than learn1's: +.01 over majority, not +.04; the comparison is paired inside this run.)
- R3 picker (T1 twin+vote 39.2 shortest, 37.9 random): trace PB 37.8, graph vector 38.6, shuffled 38.9, untrained 38.9, output-only 37.9: none beat shortest. T2 (10.3): 11.5 [+1.2 vs shortest, CI -0.4..2.9], others 10.0-10.8. FAIL. I did not test the "confirmed-good lookup" idea.
- R4 real traces: NOT RUN for true inner values of real runs (would need instrumenting real code). Instead: output features of real functions at 40 probes, zero-shot (landscape only, no real training). All 725 real functions: trace net -.067 [-.120,-.020] vs majority (worse), shuffled -.107, untrained -.312. On the 38 distinct non-identity real behaviours the language can express (33 of them never in training): trace +.132 / +.152 (2 seeds), output-only +.121 / +.155, shuffled +.012, untrained -.190. So on real code that IS expressible the net reads it better than chance, but the trace adds nothing over output-only. Narrow and selected (simple functions only).
- Why it fails (diagnostic): same 38 behaviours, two code forms. My tree form: .90 head accuracy. The real function's own graph: .46 (majority .37). Real graphs have 103 nodes, mine 7.
- One improvement tried (scaffolds: type guard + throw, temp variable, options parameter, unrelated helper code from real functions, all behaviour-neutral): real form .46 -> .51; zero-shot on all 725 real functions flips from -.067 to +.049 [.023,.075] (output-only +.082 [.062,.105]); retrieval of the 183 questions and the guesser still fail. This is a lead, not a fix.

## Honest verdict
Not fixed. Passed: S3, S4, deep-over-shallow. Failed: S1 trace gain size, R1, R2, R3. R4 only a narrow positive. The boolean-world verdict repeats: the net learns the landscape, the real code lives elsewhere. Next small step (proposal, untested): grow scaffolds toward real code shape (real graph pieces, loops, objects), because the one change that moved real accuracy was closing the form gap.

## Resources and safety
Python/torch CPU only, BelowNormal priority, at most about 3-4 processes briefly, RAM under 2 GB each. Real third-party code ran only in node --permission (no writes, no child processes, vm context without require/process, clean env). Not changed: e2e, pv4, night*, g2, grow1, learn1, algo1, prove1, Lean kernel (read only). Aid index: all landscape labels self-made and verified by execution (100% self); only outside input is the real function pool and cached Qwen3/UniXcoder embeddings.

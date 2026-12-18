time: 2026-12-08T03:01:06.826Z
source: agent-a77d240b52e257f30.jsonl
(helper output, saved verbatim; not owner text)

STR1 final report. Work is in C:\Users\ilver\Desktop\AI\fork_az\guided\str1\. The full text is in REPORT.md there. The per-round table is progress.md and the pass lines are PASS_LINES.md, written before any number. Nothing in the protected folders was changed. Disk C has 106 GB free.

**Answer: NO. A string/list landscape does not fix the real-code gap.**
- It works in its own exact world.
- On real code it fails retrieval, the real guesser and the picker.
- The cause I measured is no longer vocabulary. It is the form of real code: real graphs have 103 nodes on average, my programs 7.

**Built**
- **Language:** a small exact string/list language (case, trim, slice, replace, split/join, map/filter, fold as reduce, loop and recursion, comparisons, if). The domain is 1,381 inputs: all strings over {a, B, space, -} up to length 5, plus 16 unicode and whitespace cases.
- **Evaluators:** Python plus real JavaScript under node --permission. They agreed on 599 of 600 random programs; the one miss was an invalid variable-shadowing case, now excluded.
- **Landscape:** enumeration up to size 8 with behaviour dedupe, 14 law rewrites and subtree swaps. It holds 5,200 behaviours and 81,867 programs, about 16 per behaviour.
- **Audit:** every stored program was re-checked on the whole domain by both evaluators, 0 wrong of 81,867. Another 10,588 candidates were dropped for changing behaviour.
- **Net:** a graph net on the real night2/a graph vocabulary, names stripped, with output heads and trace heads on 40 probe strings.

**Exact world.** Test is 520 behaviours never in train and 4,145 larger programs. MRR is shown as all positives / only structurally different positives.

| arm | MRR |
|---|---|
| trace-first, K=10 | .940/.438 (seed 1: .942/.453) |
| output-only | .910/.419 (seed 1: .929/.431) |
| shuffled-label control | .513/.091 (below untrained .642/.114) |
| shallow twins, K=10 | .872/.344 |

- **S1 (trace over output-only):** +.030 [.021,.039] and +.020 [.006,.034] on seed 0, +.013 and +.022 on seed 1. This is positive but below the +.05 line, so it fails. Output-only is already strong here, unlike the boolean world.
- **Deep over shallow twins:** +.067 and +.094, CI above 0. Passes.
- **S2 (variants per behaviour):** K=1 .777/.268, K=3 .922/.422, K=10 .940/.438, K=20 .942/.449. The curve rises and then goes flat (K=20 minus K=10 is -.002 [-.008,.004]), not exponential. K=30 was not run because only 20 verified programs exist per behaviour.
- **S3 audit:** passes (0 wrong).
- **S4 trace:** passes. On held-out programs the trace heads are +.46 above the majority guess on average, about .93 right against about .36.

**Real data**
- **Coverage:**
  - 3,060 of 6,845 real functions run alone on my domain.
  - 725 return one clean type and are not constant.
  - 417 of those equal a program in my language on the whole domain, but they are only 39 distinct behaviours, and 272 are the identity.
  - Only 27 of the 183 test questions are such functions.
- **R1 (183 questions; words .329, raw .346, Qwen3 .544):**
  - The net alone scores .05 to .10.
  - Fusion with raw behaviour gives +.005/+.014 against +.015/+.034 for untrained and +.029/+.019 for shuffled; every CI includes 0.
  - Fusion on top of raw+Qwen3 gives -.013 to +.007.
  - **Fails.**
- **R2 (real guesser, 3 seeds, throws/identity):**
  - Exec-only: .675/.773, .679/.785, .696/.794.
  - With trace pretrain: .671/.804, .675/.796, .684/.773.
  - Difference: throws -.004/-.003/-.012, identity +.031/+.011/-.021.
  - Pretraining on shuffled landscape is as good or better.
  - **Fails.** My exec-only baseline is weaker than learn1's, but the comparison is paired inside this run.
- **R3 (picker; shortest 39.2 on T1 and 10.3 on T2, random 37.9 and 9.7):**
  - T1: no arm beats shortest (trace 37.8 and 38.6, shuffled 38.9, untrained 38.9, output-only 37.9).
  - T2: trace 11.5 is +1.2 over shortest, CI [-0.4, 2.9].
  - **Fails.** I did not test the "confirmed-good lookup" lead.
- **R4 (real traces):** the true inner values of real runs were NOT RUN, because that needs instrumenting real code. Instead I tested zero-shot prediction of real output features at the probes:
  - All 725 functions: trace net -.067 [-.120,-.020] against majority, shuffled -.107, untrained -.312.
  - 38 distinct non-identity real behaviours the language can express (33 never in the landscape): trace +.132 and +.152 (two seeds), output-only +.121 and +.155, shuffled +.012. Trace adds nothing over output-only.
  - This is a narrow, selected positive on simple functions only.
- **Diagnostic:** on the same 38 behaviours the net scores .90 on my tree form and .46 on the real function's own graph (majority .37).
- **One improvement tried:** scaffolds (type guard with throw, temp variable, options parameter, unrelated helper code from real functions, all behaviour-neutral) raised the real-form score from .46 to .51.
  - Zero-shot on all 725 real functions flipped from -.067 to +.049 [.023,.075] for trace, and +.082 [.062,.105] for output-only.
  - 183-question retrieval still fails; I did not re-run the guesser or picker with scaffolds.
  - This is a lead, not a fix.

**Passed:** S3, S4, deep over shallow, K plateau reported, controls behave.
**Failed:** S1 size, R1, R2, R3.
**Next small step (proposal, untested):** grow the scaffolds toward real code shape (real graph pieces, loops, objects), since closing the form gap is the only change that moved real accuracy.

**Resources:** CPU only, BelowNormal priority, briefly 3 to 4 processes (peak above the 3-process limit), each under 2 GB. Real third-party code ran only under node --permission (no writes or child processes, vm context without require or process, clean environment). The aid index is 100% self-made: every landscape label is verified by execution, and the only outside inputs are the real function pool and the cached Qwen3/UniXcoder embeddings.

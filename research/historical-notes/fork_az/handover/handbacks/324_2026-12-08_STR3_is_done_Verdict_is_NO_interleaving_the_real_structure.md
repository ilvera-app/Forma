time: 2026-12-08T06:40:55.463Z
source: agent-aed0cd87af7f12015.jsonl
(helper output, saved verbatim; not owner text)

STR3 is done. Verdict is NO: interleaving the real structure inside the logic did not make the three product tests positive. Only the zero-shot test is positive, and that gain comes from training on real programs, not from the interleaving.

Everything is in C:\Users\ilver\Desktop\AI\fork_az\guided\str3\ (REPORT.md, PASS_LINES.md written first, progress.md, gap3_report.txt, res/, res_r/sum_guess3.txt). str2 and the other protected folders were not changed. str3 is a copy plus new files; the str2 control nets and the A2_exec guesser baseline results were only read or copied from str2.

**What was built**
- **Interleaved generator** (lang3.py, build3.py): landscape logic rendered as real-style statements. These are a reassigned variable or temps, if/return chains with live branches, loops equal to a builtin, option flags that default on, and calls to real T1+ helper functions. Behaviour is defined after composition.
- **39,273 programs, 0 wrong.** Python step semantics versus node (own vm context per program, no require/process) on all 1,381 inputs. 55 were dropped because the helper returned a non-string, and 1 for syntax. 10,142 programs use a real helper.
- **Real training programs** (realprep3.py, inst.js): 882 G2 T1+ units that run on strings, plus 131 held out from other packages. Their packages are disjoint from all 1,798 night2 families. Inner-trace labels come from an instrumented run of the real code in a vm context without require/process: 5,922 labelled inner nodes, with root outputs checked equal to the measured behaviour. Only 1,013 of 1,983 candidates ran standalone, so the pool is smaller than hoped.
- **Arms** (K=10, 3,000 steps, seed 0 unless noted): itr (interleaved + real programs, trace first, 3 seeds), iroot (output only, 2 seeds), itr_noreal (interleaved only, 3 seeds), ishuf (shuffled labels, 1 seed), rtr (real programs only, 3 seeds). Controls from str2: wrapper scaffold, plain, untrained.

**Results against the pass lines**

| Test | Result |
|---|---|
| F2 form match | FAIL |
| F3 verification | PASS (0 wrong) |
| X1 exact world | PASS |
| T1 zero-shot on 725 | PASS |
| T2 183 questions | FAIL |
| T3 real guesser | FAIL |
| T4 picker | FAIL |

- **F2:** all programs have node median 31 (real 22) and depth 8 (real 6). Programs without a helper reach 25 and 7, but their labels are far from real. Programs with a helper have real labels but depth 12. Flattening into temps does not lower depth in this graph, because each temp adds a level. Only the reassigned variable and if/return chains help.
- **X1:** MRR on the interleaved test form (4,145 programs, 520 new behaviours) is itr .811, iroot .725, itr_noreal .839, shuffled .111. The str2 wrapper net gets .575 and plain gets .330. Trace minus output-only is +.086.
- **T1 (gain over majority, 3 seeds, family bootstrap):**

| Arm | All 725 | 237 novel behaviours |
|---|---|---|
| itr | +0.273 [.238,.304] | +0.316 [.276,.353] |
| rtr (real programs only) | +0.263 [.243,.282] | +0.253 |
| str2 wrapper | +0.102 | +0.150 |
| itr_noreal | +0.116 | +0.242 |
| shuffled | -0.091 | |

  - **Versus wrapper:** itr minus wrapper is +0.171 [.147,.193].
  - **Real programs alone nearly match itr:** itr minus rtr is +0.010 [-.020,.035] on all 725, and +0.063 [.039,.085] on the novel-behaviour subset.
  - **Interleaving alone:** itr_noreal minus wrapper is +0.014 [-.008,.036] on all 725 (not significant), and +0.093 [.060,.128] on the novel subset.
- **Leak checks:** 502 of 725 have the exact behaviour of some real program (272 are identity), so the novel column uses only the 237 whose behaviour is not in the training set. About 5% have a training source with token Jaccard above 0.8, and none have equal text. Novel with no near-duplicate: itr +0.315 [.276,.355].
- **T2 (183 questions):** net vector alone is not above untrained (itr .045/.146 vs untrained .058/.105). Fusion minus raw is -.016 to +.040 and fusion on raw+Qwen3 is -.040 to +.020, all CIs include 0, across seeds and arms.
- **T3 (guesser, 3 seeds):** itr pretrain minus exec-only is throws -.005/+.025/-.020 and identity +.032/-.007/-.016. That is noise, and every control arm looks the same.
- **T4 (picker, twin+vote shortest 39.2 on T1, 10.3 on T2):** itr gets 37.4 on T1 (-1.8 [-5.7,2.1]) and the best T2 is 11.0 (+0.7 [-1.2,2.6]). Nothing reaches +1.0 with CI above 0.
  - **Leak variant:** I read "target label deleted" as dropping the twin step, i.e. vote only (shortest 36.2/7.9). The net still does not beat shortest, so the leak test could not change the verdict.
  - **Seeds:** the picker was run on seed 0 nets only. The 183 questions were also run on seeds 1-2.

**Honest answer to the question:** interleaving did not make the product tests positive. It closed the form gap in the exact world and, on top of real programs, adds a small gain on novel behaviours. The zero-shot jump is explained by real programs with measured behaviour in training. The next step I'd propose (untested) is to grow that real pool and test whether retrieval needs a different target than output features, for example predicting behaviour equality between two programs directly.

Safety: CPU only, BelowNormal priority, at most 3 processes, disk C stayed above 100 GB. Third-party code ran only in node --permission with no writes and a cleared environment, in vm contexts without require/process. The permission flag does not block the network by itself. No money was spent, no other machine touched, Ilvera OS untouched.

# SEE1: learn what code DOES by seeing it run (2026-12-07). A PROPOSAL, now tested.
Pass lines were written first: PASS_LINES.md. Nothing moved after the numbers.

## Short answer
- Exact worlds (toy programs): YES, it learns. Passes all lines. But it is only partly exact on big programs.
- Real functions: NO. Does not pass. The "throws or not" kill line FAILED, and the rich all-six-parts line FAILED.
- Same-meaning search on real code: NO. Not better than words, not better than raw behaviour, not better than the untrained net or the shuffled net. Fusion with raw behaviour adds nothing.
- Verdict: seeing programs run teaches a net to run TOY programs. With ~1,100 real functions it does not teach meaning. The data is too small.

## Part 1: exact worlds (bool 6 vars, u8 arithmetic). 40,000 train programs, <= 15 nodes. Test: 2,000 small, 2,000 LARGER (21-31 nodes). No test program is in train.
Tree net reads the tree (no names), predicts the full table (64 bits) / outputs on 32 inputs (256 bits). Aux = value of every subtree.
| world, size | model per-bit | model exact | best control per-bit | best control exact |
|---|---|---|---|---|
| bool small | 0.90 | 0.49 | 0.58 (token-bag NN) | 0.11 |
| bool LARGER | 0.85 | 0.18 | 0.56 (constant) | 0.06 |
| u8 small | 0.74 | 0.11 | 0.55 (constant) | 0.005 |
| u8 LARGER | 0.68 | 0.022 | 0.54 (constant) | 0.002 |
(2 seeds each; seeds differ by <= 0.01. 95% intervals on every difference are above 0; see part1_table.txt.)
- KILL line (per-bit +0.05 on larger): PASS both (+0.29, +0.14). E1 PASS. E2 PASS (u8 exact on larger is only 0.022 vs 0.002: above the controls, but tiny). E3 PASS: shuffled-output model = constant predictor.
- Aux trace: bool no help on larger (0.181 vs 0.179 exact). u8 helps on small (exact 0.107 vs 0.035), no help on larger (0.022 vs 0.022). Info only.
- Transformer (same data) is worse than the tree net everywhere (bool larger exact 0.09, u8 larger 0.015).
- Honest reading: it does not memorise shapes (controls by shape get ~0). But it computes only approximately: exact-match drops 0.49 -> 0.18 (bool) and 0.11 -> 0.02 (u8) at larger sizes. Not "correct, no buts".

## Part 2: real functions. 1,411 night4 units that run alone (no external package/io/host), re-run on 1,262 probes under node --permission (no writes, no child process, clean env, network blocked; 1,411 of 1,411 recorded OK).
Heads: throws, output type (9), equals input, length vs input, first char class, value class. Net = name-free code graph (small GNN) + the probe. 4 folds by package; folds built so each question group sits in ONE fold; model never sees the test fold. 2 seeds.
Held-out accuracy (all 1,411 functions, 95% interval over packages):
| head | model | copy input | majority by input kind | nearest in words | model - best baseline |
|---|---|---|---|---|---|
| throws | 0.723 | 0.710 | 0.710 | 0.688 | +0.014 [-0.021,+0.049] |
| type | 0.509 | 0.273 | 0.399 | 0.367 | +0.110 [+0.068,+0.153] |
| equals input | 0.833 | 0.151 | 0.849 | 0.782 | -0.016 [-0.028,-0.004] |
| length vs input | 0.735 | 0.497 | 0.710 | 0.639 | +0.025 [-0.001,+0.055] |
| first char | 0.740 | 0.535 | 0.736 | 0.696 | +0.005 [-0.017,+0.028] |
| value | 0.820 | 0.633 | 0.786 | 0.708 | +0.033 [+0.012,+0.054] |
| all six right | 0.31 | 0.15 | 0.29 | 0.27 | +0.02 [-0.02,+0.07] |
Full table: results/part23_table.txt.
- P2-KILL (throws +0.02 over best baseline): FAIL (+0.014, interval includes 0).
- P2a (rich and mean both beat best baseline, interval above 0): FAIL on rich. Only the "type" head clearly wins; "equals input" is worse than the simple baseline.
- Shuffled-output net is clearly worse than all baselines (sanity OK, so the trained net learned a little real signal: mostly output type).

## Part 3: same-meaning search (99 questions, 32 groups; candidates = the ~350 functions in the same fold, so numbers are NOT comparable to night2's 0.329/0.346; baselines were recomputed on the same candidates)
| arm | MRR [95%] |
|---|---|
| words | 0.454 [0.35,0.56] |
| raw behaviour | 0.584 [0.49,0.68] |
| Z (encoder vector), trained | 0.205 [0.13,0.29] |
| Z untrained | 0.233 [0.16,0.32] |
| Z shuffled-trained | 0.138 [0.08,0.21] |
| PP (predicted behaviour profile), trained | 0.134 [0.08,0.19] |
| raw + Z trained | 0.585 [0.49,0.68] |
| raw + Z shuffled | 0.606 [0.50,0.70] |
| raw + PP trained | 0.534 |
- R1 (beat words): FAIL (-0.25 / -0.32). R2 (beat raw): FAIL (-0.38 / -0.45). R3 (beat untrained and shuffled): FAIL for Z vs untrained (-0.03) and vs shuffled (+0.07, interval -0.04..+0.17); PP vs untrained -0.01.
- R4 (fusion beats raw AND beats fusion with shuffled): FAIL (+0.001 and -0.021).
- Hand check (10 top-1 hits, 6 read): hits are real near-copies (fast-deep-equal vs just-compare, capitalize vs ucfirst, two flatten, two levenshtein). They are text-shape lookalikes, the same hits the untrained graph gets. Misses read: pluralize vs pluralize-esm rank 123 even though they are near copies; ms duration, just-unique, string-argv all miss. Only 10 of 99 top-1 (word baseline: 34).

## Why it fails (checked after, not a pass line)
- Only ~1,060 training functions per fold. The net learns "type of output" from code, nothing deeper. Toy worlds had 40,000 programs.
- Predicting 6 coarse heads per probe is still coarse: the night6 problem again, a little less.
- Real functions use strings and objects; the toy worlds are tiny closed arithmetic.

## Honest caveats
- Pool is the 1,411 runnable units only; questions fell from 183 to 99. Split by package families; no question label used for training.
- Part 1 model sizes / steps were fixed in advance (1,500 steps), not tuned. No test-set tuning anywhere.

## Verdict (one line)
Compile-by-seeing works on toy exact programs (no memorising, but only approximately right on larger ones) and FAILS on real functions at this data size; it adds nothing to raw behaviour for finding same-meaning code.

## 3 best next ideas
1. Make 20x more real training data: run the night4 extractor on the 3,000 training-side functions (they have no units yet) plus more packages; then redo Part 2 once. Cheap, uses only CPU.
2. Mix the two: pretrain the tree net on huge free toy programs (it works), then fine-tune on the real functions. Real code uses the same few operations.
3. Skip meaning-by-prediction. Use the exact worlds for what they ARE good at: the net as a fast guess of the program's table, checked by the interpreter (guess then verify).

## Drop this line if
- Idea 1 (20x data) still gives throws/rich accuracy no better than "majority by input kind". Then code-to-behaviour learning is not the way for real code.

## Files (all in fork_az/guided/see1/)
PASS_LINES.md, exact.py (part 1), rec_harness.js + rec_run.py (recorder), prep.py, common2.py, base.py, real.py, analyze1.py, analyze2.py, results/ (part1_table.txt, part23_table.txt), rec.jsonl (recorded outputs), logs_*.log. No process left running. Disk C ~104 GB free.

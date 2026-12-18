# STR2 report (2026-12-08). Short and plain.
Pass lines were written first: PASS_LINES.md. Numbers: progress.md, gap_report.txt, res/*.txt. All real numbers are on held-out real code. Nothing in str1, e2e, pv4, night*, g2, grow1, learn1, algo1, prove1 or Lean was changed.

## Answer
Closing the form gap makes ONE real thing positive and significant: zero-shot prediction of what a real function outputs (725 real functions). It does NOT fix the three tests that matter for the product: finding same-meaning code (183 questions), the real guesser, the picker. By my own rule (zero-shot AND one of the other three) the verdict is NO.

## What was built
- Real graph extractor (the one used for the real graphs) run on my own generated JavaScript, so landscape programs now have the same label set and shape rules as real code.
- SCAFFOLDER: wraps a landscape program in real-shaped structure that keeps the behaviour: type guard with throw, string coerce, copy loop, options parameter with defaults (a literal of the program becomes an option), early return for the empty string, temp variable, inner helper, try/catch that never fires, and a dead branch holding a real function from the TRAIN side of the real pool (never a held-out family). How often each piece appears and how big the whole thing is were fitted on 2,722 real functions that run on strings (counts in scaf_params.json). Honest limit: the KINDS of pieces were chosen by me, only the odds, sizes and the grafted real code come from real data.
- Step 3 language additions (all exact): template strings, array join, object property, spread, String(), regex literals (replace, split, test, trim), .at, pad, some/every. 41,186 rewritten programs, all equal on the whole domain.
- VERIFIED: 218,873 scaffolded programs (plain 48,730; real scaffold 48,730; random scaffold 48,730; real scaffold plus step 3 ops 72,683). Each one: step-by-step Python semantics = class behaviour on all 1,381 inputs, and node (--permission, no writes, no child processes, cleared env) gives the same hash. Wrong: 0. Syntax errors 0. Extractor failures 0. 185 extra programs were dropped before storing (a regex literal turned into an option variable).

## F: the gap (real = 2,000 G2 T1+ units that run on strings, also night2 train side)
| | nodes mean / median | label distance | shape distance | depth median |
|---|---|---|---|---|
| real units | 36.9 / 22 | 0 | 0 | 6 |
| landscape, plain | 18.0 / 17 | .303 | .092 | 7 |
| landscape + real scaffold | 36.5 / 28 | .096 (-68%) | .051 (-45%) | 8 |
(Jensen-Shannon distances; the gap_report.txt has more, also night2 as reference.) F2 "gap closed": label PASS, but shape -45% is short of -50% and the median 28 is +27% off 22 (line 25%): F2 FAIL, small misses. Depth got worse (8 vs 6): the landscape core is a deep chain that scaffolds cannot flatten. F3 (0 wrong) PASS.

## X: exact world (520 never-seen behaviours, 4,145 larger programs, MRR)
- On clean programs: plain-trained .937, real-scaffold-trained .942. No loss. X1 PASS.
- On real-shaped programs: real-scaffold-trained .915 / .915 / .912 (3 seeds), plain-trained .409 / .474, random-scaffold .856, shuffled labels .141, untrained .168. Trace minus output-only: +.050. K=3 .880 vs K=10 .915.
- So the clean-form net was blind to real-shaped programs even with the same behaviours.

## T: real transfer
- T1 zero-shot 725 real functions, gain over the majority answer (family bootstrap; 3 seeds, seed-mean): real-scaffold trace +0.102 [.061,.134]. Plain -0.023 [-.081,.023]. Random scaffold +0.038 [-.011,.075]. Shuffled labels -0.110. Paired: real minus plain +0.125 [.102,.150]; minus random +0.064 [.048,.081]; minus shuffled +0.222 [.198,.247]; minus str1 graph-scaffold +0.053 [.029,.077]. With step 3 ops +0.159 [.138,.179] (+0.047 [.028,.070] over without). Output-only (no trace) +0.146 [.117,.170], better than trace by +0.034 [.018,.049]. K=3 +0.065. T1 PASS. On the 38 distinct real behaviours the language can express, all trained arms are about equal (+.15..+.21); the gain is on the other real functions.
- T2 183 questions (words .329, raw .346, Qwen3 .544): net vector alone .06-.14 (untrained .06/.105). Fusion minus raw: -.006 to -.046, all CIs include 0; on top of raw+Qwen3 -.003 to -.037, all CIs include 0. Same for the step 3 arm and 3 seeds. FAIL.
- T3 real guesser, 3 seeds (exec-only throws .675/.679/.696, identity .773/.785/.794): real pretrain throws +.003/-.005/-.032, identity +.007/-.002/-.011; step 3 arm throws -.003/+.016/-.046. Below the +.01 line. FAIL. (Control arms plain/random/shuffled were not run: the main arm already failed.)
- T4 picker (twin+vote, shortest 39.2 on T1): real-trace graph vector 40.3 (+1.1 [-2.3,4.4]), prediction vector 38.5, plain 35.8, random 36.7, shuffled 38.5, untrained 38.9. T2 set 10.3: 10.4-11.0, all CIs include 0. FAIL. Step 3 arm not run on the picker.

## Honest verdict
Form matters a lot: it is the only change that moved real accuracy (str1 saw this too), and now with checked structure the zero-shot gain is clear, stable over 3 seeds and beats plain, random and shuffled controls. But it stays a statement about output features of real functions. Retrieval, guesser and picker did not improve. The scaffolds are still dead-code and wrapper shape; real code has its core logic mixed with the structure, and the depth stays too deep.
Next small step (proposal, untested): put the scaffold INSIDE the logic (real helper calls that do part of the work, loops that equal a builtin, guards that change a branch), and fix depth by flattening the core chain into temp variables.

## Resources
CPU only, BelowNormal, at most 3-4 processes at a time, RAM under 2 GB each, disk C 105 GB free. Real third-party code was only parsed (TypeScript parser) or run in a vm context without require/process (runu.js) under node --permission; the flag does not block the network by itself, but the code run there was either my own or real units with no network access (no require, no process). Aid index: all landscape labels and scaffold checks self-made by execution (100%); outside input: real function pool and cached embeddings only.
Files: lang2.py, scaf.py, gx.js/gx.py, build2.py, rw2.py, train2.py, snet.py, eval_x.py, zpair.py, gap.py.

time: 2026-12-08T17:43:12.408Z
source: agent-a5046a57ca4f016fe.jsonl
(helper output, saved verbatim; not owner text)

BIG1 is done and it did not pass. Hundreds of weak signals in one joint model do NOT give an "is A better than B" judge for human taste. On the human sets, everything not length is within noise of length. On verified outcomes, only the behaviour-agreement signal works (about 60% top-1), and code text adds nothing to it.

Full report: C:\Users\ilver\Desktop\AI\fork_az\guided\big1\REPORT.md. Pass lines were written first in PASS_LINES.md. A line was added to fork_az/MASTER.md section 6.

**What was built**
- One table of 8,067 pairwise judgements:

| source | pairs | notes |
|---|---|---|
| R: refactors (human chose "after") | 454 | 147 repos |
| B: bug fixes (fix = after) | 1,012 | 186 packages |
| K: my rulings (not the owner's) | 127 | 86 groups |
| V: verified-outcome pairs | 6,474 | exact labels, 1,232 wishes, 727 libraries; 87 wishes are frozen T1/T2 |

- V pairs: two candidates tie on the wish's 20 examples, and only one is right on the 1,232 hidden inputs.
- Panel: 382 exact text measures, plus 7 behaviour measures for V that use no hidden answers. Frozen Qwen layer-6 and UniXcoder embeddings exist for R, K and 145 of the B pairs only.
- Not run (written as NOT RUN in the report):
  - efficiency pairs: only 87 exist
  - repo-consistency pairs
  - trace-net predictions (str2/str3)
  - trust level
  - real-human intent evidence: br1 does not exist, and br2 is a simulated person
- So the panel is 382 + 7 measures, not 1,000.
- Models: length-only, LR, boosted trees, and a multi-task MLP with shared body and source-specific heads. For V picks I also ran listwise, DeepSets-style set-of-candidates and context-centered variants.
- Protocols:
  - own-source grouped CV
  - joint (all other sources plus the own training folds)
  - leave-source-out
  - V-only trained, tested on human sets
- Controls: shuffled labels, and fixed rules ("shorter", "longer").

**Pass lines**
- D1 data: PASS (6,474 V pairs, 727 libraries).
- J1 joint beats "shorter" on refactors, >= 65%: FAIL. Leave-source-out is 46-53%. The best any protocol reaches is 62.2% [56.4, 67.7] (own-source LR); "shorter" (tokens) is 56.9% [48.5, 64.2].
- J2 joint beats length-only by >= 5 on a human source: the letter is met on bug pairs (+20.1 [14.9, 24.8]), but that is worthless. The length model it beats has the wrong sign (28%), and the joint model itself is only 48%. Against a length model trained inside the same source, joint is -12 to -31 leave-source-out, and +3.4 [-6.5, 15.7] on R, +2.8 on B, +1.6 on K with own-source training. Real test: FAIL.
- J3 shuffled control within 45-55 for every arm: FAIL as written. Single shuffles swing to 85 or 15 when one feature is very strong (length, vote). The mean over 30 shuffles is 48-52 for the flexible models. The length-only arms on B and K have means of 45-47 with a huge spread.
- T1 V-only training transferred to human sets: FAIL (R 48-51, B 43-48, K 53-65, and a length model trained on V beats it on K).
- V1 verified picks:
  - Frozen T1+T2, 87 ambiguous wishes: best learned arm 60.3% [49.4, 69.7] against the 85% line, so FAIL.
  - Same arm against twin+vote (53.5): +6.8 [-0.8, +13.7], interval includes 0, so also FAIL.
  - Cross-validation on all 1,232 wishes: best 59.9%, while battery-vote alone gets 60.2%. Twin+vote there is my own re-implementation on the pool inputs, not SYS2's pick.
- S1 listwise or set-of-candidates beats pairwise: FAIL (46.5 and 45.5 against 58-60 for pairwise). These nets were small and may be under-trained.
- A1 families beyond length: naming alone gives +4.2 [2.4, 5.8] on V (verified pairs), and any one of naming, structure, operators or token-shape carries the same signal. Dropping any single family from the full panel changes V by -0.3 to +0.7, so the families are redundant with each other. Nothing helps on R or B.

**Findings**
1. Length is the master variable and its sign depends on the job (bug fix: longer, 75.9%; tidy and my rulings: shorter). A joint model cannot follow without knowing the job, so joint is worse than own-source on every human set. The missing input is context (what are we doing), not more measures.
2. Text features do carry real signal on verified pairs (LR 61.5%, MLP 64.6%, against length 55.1%). It is a "generic-looking piece" prior, not taste, and it does not transfer to human choices.
3. Behaviour agreement does the work on verified picks (about 60% from 7 measures; text adds nothing). That is the existing SYS2 battery-vote idea.
4. Embeddings: Qwen layer-6 trained on bug pairs and rulings gives 60.0% on refactors, the same lead MODEL2 found. It is still a lead only: below the 65% line, with intervals containing the length baseline.
5. Context-centering the features inside each wish lifted boosted trees from 49 to 60 on the frozen test. That is one run on 87 wishes, so it is a lead only.

**Ceiling and power**
- The only noise ceiling is on K (my retest, 92.5%). Length gets 85-86%, and the best learned arm gets 86.6%.
- R and B are commit actions with no retest, so their ceiling is unknown.
- Intervals are about ±7 points on R and K, ±4 on B, ±2.5 on V pairs, and ±10 on the frozen picks. A gain under about 8 points over "shorter" cannot be seen on R.

**Caveats**
- My own V wishes (E) exclude only the same package, which is easier than the official T1/T2 exclusion. The frozen test uses T1/T2 only.
- The "partial correlation with length removed" is high on K (+0.43), but accuracy does not rise above length. I read it as my rewrite operations leaking in through non-linear length, not as taste.
- The negative result covers these 382 + 7 measures and frozen embeddings, not every possible signal.

The code, tables and raw outputs are all in C:\Users\ilver\Desktop\AI\fork_az\guided\big1\. No money, no other machines and nothing under Ilvera OS were touched. No background process of mine is still running.

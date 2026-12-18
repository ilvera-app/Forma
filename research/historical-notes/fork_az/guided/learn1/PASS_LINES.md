# LEARN1 pass lines (written 2026-12-08 BEFORE any LEARN1 number)
Question: does training on a LANDSCAPE (many different algorithms, same behaviour; free exact labels) fix SEE1's real-data failure?
All gaps: paired bootstrap 95% (over test items; over libraries/groups for real data). Deterministic seeds. CPU only. Test data never trained on.

## Part E: exact worlds (bool 6 vars; u8 if time). Test = behaviours never in train, programs LARGER than train.
E1 multi-task (outputs+trace+contrastive+masked-subtree) beats single-task (outputs only) on held-out same-behaviour retrieval MRR by >= +0.05, CI above 0.
E2 equal program count: deep variants (rewrite-system, structure really different) beat shallow twins (commute/rename-level) by >= +0.03 MRR, CI above 0; and beat random-structure variants (right behaviour label not required: random programs, same count) by >= +0.05.
E3 curve: variants per behaviour 1,3,10,30 (a) at equal number of behaviours, (b) at equal total programs. Report both; "more variants helps" = (a) slope CI above 0.
E4 controls: shuffled behaviour labels must be <= 0.05 above chance MRR.
## Part R: real held-out data (night2/a 183 questions, candidates ~2,200; SEE1 baselines: raw behaviour 0.346, words 0.329, SEE1 Z 0.205)
R1 retrieval: best LEARN1 code-only vector beats words 0.329 (CI above 0) AND beats its own shuffled-label control and untrained net (CI above 0).
R2 fusion: best learned + raw behaviour beats raw behaviour alone by >= +0.02 (CI above 0) and beats fusion with the shuffled control.
R3 guesser (unseen real functions, unseen probe inputs): throws and identity heads beat best simple baseline (majority by input kind, copy input, nearest in words) by >= +0.02, CI above 0, on BOTH heads. (SEE1 KILL line was +0.02 on throws: FAIL.)
R4 picker (T1/T2 strict 240 targets, 12.3k pieces, same rules as GROW1): learned tie-break beats twin+vote 39.2 (T1) by >= +1.0, CI above 0, and loses no more false-friend targets than twin+vote (5). T2 reported with same line.
R5 data need (real): deep variants (algo1 landscape) beat equal-count shallow twins (night3/a) on R1 by >= +0.02, CI above 0. Needs algo1; if it does not arrive: NOT RUN.
## Verdict rules
"Fixes SEE1 failure" = R1 passes AND (R3 or R4) passes on real data. If only Part E passes: "works in exact worlds only". Failure is reported as failure; no "partly".
Each round <= 25 min, early stop if held-out val does not move for 2 evals. AID INDEX: all labels are exact by execution (self-generated) = 100% self; the only outside input is the real function pool.

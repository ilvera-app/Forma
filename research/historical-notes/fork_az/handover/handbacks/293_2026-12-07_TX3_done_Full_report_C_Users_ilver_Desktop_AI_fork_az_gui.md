time: 2026-12-07T20:49:32.365Z
source: agent-a6e793eccf09c7896.jsonl
(helper output, saved verbatim; not owner text)

TX3 done. Full report: C:\Users\ilver\Desktop\AI\fork_az\guided\tx3\REPORT.md (written OK). Nothing was run. These are proposals only.

KEY POINT (plain): A "fixed function that gives the same many-dimensional answer every time" is EASY. Any fixed set of measures does it, and so does a fixed model with a fixed seed and versioned data. The hard part is VALIDITY: does the vector track taste? Our past tests say cheap code features do not (X3: only "shorter"; TR-C: +2 points over "shorter"; CTX1: context does not help). To avoid boxing taste into a few preset axes, use a WIDE fixed panel (hundreds of exact cheap measures) and let data pick the directions.

READ vs MEMORY: I opened abstracts only for Ray "naturalness of buggy code" (1506.01159), ContraCode (2007.04973), Ithemal (1808.07412), Silva "Why we refactor" (1607.02459) and rewarded soups (2306.04488). I read all 8 local files. Everything else is from memory and labelled so: Hindle, SZZ, survival, Buse-Weimer, Scalabrino, eye-tracking/fMRI, CodeReviewer details, TransCoder-IR, DOBF, TVM, multi-objective RLHF, Netflix prize, stylometry, policy capturing, conjoint, repertory grids.

13 WAYS (map in report section 2; each row gives the fixed object, signal, limits, CPU feasibility, failure and our data):
1. Wide measure panel.
2. Learned metric from rulings.
3. Language-model surprise (naturalness).
4. Defect/survival from git.
5. Readability models.
6. Review-comment learning.
7. Refactoring motives.
8. Equivalence embeddings.
9. Learned cost models.
10. Reward vectors (Pareto).
11. Matrix factorisation.
12. Compression/MDL.
13. Expert capture (policy capturing, conjoint, repertory grid).
- We lack the data for 5 and 6, and 9 is already covered by exact step counting.
- Silva's finding (people refactor mostly because requirements change, not smells) explains why TR-C's mixed before/after pairs look flat.

RANKED 8 DESIGNS (each has a pass line, controls and a drop condition in the report):
- D1: House-style naturalness. Per-repo n-gram LM surprise, trained on the other files of the same repo. Test: is the AFTER side more at home than BEFORE on the 454 verified pairs? Pass: 62% or more, CI low 55% or more, and 4 points better than a global LM. Controls: swapped sides, LM from a random repo, "shorter".
- D2: Wide panel (200-300 measures, including REAL step growth) plus a learned metric on LENGTH-MATCHED owner pairs. This is the only real validity test. Pass: test-retest 85% or more, leave-one-out 70% or more and 15 points over length-only. Controls: shuffled rulings, 300 noise columns. Free early kill first on x3's 127 rulings.
- D3: Repo-as-judge matrix factorisation (Netflix style). Test: style identification at 5x chance or better, and refactors move toward the repo's centre.
- D4: Survival / later-fix anchor from git. AUC gain of +0.03 over size, age and churn. Low odds.
- D5 (wild): Rewrite-signature. About 40 fixed tidy-up rewrites; before sides should have more applicable rewrites. Pass: 65% or more.
- D6 (wild): Mutation slack. 200 fixed mutants the probes cannot tell apart; after sides should have less slack, and not just because they are shorter.
- D7 (wild): Idiom-dictionary profile. Compression cost given each of 50 cluster dictionaries.
- D8: Owner's own words (repertory grid). 10 triads, then scores. Only after D2 shows he is not "just shorter".

MOST PROMISING TEST: D1 on the 454 pairs. It uses data already on disk, needs no owner and about a CPU afternoon. It asks a new question ("at home in its own project") instead of the "which text feature is better" question that kept coming out flat. Run D2's free early kill in parallel. The owner's 10 minutes on D2 (length-matched pairs) is the real validity gate.

DROP THE LINE if D1, D5 and D6 all come in at 58% or lower AND the owner's length-matched retest is under 85% or his model is no better than length +5. Then taste at function level is not learnable from real edits, and only raw owner rulings remain.

LIMITS: abstract-level reading for 5 papers, memory for the rest. The 454 pairs are small npm libraries, and "same behaviour" means equal on 2,216 probes, not proof. A pass would show "tracks what developers did", not "what the owner likes". Ilvera OS was not touched.

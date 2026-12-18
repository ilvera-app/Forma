# TX3: a deterministic, many-dimensional taste function (PROPOSAL, 2026-12-07)
Plain words. Nothing here is tested by me. Designs are proposals.

## 0. What I read
READ (page opened, abstract level only, this session):
- Ray et al., "Naturalness of buggy code": https://arxiv.org/abs/1506.01159
- ContraCode: https://arxiv.org/abs/2007.04973
- Ithemal: https://arxiv.org/abs/1808.07412
- Silva et al., "Why we refactor": https://arxiv.org/abs/1607.02459
- Rewarded soups (many-reward RL): https://arxiv.org/abs/2306.04488
READ (local): BRIEF, TASTE_DEF, TR-A, TR-B, TR-C, CTX1, X3, SUMMARY.
FROM MEMORY only (NOT opened; treat details as unverified): Hindle "naturalness of software" 2012, cache language models, SZZ and defect prediction, code survival studies, Buse-Weimer and Scalabrino readability, eye-tracking/fMRI comprehension (Siegmund, Peitek), CodeReviewer details beyond TR-C's abstract, TransCoder-IR, DOBF, TVM cost model, multi-objective RLHF reward vectors, constitutional/rubric reward, Netflix prize (Koren), stylometry of code (Caliskan-Islam), policy capturing (Brunswik lens model), conjoint analysis, repertory grids (Kelly).

## 1. The key idea, plain
"Deterministic" is EASY. Any fixed program that measures code gives the same vector every time. A fixed model with fixed weights and fixed seed too. Version the data and it is repeatable.
The HARD part is VALIDITY: does the vector track what a human calls taste? Our own tests say: the cheap vectors tried (12 features, code text) do NOT (X3: only "shorter"; TR-C: +2 points over "shorter"; CTX1: context does not help).
So the prize is not "a fixed function". It is "a fixed function with a ground truth we trust". Ground truths we can get: (a) owner rulings, (b) what real projects keep (house style), (c) what real developers changed (454 verified pairs), (d) what survives or breaks later in git history.
Another plain point: "not boxed into a few axes" = do NOT pick the axes by hand. Use a WIDE fixed panel (hundreds of cheap exact measures) and let data choose directions in it. Wide panel = still deterministic.

## 2. All the ways (the map)
Each row: the fixed object / what trains it / can / cannot / CPU / failure / our data.

1. WIDE MEASURE PANEL (rubric vector). Object: fixed list of N exact measures (steps at n,2n,4n, allocations, crash classes, lint rules as 0/1 flags, AST shape counts, name stats, compressed size...). Same code gives same vector. Signal: none to build; direction learned later. Can: huge dimension, readable. Cannot: say which direction is "better". CPU: trivial. Failure: Goodhart on any one axis; size confound (most measures correlate with size; TR-A/Hatton memory). Data: yes (tool belt, eff, pd harness, ESLint rules).
2. LEARNED METRIC FROM RULINGS (policy capturing / conjoint / Bradley-Terry). Object: weight vector or low-rank matrix on the panel, fixed seed, versioned ruling file. Signal: pair rulings. Can: capture one judge's trade-offs; policy capturing in psychology often models experts well with linear weights (memory). Cannot: more than the rulings contain. CPU: trivial. Failure: few rulings vs many dims (overfit), judge = "shorter" (X3), drift, inconsistent rulings. Data: 127 model rulings (x3), 0 real owner rulings yet (OWNER_30 ready).
3. LANGUAGE MODEL SURPRISE (naturalness, Hindle; Ray). Object: n-gram or small neural LM, fixed weights, per-token/per-line surprise vector. Read: buggy code is more surprising; entropy falls after fix; only about as good as static bug finders (comparable, correlational, Java only). Signal: just a corpus. Can: "unusual for this corpus", PER-PROJECT version (cache LM) = "house style". Cannot: say unusual is bad. CPU: n-gram yes; neural small only. Failure: favours boring code; corpus bias. Data: yes (3,343 pool, 454 histories).
4. DEFECT / SURVIVAL SIGNALS (SZZ, lifetime). Object: a label per function: later touched by a fix? survived K commits? Signal: git history, no human. Can: real-world consequence. Cannot: known weak (memory: size, age, churn dominate metrics; SZZ labels noisy: wrong blame, refactor noise). CPU: yes. Failure: untouched = unloved or unused, not good. Data: yes, 454+ histories on disk.
5. READABILITY / COMPREHENSION MODELS (Buse-Weimer, Scalabrino, eye-tracking, fMRI). Object: classifier on human readability ratings of small snippets. Signal: human ratings/time/gaze. Can: a kind of "easy to read". Cannot: transfer (memory: small, volunteer-rated, weak transfer); eye/fMRI need people, no PC use. Data: none here. Skip except as lint ideas.
6. REVIEW-COMMENT LEARNING (CodeReviewer: quality estimation, comment generation, refinement, 9 languages; abstract read in TR-C). Object: big neural model. Signal: human reviews. Can: many "style" dimensions in words. Cannot: CPU-only (big model); we have no review corpus offline. Failure: comments are about context, not taste. Data: no.
7. REFACTORING MOTIVATION (Silva: read abstract). Finding: developers refactor mostly because requirements change, not smells; 44 motives. Meaning: before/after pairs mix many motives, so a single "better" direction should be flat. That is EXACTLY what TR-C saw (58%). Use: split pairs by motive (message kind) before fitting.
8. PROGRAM EMBEDDINGS FROM EQUIVALENCE (ContraCode: same-function variants vs distractors, +2 to +13% on tasks, clone-detection gains; TransCoder-IR, DOBF memory). Object: encoder with fixed weights. Signal: equivalence for free (we have twins + rewrite moves). Can: "same job" distance. Cannot: taste; it removes style on purpose. TRICK: the part it throws away (plain embedding minus invariant one) is a style vector. CPU: only a tiny model. Data: yes.
9. LEARNED COST MODELS (Ithemal: error under half of analytical tools; TVM cost models, superoptimiser costs). Object: net that predicts real cost. Signal: measured cost. Can: efficiency, accurately. Cannot: anything but cost. For us exact counting already beats a net on tiny code. Skip except for non-measurable cost.
10. VECTOR / MANY-REWARD PREFERENCE (multi-objective RLHF, rewarded soups: one model per reward, mix by fixed weights, Pareto front; rubric/constitution: a fixed list of written criteria each scored 0/1). Object: reward VECTOR, never one number; mixing weights chosen at use time. Can: exactly "no preset single taste". Cannot: choose weights. We already do this (TASTE_DEF Pareto). The vector = design 1.
11. MATRIX FACTORISATION OF TASTES (Netflix prize style). Object: SVD of (judge x item) or (project x idiom) counts, sign-fixed, deterministic. Signal: many judges. "Judges" we have: each repo (its own conventions), each linter rule, the owner, me. Can: DISCOVER latent taste dimensions not preset. Cannot: say which is good. CTX1: clusters of libraries were stable (ARI 0.82) but not what we expected. Data: yes.
12. COMPRESSION / MDL (Schmidhuber, Kolmogorov: TR-A). Object: description length given a fixed dictionary; vector = length given each of K cluster dictionaries. Can: "how much of this is idiom X". Cannot: value. CPU: trivial. Data: yes.
13. EXPERT CAPTURE (policy capturing, conjoint, repertory grid). Object: elicited constructs and weights from the owner. Repertory grid (memory): show 3 items, "two alike, one different, why?" gives the owner's OWN dimensions in his words. Can: dimensions we never thought of. Cannot: scale; costs owner time. Data: none yet.

## 3. What we already know (short)
- Cheap code features do not predict taste (T1, X3, TR-C). One judge (me) = "shorter" (X3 83%).
- Refactor/perf commits: no clear axis, "shorter" only 58%, model +2 (TR-C); 13% of refactor commits change behaviour; so rulings need the breaker.
- Context does not change direction, only how often perf work happens (CTX1).
- Taste and fixing a bug point opposite ways (X3). Never use taste to judge fixes.
- Learned scorers get gamed if optimised hard; ~2,000 labels is the floor for big nets (Gao, from TR-B). A small weight vector needs far fewer.
- Gaps: no REAL step counts in TR-C/X3 (static proxy only); no owner rulings; no repo-relative (house style) test; no survival test.

## 4. Ranked designs (8). Pass line + control + drop written here BEFORE any run.
Common rules: repo-grouped folds; fixed seeds; hand-check 20 examples; report CI; never round a fail into a pass.

### D1. HOUSE-STYLE NATURALNESS (per-repo LM surprise)  [best first test]
Object: token n-gram LM (fixed order 3, fixed smoothing) trained on the OTHER files of the same repo at that commit (function removed). Vector = per-token surprise stats + per-line surprise. Deterministic, CPU, seconds.
Test: 454 verified refactor pairs (tr/c/pairs_verified.jsonl; need the repo files at commit, on disk). Is the AFTER side closer to its repo's own style than BEFORE?
Pass: after has lower per-token cross-entropy in >= 62% of decisive pairs, repo-bootstrap CI lower >= 55%, AND beats a GLOBAL LM (all repos) by >= 4 points.
Controls: before/after swapped (should be ~50%); LM from a RANDOM other repo; "shorter" (56.7%).
Drop: <= 55%, or same as global LM (then "house style" adds nothing; taste is not local convention).

### D2. WIDE PANEL + LEARNED METRIC ON LENGTH-MATCHED RULINGS  [validity gate; needs owner 10 min]
Object: ~200-300 fixed measures (include REAL step growth from guided/eff, lint flags, AST shape, names, compress cost, mutation slack of D6), ridge Bradley-Terry, fixed seed. Pairs chosen so lengths differ < 10%, which kills the "shorter" shortcut.
Early kill (free, before owner): the same fit on x3's 127 rulings, length-matched subset + all, leave-group-out.
Test: owner rules 40 length-matched twin pairs (plain words A/B/either) + 15 re-asked later swapped.
Pass: test-retest >= 85%; held-out agreement (leave-one-out) >= 70% AND >= length-only + 15; owner not "always shorter".
Controls: shuffled rulings (~50%); 300 random noise columns in the same fit; length-only; my own rulings as a second judge (do owner and I agree?).
Drop: retest < 85% (taste is noise), or model <= length+5 (panel has no taste content; then owner rulings are used raw as pairs, no function).

### D3. REPO-AS-JUDGE MATRIX FACTORISATION (Netflix style)
Object: matrix (repo x panel/idiom counts) -> sign-fixed SVD rank k (k=3,5,8). Latent dims found from data, not named by us. Fixed.
Test: held-out function -> predict its repo's latent position (style identification); and: do refactors move a function TOWARD its own repo's centre (before vs after distance)?
Pass: repo identification >= 5x chance on held-out functions beyond size-only; AND after-side closer to repo centre in >= 62% of 454 pairs (CI low >= 55%).
Controls: size-only vector; random repo labels; swapped before/after.
Drop: identification <= 2x chance (no style structure) or movement <= 55%.

### D4. SURVIVAL / LATER-FIX ANCHOR
Object: panel vector (D1+D2 measures) -> label from git: function unchanged for next K commits; or later touched by a commit whose message says fix (SZZ-like, noisy).
Test: repo-grouped CV logistic.
Pass: AUC gain >= +0.03 over (size, age, file churn), CI above 0.
Controls: shuffle within repo; baseline of size+age+churn.
Drop: gain < 0.02. Expect low odds (memory: metrics are weak here). Value even if fails: tells owner outcomes are not a taste signal.

### D5. WILD: REWRITE-SIGNATURE ("taste = which tidy-ups still apply")
Object: ~40 fixed behaviour-preserving rewrites (var->const, hoist regex, inline single-use, else-if flatten, template string...). Vector = which are applicable, how often (an "unfinished work" profile). Deterministic AST code.
Test: BEFORE sides have more applicable improving rewrites than AFTER sides.
Pass: in >= 65% of 454 pairs (before has strictly more), repo-bootstrap CI lower >= 55%.
Controls: reverse rewrites (should be flat), "shorter".
Drop: <= 58%. Bonus: the 40 rewrites ARE readable axes, found by what developers actually did (var->const was TR-C's top weight).

### D6. WILD: MUTATION SLACK (how tightly code is tied to its behaviour)
Object: 200 fixed deterministic mutants of f (swap operator, drop a branch, change constant). Vector = which mutants the probe battery CANNOT tell from f (equivalent or untested = slack = dead code, redundant guards).
Test: AFTER sides have less slack.
Pass: after lower slack in >= 60% of pairs with CI low >= 55%; and slack is NOT just length (partial: >= 57% among pairs within 10% length).
Controls: random 200 mutants vs same-size random code; "shorter".
Drop: <= 55%.

### D7. WILD: IDIOM-DICTIONARY PROFILE (compression vs K clusters)
Object: K=50 pool clusters (night2/a), a fixed compressor (zstd with each cluster as dictionary). Vector = bytes needed given each dictionary. "Which family does this look like and how much." Fixed, trivial CPU.
Test: nearest-family prediction of held-out function (family labels from clusters) >= 70% vs random 2% and vs "token overlap" baseline; then does the AFTER side move toward the pool-wide dense centre ("more idiomatic")?
Pass: family prediction >= 70% (shows vector carries structure) AND after-side idiomatic in >= 60% pairs.
Controls: shuffled dictionaries; plain length.
Drop: family prediction < 50%, or movement <= 55%.

### D8. OWNER'S OWN WORDS (repertory grid)
Object: owner is shown 10 triads of functions: "two are alike, one differs: how?" We get his constructs (words). Then he scores 30 functions on each (1-5, 2 min each). PCA to 2-4 factors; the fit is fixed afterwards. Dimensions are HIS, not ours.
Test: do his factor scores predict his held-out pair rulings and re-rating?
Pass: re-rating correlation >= 0.8; factor model predicts held-out rulings >= 75% and >= D2 +5.
Controls: random constructs; length.
Drop: no stable constructs (retest < 0.6). Cost: 25 owner minutes; only after D2 shows he is not "shorter" (ask ONE question at a time).

## 5. Rank reason
D1 first: cheapest, uses data on disk, new axis (relative to own project), no owner. D2 second: the only real validity test; run its free early-kill now. D3, D7 test structure (does the vector hold many dimensions at all). D5, D6 are wild but exact and readable. D4 low odds. D8 only after D2.

## 6. The single most promising test
D1 (house-style LM on the 454 pairs), one afternoon of CPU, then D2's free early-kill on x3's data in parallel. Why: our flat results came from asking "which text feature is better". D1 asks "which side is more at home in its own project", a different question that Hindle-type models (memory) and developer habit (convention enforced in reviews) both suggest. If D1 passes, taste has a many-dimensional, exact, deterministic form (per-line surprise vector) with a real ground truth. If D1 and D5 and D6 all fail at <= 58%, then taste at function level is not a learnable function from real edits; keep only owner rulings (D2).

## 7. Honest limits
- Abstract-level reading only for 5 papers; the rest memory.
- All 454 pairs are small npm libraries; "same behaviour" = equal on 2,216 probes, not proof.
- Even a pass shows "tracks what developers did", not "what the owner likes". Only D2/D8 touch the owner.
- A deterministic vector can still be Goodharted if the arena optimises it: keep a hidden exact check and use best-of-8 only (TR-B).

## Verdict (one line)
Making taste deterministic is easy; making it valid is the work: use a wide fixed panel, learn directions from real edits (house style first) and from the owner's rulings on length-matched pairs.
## 3 best next ideas
1. D1 on the 454 pairs. 2. D2 early-kill on x3 data, then 40 length-matched owner pairs. 3. D5 + D6 (two wild exact vectors) on the same 454 pairs.
## Drop this line if
D1, D5, D6 all <= 58% AND the owner's length-matched retest < 85% or model <= length+5.

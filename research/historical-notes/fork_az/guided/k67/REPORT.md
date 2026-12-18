# K6 + K7 report (research and design only; nothing built or run). 2026-12-07

## 0. What I read (honest)
OPENED (abstract page only, short): Darwin Goedel Machine arxiv 2505.22954 (SWE-bench 20->50%, Polyglot 14.2->30.7%, keeps an ARCHIVE of agents; page does not say how regressions or reward hacking are handled); SICA 2504.15228 (17->53% on a SWE-bench subset, agent edits its own code; no gradient); STOP 2310.02304 (an "improver" program run on itself; gain only on a small set of tasks; authors say NOT full recursive self-improvement; model itself unchanged); SWE-RL 2502.18449 (RL on real software-evolution data with a cheap rule reward; 41% SWE-bench Verified; also gained on 5 other tasks, while plain SFT lost on average; NOT self-play).
ALREADY READ in earlier reports (tr/b): DGM full text part, Absolute Zero part.
FROM MEMORY only (unverified): AlphaEvolve, Voyager, Reflexion, STP, expert iteration (STaR/ReST), RFT, test-time compute scaling, EWC/replay, data-flywheel lore.
Local reports read: BRIEF, SUMMARY, tr/b, tr/a (top), merge1 (top). Did not find the "454 repos" list; I guess it is bd3/repos. Not checked.

## 1. K6: what is real self-improvement, what is an illusion

### (a) Definition and the RATCHET
"Gets better on its own" = a number on a FROZEN test goes up round after round, with no human adding knowledge or labels in between, and it never silently goes down.
Ratchet, every round:
1. FROZEN sets, made once, hashed, never used to build anything: (T1) 240 held-out real targets (night2/b); (T2) a second set of held-out real functions from repos NOT in the pool (split by repo, not by function); (T3) the regression set = every task ever solved (grows).
2. Each round: machine runs its loop (no human input). Then score T1, T2, T3 with the exact judge.
3. KEEP the new memory only if: T1 and T2 do not go down, T3 loses zero. Otherwise ROLL BACK to last memory (keep a copy per round).
4. Leak checks: (i) no frozen target or near-twin (behaviour fingerprint distance < small) in memory; (ii) split by repo; (iii) a run with memory built from SHUFFLED/random real functions of the same size as the control; (iv) log what each new item came from.
5. The honest curve: score vs round, with the SAME-SIZE CONTROL curve (more knowledge by simple adding of functions from the pool). Self-improvement only counts if it beats the same-size control. We already know simple adding gives +2.7 points per doubling, so "got better" with no control means nothing.
Pass line for the whole idea: 3 rounds in a row, T1 up each round, above control by a gap larger than the round-to-round noise (measure noise by re-running one round with another seed), T3 never loses.

REAL vs ILLUSION (from sources + our own results):
- REAL: improvement tied to an EXACT or hard-to-fake check (tests, our judge); old versions kept (archive) so you can go back; new knowledge from OUTSIDE (real repos, real commits: SWE-RL); search with an exact scorer (AlphaEvolve shape). DGM/SICA gains are real but small-test and need big LLMs; DGM/SICA have a strong base model doing the thinking. We have no such model.
- ILLUSION: a score that goes up on the same set it was tuned on; learned scorers judging themselves (Goodhart); self-made tasks that only teach itself its own tricks (our toy results: from-zero library 19 vs 0 on random tasks, but ~random on real); "more rounds" where the memory simply grew (that is the knowledge lever, not learning); STOP-style gains on a small task set.
- Our evidence says: learned parts tied their random controls on real code. So any design that needs a LEARNED part to win is, by our record, likely to fail. Designs that only ADD VERIFIED knowledge have a record (+2.7 / doubling).

### (b) Ranked list of 8 mechanisms (best first)
Cost key: all CPU, Idle priority, 2 procs. "Free signal" = costs no human.

1. KNOWLEDGE INGESTION FLYWHEEL (closure extractor on new real repos -> run -> fingerprint -> gate dups -> add)
 - Free signal: function runs alone and matches the original (85% do, night4); dup removal by fingerprint.
 - Likely failure: slowing returns (+2.7 per doubling, slowing); junk/near-dup pieces; no growth in the hard tail.
 - Cheapest decisive test: 2,400 -> 4,800 pieces from NEW repos; rebuild rate on T1/T2. PASS: >= +2.0 points over 2,400 AND above control "4,800 random extra pieces including dups" by >= 1 point. If control equals it, the dup gate is worthless but knowledge still helps. Also measure the curve slope to forecast cost to reach 50%.
2. VERIFIED-SOLUTION REPLAY (every exact-verified solve -> memory + regression test)
 - Free signal: exact judge says equal on all probes (breaker inputs, not only fixed rows).
 - Failure: stored "solutions" are only new compositions of old pieces, so no new coverage (just a bigger index); verified on weak probes = wrong stored.
 - Test: run arena on T1 in 2 passes. Pass 2 may use pass-1 solves as pieces. PASS: pass-2 solves >= pass-1 + 3 on T1 (of 240) AND no T3 loss. Control: pass 2 with the pass-1 solves replaced by random same-size pieces. Note: round-1 self-play gave -1 function; this must beat that.
3. FAILURE MINING (unsolved stored, retried when memory grows)
 - Free signal: the list of unsolved targets and their nearest-piece distance (50/120 have a close piece).
 - Failure: it is only a re-run; gain = mechanism 1's gain. Real value is the BOOKKEEPING: it tells which missing knowledge to fetch.
 - Test: retry unsolved after mech 1. PASS: solved-after-growth on previously-unsolved is >= the rate on a fresh random sample. Better use: take the "missing" list, fetch repos that contain functions near those fingerprints; PASS if targeted fetch beats random fetch of equal size by >= 1 point (this is "learned what to learn", cheap).
4. SELF-MADE CURRICULA FROM REAL FUNCTIONS (mutate real code: change a constant, swap operator, drop a branch, compose two real functions; judged by exact twin-check)
 - Free signal: mutant behaves differently (breaker separates) but is still runnable; "learnable" = solver gets it sometimes but not always (Absolute Zero reward 1 - success).
 - Failure: mutants are near the original, so the memory already holds the parent = solved trivially; or mutants are weird and unlike real tasks (no transfer).
 - Test: build 500 mutants, add as extra pieces (NOT as test). PASS: T1 rebuild up >= +1.0 over control of 500 random real functions added. Likely fail (mutants add little coverage). Cheap, so run it.
5. DISTILLATION OF EXPENSIVE SEARCH INTO A FAST GUIDE (with random-guide control)
 - Free signal: the slow search's own successful paths on training tasks.
 - Failure: our record: learned guides tied random (E3, C). Hard tasks 1.33 vs 1.0.
 - Test: same search budget; guide trained on solved paths of train targets vs RANDOM guide vs a simple "nearest fingerprint first" rule. PASS: more T1 solved than BOTH by >= 5 targets (of 240) at equal evals. If the simple rule ties, drop the learned guide.
6. DECOMPOSITION LIBRARIES (recurring sub-functions found across real code, stored as named blocks; like Stitch/DreamCoder)
 - Free signal: a sub-expression that appears in many different verified solutions (shared use).
 - Failure: this is the learned library that tied random. Gain shows only in toy worlds.
 - Test: library from top-K most-reused sub-parts vs K random sub-parts, rebuild on T1. PASS: +2 targets over random and shorter average solution. Expect fail; do it only with mech 2's solves as source.
7. TOOL / SKILL CHOICE (learn which tool: breaker, rows, memory search, rewrite)
 - Free signal: which tool made progress on which kind of task (logged outcomes).
 - Failure: tiny effect; the "asker" tied fixed rows. Known real win: RANDOM mix of input strategies finds ~20% more bugs than fixed order (I). So a simple random bandit is the thing to beat.
 - Test: bandit (learned by outcome) vs uniform random mix on 1,150 bug pairs, split by repo. PASS: bandit separates >= 3 points more pairs than uniform mix. Likely fail; cheap.
8. TASTE ONLY FROM VERIFIED IMPROVEMENT SIGNALS (a "better" label only when an exact axis moved: fewer bug probes failing, faster, fewer lines at equal behaviour on all probes)
 - Free signal: real fix commits (bd3: 891 test-verified bug fixes) = parent -> fix pairs; exact test pass.
 - Failure: "shorter wins" rewards the bug (53%); code features do not predict taste (T1); fix side not detectable by diff (L, D).
 - Test: predict which side of a held-out bug pair is the fix, from structure only, split by repo. PASS: >= 65% with 95% interval above 50% AND above the "shorter" and "later date" baselines. Prior: fail.

### (c) The one or two designs I believe can be a breakthrough
DESIGN 1 (best): "Knowledge flywheel with a ratchet" = mechs 1 + 2 + 3 glued together. Loop: fetch new repos -> extract/verify -> add -> re-run all unsolved -> store solves + regression tests -> targeted fetch where the missing list points. Why it can work: it is the only lever that ever moved a number. What makes flywheels compound (from the field): labels that are exact (our judge), diversity (new repos, dup gate), selection (ratchet/rollback). What is new here: the failure list steers WHERE to fetch, and the ratchet proves each round. Honest limit: it is "more knowledge", slowing; it might reach 40-50% not 100%. The breakthrough claim would be "keeps climbing with zero human steps, proven by frozen sets", which is real even if slow. Need to measure: slope and cost per point (disk, hours).
DESIGN 2 (long shot): "Verified improvement pairs as the only teacher" = mech 8 fed by mech 4 (mutations of real code + bug-fix pairs). It could give the owner's "taste from verified improvement". We have 1,150 pairs; if even 65% on held-out repos works, it is the first learned thing that beats control on real code. Prior chance low (~10-15%), cost small (one script).
I would NOT bet on distillation, decomposition or bandit: they already tied random.

### (d) What makes me drop each
1. Drop if doubling again gives < +1 point, or no gain above random-pieces control.
2. Drop if pass-2 gain < 3 targets or any T3 loss that rollback cannot fix.
3. Drop the targeted fetch if equal to random fetch.
4. Drop if mutants add < +1 over random real functions.
5. Drop if a simple nearest-fingerprint rule ties it (likely).
6. Drop if reused-parts library ties random parts.
7. Drop if bandit < uniform random mix + 3 points.
8. Drop if below 65% or below the "shorter" baseline.
Whole K6 line: drop if 3 ratchet rounds show no gain over the same-size control.

## 2. K7: design thinking (SMALL; design only)

What good engineers do (partly from memory, unverified; not opened): Parnas "information hiding" (module = a hidden decision that may change; boundary placed around what is likely to change); high cohesion / low coupling; stable public API small, internals churn; "things that change together live together"; depend toward stable things (Martin's stable dependencies); trade-offs = simple vs flexible, speed vs clarity, many small modules vs one big. Research that measures this from repos (memory): co-change / logical coupling mining from version history (Gall, Zimmermann "programmers who changed this also changed"), module recovery by clustering (Bunch), API stability studies (breaking-change rates in npm; semver). So a machine CAN learn it from history; what changes together is a free label.
A machine learns it as: (1) boundary = where dependency edges are dense inside and sparse across, (2) API = names that other files import, (3) stability = how rarely the API line changes while the inside changes a lot.
Data: 454 local repos with git (path not confirmed; maybe bd3/repos). Split by REPO.

TEST K7-1: PREDICT CO-CHANGE FROM STRUCTURE.
 - For file pairs in a repo, label = changed in the same commit >= 3 times (commits touching > 30 files dropped; merge commits dropped). Features = import edge, shared directory, name similarity, shared imported modules. Time split: features/labels from first 70% of commits, test on last 30%.
 - Pass: AUC >= 0.75 on held-out repos. Controls: (a) "same directory" alone; (b) shuffled labels within repo; (c) past co-change counts (the strong baseline: history itself). Structure must beat (a) by +0.05 AUC; honest note if it only matches (c).
TEST K7-2: RECOVER MODULE BOUNDARIES.
 - Hide the folder names. Cluster files by import graph (simple community detection). Compare to real top-level folders (adjusted Rand index) on held-out repos.
 - Pass: ARI >= 0.4 median and above a control of random graphs with same degrees (>= +0.2 gap) and above "cluster by filename prefix". Then check bonus: do clusters predict co-change better than folders do? 
TEST K7-3: DETECT API STABILITY.
 - Label an exported name "stable" if its signature line is unchanged over the last 70% of commits while its file changed >= 5 times. Predict from early features: how many files import it, name length, has docs, is it a function vs object, depth of path.
 - Pass: AUC >= 0.70 on held-out repos; controls: shuffled labels (~0.5) and "number of importers only". Hand-check 20 examples (the owner's rule: numbers come from scripts that can be wrong).
All three: fail honestly if only history-based baselines win. Cost: git log parsing, CPU only, hours. Link to K6: a design score is only useful to the machine if an exact signal ties to it (co-change is such a signal), so these are candidates for "taste from verified signal" (mech 8), not for free taste.

## 3. Verdict and next
VERDICT: the only proven way to keep improving is adding verified real knowledge under a ratchet; every learned helper so far tied its random control, so build the ratchet + flywheel first and treat learned parts as guilty until they beat a random control.
3 best next ideas: (1) ratchet harness + one flywheel round on 2,400 -> 4,800 pieces from new repos (with same-size control); (2) verified-pair taste test (mech 8) split by repo; (3) K7-1 co-change test (cheap, exact label).
Drop this line if: three rounds under the ratchet show no gain above the same-size control.

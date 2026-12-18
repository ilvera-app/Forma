# ARCH_PREP: what we know before the architecture weekend (2026-12-11, written from existing reports, no new runs)

Purpose: one page that puts the owner's vision (worldmodel/VISION.md, MODEL.md) next to what is PROVEN, what FAILED, and what is still OPEN.
Labels: [PROVEN] = tested, numbers in the named report. [FAILED] = tested, did not work. [OPEN] = not tested. [DECISION] = owner must choose.

## 1. The use case (owner)
Give it a real code project + a wish. It makes the change on its own: correct, consistent across the project, few bugs, much faster than an LLM.
Not a retrieval system, not a code printer, no hidden hand-made shortcuts.

## 2. Vision piece by piece
| vision piece | status | evidence |
|---|---|---|
| Read real code into an exact meaning (intent, not text) | [PROVEN] 88% of 5,485 real functions read exactly; 0 wrong | guided/proj2 |
| Whole project in view, edits that break nothing else | [PROVEN] edit + verify in 1-3 s per package, 0 unintended changes | guided/proj2, proj3, proj4 |
| Bugs = visible gap between intent and actual | [PROVEN] real bugs found; about 2 in 3 behaviour reports are real bugs | guided/proj3, proj4 |
| Stored facts near 99.99% correct | [PROVEN] about 99.98% correct (strict bound 0.019%); the 0.01% line not yet proven | guided/clean5, clean6 |
| SPLIT THE INTENT, NOT THE CODE (contracts per part, worked out by checks) | [PROVEN on list tasks] the single part that turned slow code into fast code, with 0 sort knowledge | guided/sort2, sort3 |
| Intuition from its own experience | [PROVEN, but one jump only] 15-25x fewer tries; first guess right on 4/5 new tasks; then flat over rounds | guided/sort2, sort3, self1 |
| Solved tasks become concepts and are reused | [PROVEN for reach] harder tasks reached each round (3/3 vs 1/3 without growth); tries per task do not fall | guided/sort3, sort4 |
| Invents new methods itself | [FAILED so far] clever moves came from hand-written parts or skeletons; space tiny (504) | guided/sort3, sort4 (cheat audit) |
| Growth on growth (compounding) | [FAILED so far] every learning loop: one jump, then flat | guided/self1, sort3, sort4 |
| Own made-up homework as training data | [FAILED] does not carry over to real tasks | guided/self1 |
| Blurry to sharp in parallel rounds (diffusion) over the whole project | [OPEN] never built at real scale | VISION.md 1.4, 5b |
| Proofs inside every layer | [PARTLY] Lean kernel + prover exist (STATE.md); not inside the thinking loop | STATE.md |
| Words -> exact goal | [OPEN] nothing exists | - |
| Faster than an LLM | [OPEN] never timed | - |

## 3. Gaps to test BEFORE fixing the architecture (each at most 30 min, one at a time)
1. Split the intent on REAL code: take about 20 real functions plus a wish (for example "handle emoji", "make faster"). Does the split-and-derive loop work outside list tasks?
2. Invention in a BIG space: break the skeleton parts into smaller ones (space 100x bigger). Does it still find the clever moves? Does the guide now matter?
3. Intuition: design or data? Same guide, 25 / 100 / 400 varied real tasks. Does it keep rising with more domain knowledge, or stay flat?
4. Speed vs an LLM: one fair timed comparison on one real wish in one real package.

## 4. Decisions for the owner
- [DECISION] Words -> goal: may a language model only READ the wish text (all thinking stays in our model, VISION 5c / MODEL 19), or must that be ours too?
- [DECISION] The one "decent soon" target: which real project and which kind of wish we build toward first.

## 5. Rules learned the hard way
- Every learning claim needs a cheat audit: hand-shaped parts, answer key, test close to training, tuning after looking, code changed between rounds, retrieval.
- Fast cycles (minutes), one question per test, results before the next test.
- Build one whole that grows; stop starting new separate experiments.

## 6. Owner lead (2026-12-11): JEPA + Platonic Representation Theorem [PROPOSAL, not read in full]
- Paper: Balestriero & LeCun, "Proving and Improving the Platonic Representation Hypothesis with JEPAs", arXiv 2610.39302. Claim: JEPAs trained on "good views" (two views of the same scene) converge to the same representation up to a rotation; about 42x fewer samples than next-token prediction. Code: github.com/galilai-group/prh-proof.
- Pushback: arXiv 2611.16182, "Same-State Pairs Make One JEPA Proof ... Vacuous". Must be read: our planned pairs ARE same-state pairs.
- Fit with our vision: "same behaviour = same numbers" (VISION 2). Good views for code = different programs with the SAME behaviour (the algorithm landscape the owner asked for), or code vs its behaviour trace. A JEPA on those pairs should learn WHAT code does, not how it is typed. Data we already have: 105k-behaviour archive (play1), variant programs (fast1, sort2-4), 5k lifted functions with traces, 231 false-twin pairs (lift1) as hard negatives.
- Possible gap test 5 (30 min): small JEPA on same-behaviour pairs; held-out: does the embedding tell same-behaviour from different on new code, and does it help the guide transfer (the dedup failure)?

## JEPA test result (2026-12-11)
JEPA1 done: the paper idea does NOT close our transfer gap on the sorting lab. Running code beats reading code; a raw "run on probes" fingerprint is as good as any learned embedding here. Retest only in a bigger world where probes are not enough. See guided/jepa1c/REPORT.md.

## Research + tests of 2026-12-11 (for the weekend)
- Papers: guided/research2/PAPERS.md (25), FORUMS.md (34).
- INV1 (guided/inv1): quicksort INVENTED from generic parts (filter, join, recursive call), checked, 0 wrong in C. Quickselect found but the cost judge only sees small inputs and picked a slow pivot. Binary search not found. Weak spots: parts chosen knowing the targets; no A* baseline yet.
- EXE1 (guided/exe1): best guide so far = run the first step on probes + learned weights (rank 3.9 vs 7.1 old). Dedup still fails.
- EXE1/EXE2 (guided/exe2): an archive of solved PARTS gives reach (hard tasks 0 -> solvable, 2x solved); a learned start picker stops decay. Effort per task does NOT keep falling (one drop, then flat). Grown moves add branches = no gain.
- Rule learned twice: a weak checker lets wrong programs into the archive and they spread. The gate needs exhaustive small + long random inputs.
- Open: compounding (likely needs the step order below the start to learn too), cost judge that sees growth, binary search.
- Afternoon (INV2, INV3, EXE3, EXE4): quicksort and binary search are invented from generic parts with one schedule for every task (6.5 s, 60 s; 0 wrong). Brute force and merge-only search find none of them: the solver shapes (split into parts, solve parts) carry the result, which matches "split the intent". Median needs a bigger answer (size 14) and is not reached without help. Found pivots are fast only on normal inputs (quadratic on built bad inputs).
- Compounding: still FAIL in 4 experiments. Solved tasks get 2-3x cheaper over rounds, but the hard tail (number answers) never shrinks. Every fix improved search from round 1, not learning over rounds.
- Late afternoon (INV4-6, LAD1-3):
  - Inventor with sub-goals found median (22 s) and, under a per-law bad-input judge, chose RANDOM pivots by itself for sort and median (0 wrong). ksmall still not found (if-test choice). Unseen tasks: 2/4 found, but "merge" only as a general sort.
  - Library compounding: LAD3 PASS. Saved inventions offered by a relevance filter, heavy ones held back, failed tasks retried after new inventions: 13-14/18 tasks in 5/5 task orders vs 4/18 without library; no slowdown; 0 wrong in 68 laws. Weak spot: the relevance filter is hand-made.

## Architecture-independent research (2026-12-11 evening) -> guided/research3/, guided/real1/
- RELEVANCE.md: pick knowledge like theorem provers do (k-NN / naive Bayes on behaviour features, small offered list 16-128, usefulness minus cost, made-up training tasks, combine hand rule + learned).
- CHECKERS.md: old version = strongest spec without LLM (fully captures speed/refactor/no-break wishes, not new behaviour); keep proven vs probed facts apart; test every gate on mutants; ~64+ inputs per check, edge cases matter; growth needs any-size bad-input builders.
- COMPOUNDING.md: "one jump then flat" is normal in every learning loop; steady fall needs a layered world + tasks that climb (self-play) + guide that grows + measured cost of knowledge. Our test worlds lacked layers and climbing.
- real1 (measured on real npm code): run functions inside their package (76%), not cut out (28%); exact same behaviour across packages is rare; what repeats is the JOB with different edge cases; small idioms are Zipf but new ones never stop; edge-case probes matter far more than random ones (~2,000 random to stabilise).

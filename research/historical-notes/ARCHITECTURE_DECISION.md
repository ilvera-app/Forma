# ARCHITECTURE_DECISION (2026-12-11): what is real, and one architecture to decide on

Method: 4 read-only audits compared written claims with raw files (jsonl, logs, code). Nothing was re-run except small counts.
Labels: [CHECKED] seen in raw files. [CLAIM] only in a report. [PROPOSAL] not built.

## 1. What really happened (plain)
- Nov 21-23: toy worlds + Lean kernel. Kernel is real [CHECKED: 255 lines, sha a109d06941d54fd4, ~331 theorems in core files, no sorry in core]. Toy results (100% splitter etc.) say NOTHING about real code.
- Nov 22-25: own seq2seq model (model/, 21.7 GB), GPU scaling. Dead end. Easy functions only (2.1% of real code).
- Nov 25-Dec 7: translator + prover pipeline on 20 npm libs, 181 functions [CHECKED]. 133 replay exact, 99 typed, 69 PROVEN (38%), 113 gate pass (STATE.md numbers 89/67/110 are stale). 17 "real bugs" come from hand-written facts, several weak.
  It does NOT migrate a repo: no classes, no wrapped functions, 82 functions never proven, tuned on the same 181 functions, no held-out library run end to end.
  PROVEN = equal to our own model of JS, for the declared Rust types. Meaningful for small pure functions.
- Nov 27-Dec 6: learned parts (Qwen transplant, twins, pickers, bug locator). Every one trained on planted/toy data failed on real data [CHECKED, controls present]. The "twin 0.86" win is circular (it undoes the same mutations that planted the bugs). 0/16 on real bugs.
- Dec 6-11 (fork_az, ~400 helper reports): real, narrow gains:
  * READ real JS into exact form: 89% of 10,109 functions agree on stored inputs [CHECKED as stated; not a proof; 1.9% lifted but wrong].
  * Edit + verify a whole package: 1-8 s, 0 unintended changes. Only npm string helpers, ~5 prepared wishes, not natural language.
  * Fast exact search in C: 500-2,300x, a fixed factor.
  * Invents quicksort/binary search from generic parts (INV): best evidence, but tiny search space, tuned after results, fails on median-like tasks.
  * Every learning loop: one jump, then flat. No compounding.
- NEVER measured: speed vs an LLM. NEVER built: words -> goal, blurry-to-sharp rounds over a whole project, proofs inside the thinking loop.

## 2. Real signals (keep)
1. Exact checking works (record/replay, prover with planted-bug tests, census).
2. Reading real code beats guessing code (structure comes from the source).
3. Given the split, cost ADDS (linear). Finding the split is the wall (4 experiments).
4. Real data beats made-up data. Behaviour (running code) beats text.
5. Guess-and-check helps wherever a cheap exact checker exists.

## 3. THE ARCHITECTURE (one spine) [PROPOSAL, built only from pieces above]
WISH -> READ -> WISH TREE -> SOLVE parts -> JUDGE -> MEMORY -> PRINT

1. WISH. Phase A: wish = "same behaviour in other language" or "this change to this package" (code-given, exists). Phase B: words -> wish (nothing exists; needs owner decision on a reader model).
2. READ (exists: lw1/lift2/slice). Real source -> exact concept form + recorded behaviour (cp1) + intent facts (in1). Whole project stays in view as one graph.
3. WISH TREE (blurry -> sharp). Root = outside behaviour of the project. Each node = a contract. Split only where the exact factor test / source structure says. The structure comes FROM THE READ CODE (the one place splits were found reliably). Levels refine in rounds; a failed leaf re-opens its parent.
4. SOLVE parts. Order: reuse proven part from MEMORY -> lift from source -> generic-parts search (INV/FAST1 C engine) -> "can't" (visible). Learned guide only ranks choices; never decides.
5. JUDGE (exact, the anchor). Replay + prover (pv4) + gate G1-G7 + project-wide guard ("no other check gets worse") + independent C audit. Level per piece: PROVEN > BOUNDED > TESTED. Planted-bug test for every new check.
6. MEMORY. Only judge-approved pieces; behaviour fingerprints for lookup; census + quarantine.
7. PRINT. Typed Rust (t4) first; others later. A change re-checks only dependents.

What is NOT in it (on purpose): own seq2seq model, Qwen transplant, learned teacher, self-made homework, macros, planted-bug training.

## 4. Gaps, in order (each one small test, one number)
G1. Held-out test: run the full spine on 5 NEW libraries nobody tuned on (no new rules). Number: % proven / tested / can't.
G2. Time one real wish against an LLM on the same package. Number: seconds + bugs.
G3. Split from real code: 20 real functions + a wish; does split-and-derive work outside list tasks?
G4. Retrain one learned ranker on the ~1,150 real bugs WITH a shuffled control.
G5. Blurry-to-sharp rounds on a 20-50 function project (BLUR1 had the split given; test finding it from source).

## 5. Cleanup (nothing deleted; owner decides)
Regenerable weight ~15 GB: gpu, lm1, w2, tp1 data, ke1, w1, l3; model/ checkpoints 21.7 GB; work/ duplicate; *_before_* backups.

## 6. Decisions for the owner
D1. First target: (a) change a real package from a wish, or (b) whole-repo JS->Rust migration. Recommended: (a) first, migration = a special wish later.
D2. Words -> wish: may a language model only READ the words? (ARCH_PREP asks the same.)

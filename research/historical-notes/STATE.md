# STATE: everything tried + current architecture (written 2026-12-05)

One file for a new agent. Read this, then CLAUDE.md (how to talk to the owner), then worldmodel/VISION.md and worldmodel/MODEL.md (the owner's goal). Every claim below points to a report; numbers were checked by the main session against the result files unless marked "helper claim".

## 1. The owner's goal (his words, short)
- A new AI for software work that is NOT an LLM wrapper. It thinks in concepts and proofs, blurry to sharp, syntax last.
- WE write the code: translate, implement, design architecture. An LLM may be used only for world knowledge and architecture ideas.
- Must be far better than LLMs in quality (proven correct, also free of the original's bugs) and speed.
- Later: understand tool calling and agent workflows.
- Main score: real migrations (whole repos into another language, identical behaviour). Report two scores: translator only vs with AI.
- No LLM teacher, no toy tasks: learn from real data (real bugs).

## 2. Current architecture (what actually runs)
Entry: `bash e2e/migrate.sh all` (Git bash on Windows, NOT WSL). Table: e2e/SUMMARY.md. Benchmark: 20 frozen real npm libraries, 181 functions (rb1/BENCH.md).

Per library, e2e/mind.py builds a concept graph and a policy picks skills per concept:
1. LIFT: read the JS/TS source into our concept language (lw1, mg2, fix_*). Exact JS meaning, checked vs node.
2. RECORD: 124k hash-locked real calls of the original (cp1), incl. trap inputs.
3. INTENT: facts from README/d.ts/tests/reference programs (in1) -> flags bugs in the ORIGINAL.
4. TYPE: infer Rust types from source + recorded values (ty1, t3, t4: t4/ty1/tprint.mjs, run.mjs).
5. PRINT: translator writes Rust (t2: plain; t4: typed, clippy + rustfmt clean). Runtime e2e/runtime/rt4.
6. REPLAY: run Rust on all recordings, must match exactly.
7. PROVE: pv4 prover (z3 + cvc5) proves JS == Rust for ALL inputs (pv3, pv4; glue e2e/pv_glue.py, pv_uni.py, pv_abs.py, pv_pr3.py, pv_pr4.py). Verdicts PROVEN / BOUNDED / REFUTED(counterexample) / UNKNOWN.
8. GATE: anti-cheat rules G1-G7 (cp1). BUILD crate + crate tests. REPORT.
9. SQ1 (sq1/): call-sequence checker, JS vs Rust over chains of calls, shrinks failures.
Learned part in the loop: lp1 policy (tree-boosted, which skill to try). Small effect.
Formal base: Lean kernel (worldmodel/, 255 lines, sha a109d06941d54fd4, never change) + ~200 Lean theorems; `python worldmodel/audit.py` re-checks.

Trust rule for PROVEN: every new proof method gets planted bugs; a planted bug that comes out PROVEN must be shown to be the same program, else the method is unsound. Trusted pieces listed in pr3/TRUST_ADD.md, pr4/TRUST_ADD.md.

## 3. Current numbers (e2e/SUMMARY.md, 2026-11-30)
| functions | exact replay | typed | PROVEN | gate pass | real bugs in originals |
|---|---|---|---|---|---|
| 181 | 133 | 89 | 67 | 110 | 17 (+2 from SQ1) |
History of PROVEN: 0 (rb1) -> 46 -> 57 (pr2) -> 65 (pr3) -> 67 (pr4). pr4 found and fixed 2 real prover soundness holes; recheck 67/67 still PROVEN (pr4/out/recheck.jsonl).
Where the other 114 stop (pr1 census): typing step ~99 (two-type values, any-typed inputs, objects/arrays changed in place, outside packages, callbacks, regex), prover ~20 (timeouts, Math.pow last-bit node vs Rust, clippy NaN loop shape), replay ~10. pr3/FINDINGS.md, pr4/FINDINGS.md.
Speed: hours for a full run; per-function limit up to 1500 s.

## 4. Real-bug data
- bd1: survey of sources (no big runnable JS bug set exists).
- bd2: 256 clean test-verified bugs (test fails at parent, passes at fix) from 50 repos.
- bd3: ~1100 npm repos queued; stopped 2026-11-30 by owner at 891 clean (bd3/out/bugs.jsonl, resume bd3/out/RESUME.md, counts `python -I bd3/summarize.py main`). Hand check 18/20 real bug fixes.
- Total ~1150 clean real bugs. Not yet used for training.

## 5. Everything tried (one line each; folder = report)
WORKED
- real1: 180 real functions rebuilt in our language, 0 wrong. lw1: language wide enough for all 181 bench functions.
- t2/t3/t4: translator 167/168 exact; typed Rust 61 -> 89.
- pv2/pv3/pv4/pr1-pr4: proofs 28 -> 67.
- cp1: record/replay/anti-cheat gate. in1: intent facts find real bugs in originals. sq1: sequence checker found 2 new real bugs.
- gc1: guess-and-check printer (no AI). gc2/gc3: learned "intended code twin" finds planted bugs 0.86 (survives renaming, fresh code).
- jepa1 E arm: guess few + check on Lean 0.15 -> 0.64 (frozen Qwen vectors, no training).
- f1: one net that does not forget (toy-ish tasks). rs1: e-graph restructuring.
FAILED (do not repeat)
- model/ (HANDOVER.md): own seq2seq proposer, only number/boolean code, 0.1% of real functions fit; drops 98% -> 70% with size.
- t1, l3: self-training rounds on real data: no gain.
- gpu/gpu2: scaling own model: loss floor 1.44 regardless of size/data.
- lm1: LLM as teacher (not finished; owner later ruled out LLM teacher).
- tp2, sg1, ar2, ar3: transplant Qwen layers into our core / Q-Former bridge: wins on toys, chance on real benchmark.
- gc4: c-twin on 16 REAL bugs: 0/16. gc5, gc6: learned rule pickers: fail. bl1: learned bug location on 256 real bugs: chance, below simple branch-count rule.
- bt1 (test-time training), r10 (restart), tl1/nc1/rf1/dx1 (search variants): small or no gain.
- zs1: accuracy falls with size (96% -> 71%).
Pattern: hand-built exact parts (translator, prover, recorder, gate) work. Every learned part trained on planted/toy data failed on real tasks. Root cause seen: too little real data (16 bugs then; ~1150 now).

- 2026-12-05/06 night (j1, night1/): see night1/SUMMARY.md. No breakthrough; behaviour-based memory of functions was the one strong signal.

- FORK (owner-defined 2026-12-06, separate from main line): fork_az/README.md, AlphaZero-style arena proposal.

- FORK results 2026-12-07: fork_az/SUMMARY.md (positives in exact toy worlds; no learning-by-itself on real code).

## 6. Open / not done
- pr5 (typing step fixes) was stopped mid-run by owner; partial notes in pr5/ (progress.md, RESUME.md). Check backups *_before_pr5_* before trusting e2e files; run `bash e2e/migrate.sh all` and compare with section 3.
- Retrain a learned part on the ~1150 real bugs with a shuffled control (BL1-style) - never done at this size.
- Proposals untested (ck1): fast-check model-based tests, Kani, Daikon-style invariant guessing proven by pv4; TLA+ only for stateful/async code.
- Known port bug: jsonpointer set (Rust throws on index >= 2^31).
- Nothing exists yet for: natural-language task input to working code, new feature writing, architecture design, multi-file apps, async/IO, other source languages, tool calling.

## 7. Rules for the next agent
CLAUDE.md rules. Never round a failure into a pass. Look at examples before trusting a number. No money (GPU) or other machines without the owner's clear yes. Never touch "Ilvera OS" / laptop "ilvera". CPU: Idle priority, OMP_NUM_THREADS=2, total < ~70%. Disk C > 100 GB free. Back up files before changing (*_before_<task>_*). Logs: worldmodel/OVERNIGHT_LOG.md (one line per result).

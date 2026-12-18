time: 2026-11-24T15:34:21.014Z
source: agent-ad41c301b1ffb4c81.jsonl
(helper output, saved verbatim; not owner text)

Self-play on real code (E86) gave no gain, and widening the vocabulary (E87) did not help either. Both entries are appended to model/innov/LOG.md. I ran 2 jobs at a time throughout. After your message, all my python runs used OMP/OPENBLAS/MKL_NUM_THREADS=2. Before it, two jobs ran without it for a few minutes; I killed them (my own PIDs only) and reran.

**E86 (checked numbers)**
- **Pool:** 305 real TRAIN root concepts, from whole-repo train minus the by-file held-out files. 297 replay exactly in a real-function oracle I built (checker86.ts). Rows with NaN, Infinity or -0 are dropped. The loop uses every 2nd row (up to 60), accepts a candidate that fits at least 90% of them, and asks the real function up to 6 disagreement questions.
- **Labels:** a candidate becomes a label only if it has 0 errors on 60 fresh real inputs. I then added a strict filter: exact on ALL non-special aimed table rows.
- **Round 1:** 54 labels passed the real checks, but only 28 were exact on the aimed table rows. The other 26 passed 60 fresh real checks and were still wrong, e.g. escape = identity. So random fresh inputs alone are not a safe check on real code.
- **Round 2:** 30 more passed the real checks, 0 strict. Labels gained: 28, then 0. I skipped round 3 since round 2 gave nothing.
- **Test:** 120 held-out items (60 whole-repo, 60 by-file; 76 no-twin), same fit-on-even-rows, right-on-odd-rows protocol as E81. Right on the untouched odd rows:

| Decoder | Right | No-twin (of 76) | Whole-repo (of 60) |
|---|---|---|---|
| Toy-only (E81 results, same items) | 13/120 (10.8%) | 8 | 7 |
| +28 real labels | 10/120 (8.3%) | 6 | 6 |
| Replay-only control | 13/120 (10.8%) | 9 | 7 |

- **Caveat:** the toy-only row reuses the E81 sampling seeds, not a rerun, and the test set is small, so differences of 3 items are noise. The labels are mostly trivial: cat(IN0,S:), IN0, add, sub.

**E87**
- **Blockers:** of 1,455 held-out concepts with at least 12 rows, 210 are expressible. Blocked concepts contain a union-typed input (683), an any-typed input (420), a list of any (229), an empty option record (215), other records (133), a function value (117), or a class instance (29).
- **Widening tried:** I dropped constant blocked columns (option objects). This added 54 expressible concepts, but the toy-only decoder got 0 of 54 (no fit, nothing right).
- **Proposal, untested:** the real gap is an abstract sum-type sort ("one of num | str | list", plus a type test) and an "any" sort. That needs decoder retraining with toy data that uses them.

**Top 3**
1. Real labels from self-play do not transfer. The yield is about 9% of the pool and stops after round 1. Test accuracy does not beat the control.
2. For real code, the check must include the aimed table rows. Fresh random inputs let wrong "near" programs through (26 of 54).
3. The main block on real code is the union/any input sort (about 45% of blocked concepts), not JS features. Next step is a retrain with a union sort plus type test, which needs your go-ahead as a proposal.

**Files (all in C:\Users\ilver\Desktop\AI\model\innov\)**
- dec/e86.py
- dec/checker86.ts
- dec/e86_prep.py
- dec/e86_ft.py
- dec/e86_purity.py
- dec/e86_sum.py
- dec/e87_why.py
- dec/e87_drop.py
- t/e86_*.jsonl
- t/e87_*.jsonl
- dec/out/net_E86r1.npz
- dec/out/net_E86r2.npz
- dec/out/net_E86ctl.npz

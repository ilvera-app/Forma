time: 2026-11-28T19:45:06.609Z
source: agent-a51b8cc445cd342a4.jsonl
(helper output, saved verbatim; not owner text)

JEPA-1 is done. The meaning arm (D) is clearly worse than plain cosine (B). So P1 fails, P2 passes, P3 passes. All files are in C:\Users\ilver\Desktop\AI\jepa1. I could not write REPORT.md (the tool blocked it), so the full report is below.

**Result.** Each item is a Lean goal with 13 candidate lemmas. An arm scores 1 when Lean accepts its top pick. ± is the binomial SE. Dev has 55 items, test has 129.

| arm | dev | test |
|---|---|---|
| A name overlap | 0.09 ± 0.04 | 0.15 ± 0.03 |
| B raw cosine (Qwen block-8 vectors) | 0.44 ± 0.07 | **0.50 ± 0.04** |
| C words (full Qwen log p of the name after the goal, summed) | **0.51 ± 0.07** | 0.38 ± 0.04 |
| D meaning (MLP + SIGReg, block 12, λ=1, 40 epochs, 3 seeds) | 0.38 ± 0.07 | 0.32 ± 0.04 |
| D2 = D trained on shuffled pairs | 0.09 ± 0.04 | 0.12 ± 0.03 |
| E = Lean checks top-3 of C (C was best on dev) | 0.71 ± 0.06 | **0.64 ± 0.04** |

**Pass lines (test, written in jepa1/PASS_LINES.md before any arm ran):**
- **P1 FAIL:** D minus B is −0.18, paired SE 0.049.
- **P2 PASS:** D minus D2 is +0.20, paired SE 0.050. Training on real pairs learned something.
- **P3 PASS:** check@3 is 0.64. This pass comes from arm C (words), not from D.
- Check@3 for the other arms on test (not a pass line): B 0.65, C 0.64, D 0.56, A 0.25, D2 0.26.

In plain words: the meaning predictor learned something real, but it loses to simply comparing the raw Qwen vectors. "Guess 3, Lean checks" works (0.64) with B or C as the guesser.

**How it was run:**
- **Training pairs:** 2000 pairs from 1413 goal theorems, 1628 lemmas and 445 Mathlib modules. I checked module names: none of the 115 T5 dev/test modules is used, for goals or for lemmas. Dev/test theorems are also excluded as lemmas.
- **Texts:** a lemma is "theorem name : statement"; a goal is "example : goal".
- **D:** an MLP on the goal (896→1024→1024→256) and a linear map on the lemma (896→256). Loss is squared distance plus λ·SIGReg on both sides (Epps-Pulley test, 64 random projections). The score is minus the distance. D2 is the same with shuffled lemma targets.
- **Knobs, set on dev only:** B layer {8, 12}; C sum or mean; D layer {8, 12} × λ {0.1, 1, 10} × epochs {10, 40}.
  - The dev label for tuning was "the candidate is one of the known closing lemmas" (checked by Lean when bm1 was built). It can only undercount, because other candidates can also close a goal.
  - Test ran once.
- **Lean grading:** bm1's grader, copied into jepa1/lib and unchanged. It checked the top-3 of every arm on dev and test: 1494 checks, 0 timeouts.
  - Arm A gives exactly bm1's own numbers (0.091 dev, 0.147 test), so the grading matches bm1.
- **5 test items looked at by eye** (out/look5.txt): the picks make sense.
  - B and D find the right lemma when its statement looks like the goal (Nat.bitwise_lt_two_pow, Finset.image₂_subset).
  - C finds general closers that the vector arms miss (Subsingleton.elim, List.append_nil).

**Cuts and limits:**
- **Smaller than planned**, because the CPU was too slow (you agreed):
  - 2000 pairs instead of about 8000, and inputs capped at 128 tokens.
  - For embeddings only Qwen blocks 1-13 ran. Blocks 8 and 12 give the same values as in the full model; deeper layers were not tried.
  - Arm C used the full model with its head.
  - More pairs or deeper layers might help D. That is a guess, not tested.
- **The best-on-dev choice is noisy.** C is best on dev but falls on test (0.51 → 0.38); B goes the other way. Dev has only 55 items.
- **Closed mode only:** 13 candidates, many with similar names from the same area. The real open task was not tested.
- **CPU:** 2 threads, Idle priority (the first embedding job ran at Normal for about 25 minutes before I lowered it).
- **Nothing outside jepa1/ was edited.** Lean and its toolchain are untouched.
- **Leftovers:** all my processes are closed, including leftover lean/lake processes after timeouts. The python process still running (PID 42604) is not mine. Lean's temporary folders (jepa1/work/bm1t5_*) are still there: my `rm` did not delete them. They are safe to delete.

Files are in C:\Users\ilver\Desktop\AI\jepa1:
- PASS_LINES.md
- make_pairs.py, embed.py, arm_c.py, arms.py (`tune` / `final`)
- lean_matrix.py (not used: grading every candidate was too slow)
- lib\ (copied grader)
- out\ has the results: results.json, dev_tune.json, knobs.json, picks.json, look5.txt, pairs.json, lean_dev.json, lean_test.json

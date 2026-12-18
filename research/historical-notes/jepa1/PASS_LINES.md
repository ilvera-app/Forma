# JEPA-1 PASS LINES (written BEFORE any arm was run; not changed after)

Task: bm1 T5 closed mode. Each item = a Lean goal + 13 candidate lemma names. An arm ranks the candidates.
Score of an arm (A..D2) = top-1 candidate accepted by Lean (bm1 T5 grader, copied to jepa1/lib, unchanged).
Score of E = check@3 = Lean accepts at least one of the top-3 candidates of the best arm on dev (A..D).

Arms: A name overlap (bm1 baseline), B raw cosine of frozen Qwen2.5-Coder-0.5B embeddings (goal vs candidate),
C words = frozen Qwen log-likelihood of the candidate name after the goal, D meaning = small MLP predicts the
lemma embedding from the goal embedding (distance loss + SIGReg, LeJEPA 2511.08544), D2 = D trained on shuffled pairs.

Training pairs only from Mathlib modules NOT in T5 dev/test (checked by module name; count reported).
Knobs (layer, sizes, SIGReg weight, epochs, C normalisation) chosen on dev only. Test is run once.

- P1: D > max(A, B, C) + 2 paired SE on test (paired SE = std of per-item difference / sqrt(n), vs the best of A,B,C on test).
- P2: D > D2 by 2 paired SE on test.
- P3: E check@3 >= 0.35 on test.
Each line is PASS or FAIL. No "partly". 5 test items are looked at by eye before trusting numbers.

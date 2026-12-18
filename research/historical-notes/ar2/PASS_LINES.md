# AR2 PASS_LINES (written BEFORE the final runs; not changed after)

Setup fixed now
- Families (own mini-benchmark, because bm1 had no items yet and its planned size, 200-500 items per family, is too small to train on): T1 python code -> DSL program; T2 examples -> DSL program; T3 two python functions -> same or different. Exact graders by running code. Test sets: test_seen (new programs, seen styles), test_comp (programs with a bigram of ops never seen in training), test_style (T1, T3 only: code written in 2 styles never seen in training).
- Same architecture in 3 arms: DONOR (frozen whole Qwen2.5-Coder-0.5B layers 0-13, hidden states of layers 5, 9, 13, all tokens), SCRAMBLED (same tensors, every weight matrix entries shuffled, same scale), HAND (no donor; hand features per token + hashed token embedding). Only the small bridge + core train. Same data, same steps, same seeds.
- One interface step: the cached token states are PCA-compressed 2688 -> 512 numbers per token (fit on training tokens). Donor weights are never cut.
- Numbers: accuracy with binomial SE; arm differences are PAIRED over the same test items (SE of the mean per-item difference).

Lines
- P1 (main claim, knowledge is used): DONOR beats SCRAMBLED by more than 2 paired SE (last round, test_seen + test_comp pooled) on at least 2 of the 3 families.
- P2 (knowledge beyond hand features): DONOR beats HAND by more than 2 paired SE on at least 1 family on test_seen + test_comp, and on at least 1 of T1/T3 on test_style.
- P3 (refinement rounds): last round beats round 1 by more than 2 paired SE on at least 1 family (reported on its own; not part of P1/P2).
- P4 (graders sound): for each family, 30 gold answers graded 1.0 and 30 wrong answers (empty, wrong op, wrong parameter, flipped verdict) graded 0.0.
- P5 (not a shortcut): the constant / majority answer scores under 5% on T1/T2 and within 2 SE of 50% on T3 on test_seen.
- A line that is missed is reported as missed, with the number. A gap under 2 SE is called "no difference". Seeds: results use all seeds that finished (stated); if only 1 seed finished it is stated and the item-level SE is the only noise estimate.

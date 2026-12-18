time: 2026-11-27T19:40:05.981Z
source: agent-a35df9fa1e36a3bc2.jsonl
(helper output, saved verbatim; not owner text)

## SG1 REPORT: PARTIAL. Built, but the measurements are NOT done. Nothing below is a pass.

## Summary
1. The wide test set is built: 3,302 graphs, 14,923 nodes, 4 domains. It is held out by source.
2. The surgeon, the width adaptation, the core, the trainer and the analysis scripts are written.
3. One check passed: my own donor forward pass matches the Hugging Face model (cosine 1.0), so cuts and gradients are measured on the right network.
4. The surgeon is NOT finished. It is running, at its first importance pass.
5. So I made no cores at several sizes, no transplant / random / scrambled comparison, and no curves. All of these are NOT MEASURED.
6. I did not run the training speed test; I killed it to obey your one-process rule. I did not run the e2e smoke test.
7. PC state when I stopped: free RAM 2.4 GB (your rule is above 4 GB), CPU about 96%. I kept one process, the surgeon (PID 45308). It will not survive if you stop it.
8. Every line in PASS_LINES.md is still NOT MEASURED.

## What exists (all in C:\Users\ilver\Desktop\AI\sg1\)
- PASS_LINES.md. Written before any run. It covers the gate, T1 transplant vs random (more than 2 SE in at least 2 domains), T2 vs scrambled, size at 95%, sharpening, data efficiency, and the surgeon line.
- build_wide.py gives data/wide.pkl. The held-out unit is the source, in 4 balanced folds.

| domain | what the targets are | held-out unit | graphs | sources |
|---|---|---|---|---|
| code | out type + 4 facts + derived-fact flag; data_night real concepts, three blur levels used as rounds 1/2/3 (types only, then name, then behaviour rows) | repo | 160 (about 600 concepts) | 63 |
| math | lemma used (premise choice), corrupted statement, field, proof size | Mathlib module (3-part name) | 800 premise + 300 corrupt | 95 |
| functions | two programs equal, facts of a program (synthetic, exact on a test grid); output class of 181 real functions (cp1 recordings) | root operation / library | 500 + 180 + 362 | 28 |
| reasoning | properties of every in-between list value, exact | op skeleton | 1,000 | 934 |

- Fold sizes: code 40 graphs per fold, math 275, functions about 260, reasoning 250.
- embed_wide.py gives data/emb.npy. It holds the pooled donor layer-6 and layer-10 vectors of 9,078 texts. Qwen layers 0-9 stand in for the frozen encoder; the tp1 export was not used.
- calib.py gives data/calib_f3_E10.pt. It has 8 knowledge tasks of 56 train and 40 validation texts each, from folds 0, 1, 2 only. Fold 3 is the test fold and was not touched.
- donor.py is the donor forward pass with head and neuron gates, and real slicing for pruned layers.
- surgeon.py: Taylor importance of heads and MLP neurons, cuts in steps of 80% down to 6.5%, a knowledge check after each cut, and restore of any cut that costs more than 0.015 AUC. It drops the embeddings and LM head.
- adapt.py: the SVD width adaptation. data/basis_f3_E10.pt was made.
- core.py: per-layer heads and MLP, 3 diffusion/zoom rounds with feedback of predictions, 4 domain heads.
- train.py, run_all.py (tune / main / data / final), analyze.py (paired bootstrap over test sources) and core_api.py (the e2e hook; PROPOSAL, untested).
- out/examples.txt has sample items. I looked at them and fixed bugs they showed: the code levels were nearly identical, and the math text had a leading comma.

## Numbers I have
- The unpruned donor's knowledge-check score is a mean AUC of 0.671. By task:

| task | AUC |
|---|---|
| code | 0.82 |
| math goal | 0.73 |
| math corrupt | 0.54 |
| math premise | 0.48 (chance) |
| functions equal | 0.60 |
| function facts | 0.77 |
| real function output | 0.77 |
| reasoning | 0.65 |

- The knowledge check is noisy: 40 validation items per task. Read the surgeon's keep/restore decisions with that in mind.
- SVD energy share (kept variance) and per-layer rho are saved in basis_f3_E10.pt, but I did not read them out.

## Limits and honest problems
- Code has the smallest test fold, about 40 graphs and roughly 150 nodes. Math premise choice uses lemma names only, not their statements.
- The "corrupted statement" label means "edited", not "proven false". Synthetic equality is exact only on a bounded grid. I used my own tl1-style reasoning generator, not the tl1 files.
- The donor's text-based knowledge check is only a proxy. The core itself reads node vectors.
- The transplant gets one token per node and no RoPE. Whether that helps is exactly what the unrun comparison would show.
- CPU contention made even the embedding about 20 minutes. The surgeon needs roughly 1.5 to 2 hours more under this load, then about 1 to 1.5 hours of training runs.
- Wrong guesses that cost me time: a shallow model copy sharing layers, a Taylor-pass double backward, and the Qwen last hidden state being normed.

## Scaling note (estimate, not measured)
A GPU would let the full 14-layer core (about 30M parameters at width 128) train with many seeds. It would also allow more calibration items for a less noisy surgeon, a wider core, and a bigger donor. The size curve would then be well measured. At this scale I would not claim any gain from the transplant.

## Re-run (from sg1, one process at a time, Idle priority, free RAM above 4 GB)
1. `python build_wide.py`
2. `python embed_wide.py`
3. `python calib.py 3 10`
4. `python surgeon.py 3 10`. It is running now, with its log in surgeon_f3.log. The result lands in out/surgery_f3_E10.pt.
5. `python adapt.py 3 10`. This is done.
6. `python run_all.py sizes`, then `tune`, `main transplant,random,scramble,mlp 0,1,2 0,1,2,3`, `data ...`, and `final 1`.
7. `python analyze.py 3`, which writes out/results_f3.md.
8. Smoke test: use core_api.py with tp2/data/pooled.npy[:,1], the layer-10 vectors; check the index first.

Not run: step 6 onward and the e2e smoke test. The speed test (speedtest.py) is written but was killed before it finished.

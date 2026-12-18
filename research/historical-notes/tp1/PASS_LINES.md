# TP1 PASS LINES (written before any final run; Track A = frozen input encoder)
Data: 181 functions, 20 libraries (train 14 / held-out 6 from lp1/split.json). Also 5-fold library-held-out CV over all 20 (more power).
Metric: out-of-fold AUC per binary target (accuracy for return-type class), SE = bootstrap over libraries.
1. Probing: best layer of the frozen model beats hand features on held-out by > 2 SE on >= 2 targets (macro over usable targets reported too).
2. Random-weights control is clearly worse than the trained model at the same layer (else the "knowledge" is just the architecture).
3. Stripping: smallest part (layers + heads + MLP neurons) that keeps >= 95% of the unstripped probe quality; PASS only if body size <= 30% of the original body. Embedding table reported separately.
4. Transplant: small graph model over the call graph with the stripped encoder beats the same graph model with hand features on held-out by > 2 SE on >= 2 targets.
5. CPU cost: ms per function of stripped encoder reported next to the original.
Any line not measured is reported as NOT MEASURED, never as pass.

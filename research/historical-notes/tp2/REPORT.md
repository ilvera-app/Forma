# TP2: Track B transplant into our reasoning core (2026-11-27)
(Written by a helper agent; saved by the main session.)
## Summary
1. Core: 4 transformer blocks over a library's concept graph (call edges as attention bias), 3 refinement rounds, denoising hints; transplant = Qwen2.5-Coder-0.5B layers 10-13 cut to width 128 (PCA), 4 of 14 heads, 512 of 4,864 MLP units, no embeddings / LM head / text.
2. Held out by library (5-fold CV, 181 functions): transplant mean AUC 0.750 vs random 0.714 (+0.037, SE 0.015) BUT scrambled transplant weights 0.746 = same: the gain comes from the weight SCALE at the start, not from the knowledge in them. Pass line A FAILS.
3. Refinement rounds give no gain at this size (+0.0004); denoising hints no gain.
4. Data curve: transplant at 50% data = random at 100% (but scramble too).
5. Limits: tiny data (181 functions), lossy cut to width 128, rotary positions dropped, hyper-parameters tuned once.
Files: tp2/ (core.py, surgery.py, train.py, run_exp.py, analyze.py, out/analysis_cv.txt).

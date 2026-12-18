# M10: one model over the WHOLE project at all zoom levels, diffusion rounds (2026-11-24 day)
(Written by a helper agent; saved by the main session. Main session read out/summary_d128best.txt: matches.
MAIN-SESSION CAVEAT: the checker here is SIMULATED = "equals the recorded true graph". That tells the loop which proposal is right, so recovery numbers measure the model's proposals under PERFECT verification, not an end-to-end build. The structural result (rounds vs size, parallel vs sequential) is meaningful; the absolute recovery % is optimistic.)

## Summary
1. One graph model over a whole project; each concept blurry / medium / sharp; trained by ZOOM DENOISING (blur whole subtrees, restore coarse to fine).
2. ROUNDS STAY FLAT WITH SIZE: median rounds 5 (57 concepts) -> 6 (284) -> 7 (1,129 concepts); recovery on repo-like graphs ~90% cuts / 85-88% leaves at every size (pass line B2 PASS).
3. Parallel rounds = sequential quality (cut 60.9 vs 60.3) with ~32x fewer model calls on projects >= 80 concepts.
4. Cost per round grows with size (quadratic attention): 0.03 s at 57 concepts, 1.7 s at 1,129.
5. SHARPEN (statements for blurry concepts) top-1 98.7%; turning it off costs 2.5 cut points.
6. FAILS: on deep single programs (not repo-like) recovery only ~40% cut / 32% leaf (B1 FAIL): one missed top cut loses the whole tree; extra tries lift it to ~74% but rounds rise 5 -> 12.
7. d=128 = d=64 (+0.4): size not the limit (A1, B8 FAIL).
8. Real code: ~97% of real concepts have no cut yet; a short fine-tune with real data lifts SHARPEN F1 on real held-out 0.60 -> 0.70.
9. Unions of projects are independent parts (a size stress test, not real call structure).

## Files (model/m10/)
PASS_LINES.md, feats10.py, net10.py, model10.py, train10.py, eval10.py, diff10.py, run10.py, summ10.py, runs/, out/ (summary_d128best.txt).

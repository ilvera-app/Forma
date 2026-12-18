# G2: fixing the data so the model scales (2026-11-25 night)
(Written by a helper agent; saved by the main session.)

## Summary
1. Held-out loss stuck near a floor of ~1.44 for every model size and data mix (best 1.448; line < 1.40 FAIL).
2. Factory (made-up) data is far worse than real data: 13k real items beat 13k factory items by 0.68 loss. Matching size or shape helps little.
3. Loss falls with data only at high compute (10k steps); flat at 2.5k.
4. Call tokens work in the PyTorch model (call accuracy 52%), but false calls 4.5% (line 2%: FAIL); loop +4 (noise).
5. Whole-project no-pool: 131 vs old net 130: no gain from the new nets; distillation pairs no gain.
6. WRONG 0 in all 9 loop runs.
7. GPU: NO-GO on this data. The lever is MORE REAL VERIFIED DATA (real tables + a checked program), not more made-up data or a bigger model.
8. Next (proposal): pseudo-label the 10,540 real concepts from data_night with the best no-pool search, keep only checker-accepted programs, then train long on real + pseudo-labels (expert iteration).
Files: gpu2/ (PASS_LINES.md, factory/, lib/, loop2/, data/, runs/).

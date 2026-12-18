# G1: GPU-ready model + CPU scaling study (2026-11-24/25 night)
(Written by a helper agent; saved by the main session. Main session read out/A1_parity.txt (logit diff 2.3e-5) and runs/ev_*.sum.json (sampling-loop 50.0 / 55.0 / 55.0 / 56.2 for m1-m4 on the factory mix; 64.4 for real-only m4).)

## Summary
1. Decoder ported to PyTorch (cpu/cuda by flag); matches numpy (logits 2.3e-5, score 63.3 vs 62.9); training 10x faster.
2. Data factory: 458k checked items (target 500k: FAIL; 29% duplicates); 0 wrong labels, 0.4% ambiguous, no held-out overlap.
3. SCALING: loss falls with MODEL size (1.85 -> 1.64) but is FLAT with DATA size on the factory mix.
4. The factory mix is WORSE than real data alone (loss 1.64 vs 1.44; loop right 64-93 vs 103-109 of 186). Its programs are bigger and differently shaped than real ones.
5. CONCLUSION: a bigger GPU run on this data will NOT close the gap. The levers are data realism, `call` tokens and distillation from hand-pool rescues; all fixable on CPU first.
6. GPU estimate once data is fixed (proposal): ~5.5M params, ~15M items seen, about 1-5 GPU-hours.
7. One command smoke test works: bash gpu/run_gpu.sh smoke.
Files: gpu/ (README.md, PASS_LINES.md, lib/, factory/, loop/, data/, runs/).

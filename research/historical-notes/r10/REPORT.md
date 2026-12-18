# R10: restart on big sets (2026-11-25)
(Written by a helper agent; saved by the main session; main session had counted the layer pair itself: 519 vs 524.)
## Summary
1. Restart gains a little on every set (+5 layer 562 roots, +6 long30 420, +2 long100 200) and never loses a root, but does NOT beat 2x noise (noise ~3). Not made default.
2. WRONG 0 in all 7 runs.
3. Current best learned-only numbers (baseline arm): layer 92.3% (519/562), long30 91.7% (385/420), long100 96.0% (2 projects only).
4. Restart costs 1.5-2.8x time.
Files: r10/ (PASS_LINES.md, summ.py, loopc/out/*.jsonl).

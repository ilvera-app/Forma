# KI1: how to bring a code model's knowledge into our architecture (2026-11-27)
(Written by a helper agent; saved by the main session.)
## Summary
1. Research: methods that KEEP knowledge mostly keep the donor FROZEN and connect through a small learned bridge (Flamingo 2204.14198, BLIP-2 Q-Former 2301.12597, Frozen Pretrained Transformer 2103.05247, model stitching 2106.07682). Heavy CUTTING (SliceGPT, Sheared-LLaMA, Minitron) needs long recovery training on huge data; safe cuts are ~25%; tp2 cut ~85%: that is why knowledge was lost.
2. Prototype: frozen whole Qwen layer 10 (no cutting) + 196k trained bridge weights over our concept graph: 0.742 vs scrambled 0.725 vs no blocks 0.721 (1 seed: a hint, NOT proof).
3. Best designs: (1) frozen donor blocks inside our core; (2) cross-attention bridge into several frozen donor layers (Q-Former style); (3) whole-layer pruning + tiny LoRA recovered with our proof/gate signal.
4. Needed for a real answer: 5-fold library CV, 3+ seeds, donor beats scrambled by > 2 SE; the PC was CPU-starved.
Files: ki1/ (bridge.py, ev.py, out/).

## DECISIVE TEST (main session ran it: 5-fold library CV x 3 seeds, frozen whole layer 10 + bridge)
donor 0.732, scrambled 0.745, no blocks 0.744; donor - scrambled = -0.013 (SE 0.011, n=15). The frozen donor layer gives NO gain over scrambled weights or over no blocks on these targets. The earlier +0.017 was a 1-seed fluke.

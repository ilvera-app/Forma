# Putting one project into the model (research, 2026-11-28; saved by main from the helper's text)
Abstracts + result tables read, no code run.

## Proven
- Per-repo LoRA, our size: Code2LoRA/RepoPeftBench (2606.06492) Qwen2.5-Coder-1.5B, 604 repos, in-repo completion EM: frozen 46.8, RAG 42.1, shared LoRA 50.4, per-repo LoRA 64.0, Code2LoRA 66.2. ~0.1 GPU-h/repo; worse than frozen on 10.5% of repos (small ones).
- Tencent FSE 2025 (2505.15179) Qwen2.5-Coder-0.5B: base 21.09, fine-tune 40.82, RAG 52.52; avg 6 models FT 44.20 / RAG 53.76 / both 57.43.
- Company repos 8B (2602.05780): fine-tune beat RAG everywhere.
- Test-time training: ARC 1B 5% -> 29% (2411.07279); nearest-neighbour TTT GitHub code 1.95 -> 0.51 bits/byte (2305.18466).
- How you train matters: raw-text FT can hurt; rewordings help (EntiGraph 2409.07431, Ovadia 2312.05934); knowledge modules (2503.08727); Cartridges (2506.06266) forget less than LoRA.
- Limits: code knowledge editing (2407.06249) via examples 3.2 -> 29.4 but unrelated code 67.1 -> 37.3; FT on new facts raises made-up answers (2405.05904); ~2 bits/param (2404.05405) = weights never an exact copy; LoRA learns less, forgets less (2405.09673).
- Memory layers (2412.09764): code flat. Titans (2501.00663): no code results. Not usable.
- Bug finding by surprise (Ray et al. 1506.01159): buggy lines more surprising to a project-local model; as good as PMD/FindBugs.

## Weak
Only completion is measured; nobody tested bug finding or translation with a per-repo adapter. Exact project memory = memory + checker, never weights.

## Proposed experiment PL1 (untested)
Per-library LoRA (rank 16, q/k/v/o, 2 epochs) on frozen Qwen2.5-Coder-0.5B for 4 bm1 T4 test repos (entities 13, radix3 10, polished 9, ip-address 6 = 38 items). Leak guard: drop files that define/name test functions, dist/, docs copies; string-search for original bodies. Arms: no adapter / own-repo / wrong-repo same size / FRESH set per adapter (forgetting).
Pass: L0 reproduce gc3; L1 own-repo lowers held-out loss more than wrong-repo; L2 right-fix score up >2 SE vs both; L3 accuracy ± SE (base ~0.86, tie = "no gain"); L4 FRESH not below 0.912 - 2 SE; L5 look at 10 items. ~6-8 h CPU (guess). peft not installed (pip, free).

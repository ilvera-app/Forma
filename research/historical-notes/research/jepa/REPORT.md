# JEPA research: does "predict the meaning, not the words" help? (2026-11-28; saved by main from the helper's text)
Research only, no code run. Numbers are the papers' own.

## Short answer
- Features (images/video): proven. LeJEPA (2511.08544) ImageNet linear probe 79%, one knob.
- Planning: small robot worlds, short horizons, goal pictures, n=10. V-JEPA 2-AC (2506.09985) pick-place cup 80 / box 65 vs Octo 15/10, but needs picture sub-goals; follow-up (2604.03208): flat planning from one goal picture 0%, 2-level 70%. LeWorldModel (2603.19312) 15M params, plans <1 s, short horizons only.
- Text/code/math: a JEPA term ADDED to next-word training helps a bit (LLM-JEPA 2509.14252, 5 seeds): NL->regex Llama-1B 57.3 -> 71.5, GSM8K 32.4 -> 36.4, Spider 47.5 -> 50.6; Qwen3-1.7B GSM8K 44.3 -> 45.0; 2x compute; without word loss -> empty outputs (helper, not replacement).
- Code edits: two tiny JEPA attempts, no gain (CodeWM collapses; CodeLeWM edit-aware = no-edit). The code world model that works (Meta CWM 2510.02387, SWE-bench Verified 53.9/65.8) predicts states AS TOKENS.
- Closest real win: meaning-space retrieval as a GUESS, checked by Lean: LeanDojo ReProver (2306.15626) R@10 38.4 vs BM25 17.2, reproduced.

## Hype
- Latent thinking beats word reasoning: Coconut (2412.06769) GSM8K 34.1 vs CoT 42.9; critique 2512.21711 (shortcuts). JEPA-Reasoner (2512.19171) 51.9 vs 20.8: one run, weak baseline, inconsistent numbers.
- Large Concept Model (2412.08821): authors say code/math fragile in concept space.
- Diffusion code models: faster, not smarter.
- Fit for us: one-character bugs barely move embeddings; JEPA = cheap guess ranker, checker decides (MODEL.md 30).

## Proposed experiment JEPA-1 (untested): bm1 T5 Lean lemma choice
Data: knowledge/mathlib/out/theorems.jsonl (33,700 theorems), ~8k (goal, used lemma) pairs from modules NOT in T5 dev/test. Frozen Qwen2.5-Coder-0.5B states (3-5 h CPU).
Arms on 129 test items: A name overlap 0.147; B raw cosine; C WORDS = Qwen likelihood of candidate given goal; D MEANING = small MLP predicts lemma embedding (+SIGReg); D2 = D on shuffled pairs; E = Lean checks top 3 of best arm.
Pass: P1 D > max(A,B,C) + 2 paired SE; P2 D > D2 by 2 SE; P3 E check@3 >= 0.35. Dev only for knobs; test once; look at 5 items. ~1 day CPU.

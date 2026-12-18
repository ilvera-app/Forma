# TP1: Track A input encoder (code + language) (2026-11-27)
(Written by a helper agent; saved by the main session.)
## Summary
1. CODE: frozen Qwen2.5-Coder-0.5B layer 6 beats hand features (macro AUC 0.719 vs 0.643; random weights 0.501), > 2 SE on 5 of 16 targets; worse than hand on in_bug and sk_prove_ok.
2. LANGUAGE: request class (keep/fix/perf/api) on unseen wording 0.84-0.91 (random 0.3-0.6) but about equal to bag-of-words; README/fact -> function above word overlap (0.5 vs 0.41; 0.45 vs 0.26); request -> function LOSES to name matching (0.3-0.4 vs 0.85).
3. STRIPPED encoder: first 8 blocks, half the MLP neurons = 18.7% of the body; 99% of the code probe quality, 93% on behaviour text; 4.8x faster.
4. encoder.py exports pooled vectors AND full per-token hidden states with positions (tokens_code / tokens_text) for the token-level bridge (ar2).
5. Limits: pooled probes only; 181 functions; templated requests, not real user language.
Files: tp1/ (encoder.py, data/stripped_code.pt, out/*.json).

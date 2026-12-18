# RESEARCH NOTE 3: words -> wish (2026-11-23, overnight helper)

Caveats from the helper: 6 searches, search summaries only. (U) = unverified.

## 1. Natural language to spec / tests / contracts
- TiCoder (Lahiri et al. 2022) https://arxiv.org/abs/2208.05950 : Codex MBPP pass@1 48.4% -> 70.5% after 1 simulated test query, 85.5% after up to 5. Follow-up (Fakhoury 2024) https://arxiv.org/abs/2404.10100 : about +46% average absolute within 5 interactions; user study 15 programmers. For us: the yes/no concrete-case question = our step (d), same as intent.ts.
- nl2spec (Cosler et al., CAV 2023) https://arxiv.org/abs/2303.04864 ; SYNTHTL (FMCAD 2024): translate by small checkable sub-pieces, show each back (supports step (c)). No numbers (U).
- nl2postcond (Endres et al. 2023) https://arxiv.org/pdf/2310.01831 : correctness + completeness metrics for comment -> postcondition; flagged 64 real Defects4J bugs. For us: two-sided "wrong wish" metric (accepts the true program, rejects mutants).
- Lahiri, FMCAD 2024 https://arxiv.org/abs/2406.09757 : scoring a spec against known right/wrong programs agrees with human labels (U); warning: checking a spec against intent has no algorithmic guarantee (same limit as ours, BN1).

## 2. Wrongness and ambiguity
- ClarifyGPT (Mu et al. 2023) https://arxiv.org/abs/2310.10996 : sample programs, run on inputs, outputs disagree -> ambiguous -> ask; GPT-4/ChatGPT 62.43% -> 69.60% across 5 benchmarks. = our step (a).
- ClarifyCoder (2025) https://arxiv.org/abs/2504.16331 ; ClarifyCodeBench (ID looks odd, U): trained "ask or build" decision.

## 3. Small non-chat readers
- PICARD (2021) https://arxiv.org/abs/2109.05093 , T5QL (2022) https://arxiv.org/abs/2209.10254 : grammar-constrained decoding; T5-Base + PICARD beat T5-Large without; may prune all beams = visible "can't". The n-best list IS the set of readings.
- Synchromesh (ICLR 2022), BenchCLAMP (U).
- Gap (U): no work found on semantic parsing into a wish format like ours (example tables + call traces).

## 4. How many questions people accept
- "Curiosity by Design" (2025) https://arxiv.org/abs/2507.21285 (U on numbers); product-search study 11-21 questions (not code). TiCoder gains within 1-5. A budget of 3-5 = proposal only.

## Proposed CPU tests (toy; template descriptions made from program trees, no hand-writing)
1. Wrong-wish rate of a small grammar-constrained reader; two-sided check (accept true program, reject mutants). Pass: 0 wishes rejecting the true program on clear descriptions; >= 95% mutants rejected; failures visible.
2. Ambiguity detection by disagreement of top-k readings (k=8) vs top-1 confidence baseline. Pass: >= 95% ambiguous flagged, <= 5% clear flagged, beats baseline by >= 10 points.
3. Questions to recover the true wish with our order (a)-(d). Pass: true intent kept 100%, <= 5 questions average, 95th percentile <= 8, >= 30% fewer than random.
Honest: these test the reader on toy descriptions only, not real English.

time: 2026-11-23T01:03:23.942Z
source: agent-ab20fcd5b5f580885.jsonl
(helper output, saved verbatim; not owner text)

NOTE: I read VISION.md and RESEARCH_NOTE2.md. I did NOT read COMBINED_ARCHITECTURE.md (time). Only 6 searches; all numbers below are from search summaries, not full papers. I mark (U) where unverified.

## Findings

**1. NL to spec / tests / contracts**
- TiCoder, "Interactive Code Generation via Test-Driven User-Intent Formalization", Lahiri et al., 2022. https://arxiv.org/abs/2208.05950
  - Result: Codex on MBPP pass@1 went from 48.4% to 70.5% after 1 simulated query, and 85.5% after up to 5.
  - Follow-up (Fakhoury 2024, TSE/ICSE-25, https://arxiv.org/abs/2404.10100): +45.97% average absolute pass@1 within 5 interactions. The TSE version says 45.73% (U which is final). User study had 15 programmers.
  - For us: the question is a concrete test ("for this input, is the output X?"). This is our step (d), and it matches intent.ts. The answer is yes/no, so it is cheap to give. Candidate readings are pruned by the answers.
- nl2spec, Cosler et al., CAV 2023. https://arxiv.org/abs/2303.04864 ; SYNTHTL (FMCAD 2024) https://cs.stanford.edu/people/trippel/pubs/mendoza_FMCAD24.pdf
  - Result: English to LTL. It splits the sentence into small sub-translations that the user can check and fix. SYNTHTL adds model checkers to catch ambiguity and errors. No numbers seen (U).
  - For us: translate by small pieces, show each piece back. This supports (c) "show the choice".
- nl2postcond, Endres et al., 2023. https://arxiv.org/pdf/2310.01831
  - Result: defines correctness and completeness metrics for NL comment to postcondition. The generated postconditions flagged 64 real Defects4J bugs.
  - For us: gives a ready measure of "wrong wish" (accepts a wrong program / rejects a right one). Use the same two-sided metric.
- Lahiri, "Evaluating LLM-driven User-Intent Formalization for Verification-Aware Languages", FMCAD 2024. https://arxiv.org/abs/2406.09757
  - Result: symbolic tests of a spec against known right and wrong programs, and the metric agrees closely with human labels (no number seen, U). Dataset MBPP-DFY.
  - Warning from the paper: checking a spec against intent has no algorithmic guarantee. This is the same limit we have.
  - For us: we can score a wish by whether it accepts the true program and rejects mutants.

**2. Measuring wrongness and detecting ambiguity**
- ClarifyGPT, Mu et al., 2023. https://arxiv.org/abs/2310.10996
  - Method: sample several programs, run them on generated inputs, and call the requirement ambiguous if the outputs disagree. Then ask questions. Answers came from a simulated user.
  - Result: GPT-4 and ChatGPT average across 5 benchmarks went from 62.43% to 69.60%.
  - For us: this is exactly our step (a). Disagreement among the readings = ambiguous. Agreement = nothing to ask. The detector can be run with non-LLM readers (see test 2).
- ClarifyCoder, 2025. https://arxiv.org/abs/2504.16331 ; ClarifyCodeBench https://arxiv.org/pdf/2607.00711 (ID looks odd, U).
  - Fine-tunes a code model to ask questions without a multi-step pipeline. No numbers seen (U).
  - For us: a trained "ask or build" decision. We could train that on our own generated ambiguity.
- RESEARCH_NOTE2 already has Socrates, ExPairT, distinguishing inputs. Not repeated.

**3. Small models / non-chat parsers**
- PICARD (2021, https://arxiv.org/abs/2109.05093) and T5QL (2022, https://arxiv.org/abs/2209.10254): grammar-constrained decoding.
  - Result: T5-Base with PICARD beat T5-Large without it. T5QL uses a CFG plus a separate re-ranker. PICARD can prune all beams, so it may give no answer (a visible "can't", which suits us).
  - For us: our output is a wish in a small closed format, so a small encoder-decoder with a grammar is realistic. Candidate generator + ranker maps onto (b)/(c): the n-best list IS the set of readings.
- Synchromesh (Poesia et al., ICLR 2022): Constrained Semantic Decoding plus example selection. Sources disagree on availability (U). 
- BenchCLAMP: fine-tuned encoder-decoders with constrained output come close to or beat the best methods on all its parsing sets (U, numbers not seen).
- Gap (U): I found no source on semantic parsing for the whole "example tables + outside-call traces" wish format. This is probably open.

**4. How many questions people accept**
- "Curiosity by Design" (2025). https://arxiv.org/abs/2507.21285 : coding assistant that asks first. Users preferred its final answer "in the vast majority of cases". Number of questions not found (U).
- Zou, Kanoulas, Liu 2020 (product search, not code). https://arxiv.org/abs/2008.00279 : users answer 11-21 questions on average, and then stop. Not code, so weak evidence.
- TiCoder's gains come within 1-5 queries. That is the only code-side evidence for a small budget.
- No solid code study found. A budget of 3 to 5 is a proposal only.

## 3 best CPU tests (toy world, nothing hand-written)

Setup for all: take programs from the toy generator and make descriptions with a template or grammar made from the program tree (not hand-written per task). Add controlled ambiguity: drop one part of the description (a boundary, an order, a default), or give two programs the same words. Ground truth = the program that was used.

1. **Wrong-wish rate of a small reader.**
   - Design: train a small seq2seq with grammar-constrained output (PICARD-style) on (description, wish-as-table-plus-properties) pairs. Test on new programs, deeper than training. Score each output wish with the nl2postcond two-sided check: it accepts the true program and rejects all mutants.
   - Pass line: on unambiguous descriptions, 0 wish that rejects the true program on 1,000 tasks, and at least 95% of mutants rejected. Failures must be visible "can't" (no beam), not silent. Report the rate on held-out depth.

2. **Ambiguity detection by disagreement.**
   - Design: sample the top-k wishes from the reader (k=8). Declare "ambiguous" if the wishes disagree on any input in the 256-cell table. Use 50% truly ambiguous descriptions (dropped part) and 50% clear ones.
   - Pass line: at least 95% of ambiguous ones flagged, at most 5% of clear ones flagged. Compare against a baseline that uses the reader's top-1 confidence. It must beat the baseline by 10 points or more.

3. **Questions needed to recover the true wish.**
   - Design: on the ambiguous set, run our order (a) agree, (b) build for all, (c) top reading, (d) ask a concrete case chosen where the remaining readings differ most (intent.ts, with TiCoder-style yes/no answers from the true program). Compare with random cases.
   - Pass line: true intent kept in 100% of tasks (same as intent.ts), average 5 questions or fewer, 95th percentile 8 or fewer, and at least 30% fewer than random questions. Also count how often (a)/(b) resolve the task with zero questions.

All three can run on CPU. They test only the reader on toy descriptions. They do not show it works on real English.

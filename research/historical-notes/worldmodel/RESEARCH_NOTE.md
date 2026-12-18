# Does a "non-text knowledge, moves-only output" model exist? (research note, 2026-11-22)

Scope: 12 web searches. This is a first pass, NOT a systematic literature survey. Things I did not search (and should before claiming anything is new): neuro-symbolic provers (AlphaProof-style), program-repair with structured edits, graph/AST encoders for code, hierarchical/byte-level transformers, retrieval over code graphs.

## Short answer

The PIECES exist, each shown by someone at some scale. I did not find the COMBINATION: a model whose only output is kernel-checked moves on a project-sized object with zoom levels, reading wishes and knowledge as non-text vectors plus exact records, with several languages into one core and syntax last. So the combination is research-paper-level work, built from known parts. Each part should be tested on our own task.

## Piece by piece (all paraphrased; one source each)

| Idea you described | What exists | Evidence | Gap for us |
|---|---|---|---|
| Prompt and knowledge as vectors, not words | Large Concept Models (Meta, 2024): predict the next sentence-vector in a language-independent space (1.6B parameter study) | https://arxiv.org/abs/2412.08821 | Concept = one sentence; output decoded to text |
| Knowledge as one vector instead of text | xRAG (NeurIPS 2024): a retrieved document enters the model as ONE token through a small trained bridge; retriever and model stay frozen; 175 tokens to 1, gain close to uncompressed (16.6% vs 19.4%, Mistral-7B) | https://arxiv.org/abs/2405.13792 | Lossy: fine for "what is this about", unproven for exact facts |
| Thinking in vectors | Coconut (Meta, 2024/25): reasoning steps stay as continuous vectors; they can hold several alternatives at once; better than word chains on search-heavy logic, with fewer thinking tokens | https://arxiv.org/abs/2412.06769 | Small logic tasks only |
| Predict in representation space | JEPA family; VL-JEPA reports better results with 50% fewer trainable parameters than token training in a controlled vision-language comparison | https://arxiv.org/pdf/2512.10942v2 | Vision-language, not code |
| Blurred and sharp levels (zoom) | RAPTOR (ICLR 2024): tree of summaries at several levels; retrieval picks the level; +20 points on a hard QA set with GPT-4 | https://arxiv.org/abs/2401.18059 | Summaries are text, over documents, not over a checked object |
| Facts in a store, skills in the compute | Memory Layers at Scale (Meta, 2024): trainable key-value memory added without more compute; gains largest on factual tasks; up to 128B memory parameters; beats dense models with over 2x compute | https://arxiv.org/abs/2412.09764 | Memory is inside the weights: not editable, not checkable |
| One shared core for many languages | IRCoder (ACL 2024): continued training on compiler IR paired with source gives consistent gains across code tasks and robustness | https://arxiv.org/abs/2403.03894 | LLVM IR is low level and still text; no proofs |
| Editing a tree, with execution feedback | Diffusion on Syntax Trees (ICLR 2025): edits syntax trees, stays valid, combines with search and sees program output | https://arxiv.org/abs/2405.20519 | Graphics programs; syntax validity only |
| Only legal moves | Type-Constrained Code Generation (ICLR 2025): only well-typed continuations allowed; 94% of compile errors in their tests were type failures; works for TypeScript | https://arxiv.org/abs/2504.09246 | Constrains text tokens; no behaviour guarantee |
| Propose, check, keep | AlphaEvolve (DeepMind, 2025): models propose code changes, automated evaluators verify and score, evolutionary loop | https://deepmind.google/discover/blog/alphaevolve-a-gemini-powered-coding-agent-for-designing-advanced-algorithms/ | Evaluators are tests and metrics, not a kernel |
| One language, narrow domain, small model | TinyStories (2023): models under 10M parameters, even one block, speak coherent English on a restricted corpus. Later work (2025) finds that simple wording is not the cause | https://arxiv.org/abs/2305.07759 ; https://arxiv.org/html/2510.13915v1 | Evidence is for story text, not for technical wishes |

## The baseline we must beat (and your size worry, measured by others)

- RepoMod-Bench (2026): coding agents pass 91.3% of projects under 10K lines and 15.3% above 50K lines. A collapse with size. https://arxiv.org/html/2602.22518
- RepoTransBench: whole-repo translation; best method 32.8% success; dynamic to static languages below 10%. https://arxiv.org/abs/2412.17744

These are the benchmarks for our "rewrite a repo with identical behaviour" test. They also show your size concern is the main open problem in the field.

## What this means for the design (PROPOSAL)

1. Two levels of knowledge, not one. A vector says what a thing is about and finds it. An exact record (typed fields, source) holds the facts that must be exact (a port number, an API name, a limit). xRAG shows vectors are good for the first; nothing shows they are good for the second.
2. The prompt can enter as vectors (concept encoder plus a small trained bridge), as in LCM and xRAG. Test it against reading tokens on our wish-to-moves task.
3. Zoom levels are a tree of vectors over the object, like RAPTOR but over a checked object, not over text.
4. One language for the wish text (English, technical) makes the reader small. The TinyStories result supports small models on narrow text, with the caution above.
5. The kernel, legality machine and judges stay as they are. That is the part nobody combined with the rest.

## Experiments, smallest first (each can fail)

| # | Question | Baseline | Size |
|---|---|---|---|
| E1 | Do prompt vectors plus a trained bridge match reading tokens on wish to moves? | token reader | 5-20M, one GPU |
| E2 | Does a tree of zoom vectors keep accuracy flat from 8 to 10,000 moves? | whole view | CPU possible now |
| E3 | Vectors for lookup + exact records for facts: do exact facts survive? | vector only | small |
| E4 | Does a second language need a third of the data after the first? | from scratch | 20-50M |
| E5 | Does propose-check-keep replace the hand-written teacher? | teacher data | small |
| E6 | Repo rewrite on a RepoTransBench / RepoMod-Bench style set | published agent numbers | later, needs core growth |

# Step 1: catalogue of open-weights models by role (2026-12-07)
READ this session: Hugging Face API records (size, licence) for 33 repos; model pages of Salesforce/codet5p-110m-embedding and microsoft/unixcoder-base; one web search on small Lean provers. Everything else is from memory and marked (memory). CPU speed: MEASURED only where I say so; others are ESTIMATE.
Rule I kept: no model that needs trust_remote_code (custom code from the model repo) was run. That left out codet5p-110m-embedding, jina-v2-code, CodeRankEmbed (they would be fine to test later after reading their code).

| Role | Model | Size (weights) | Licence | CPU note | Role in our design | Cheapest test |
|---|---|---|---|---|---|---|
| (a) code embedding | microsoft/unixcoder-base | 125M, 0.50 GB | apache-2.0 | MEASURED ~2.5 funcs/s at 512 tokens (busy PC, Idle priority) | memory/retrieval, same-meaning | T1 (done) |
| | microsoft/graphcodebert-base | 125M, 0.50 GB | no licence tag (MIT in paper repo, memory) | like UniXcoder | retrieval, data-flow aware pretrain | T1 (done if time) |
| | microsoft/codebert-base | 125M, 0.50 GB | no tag | like UniXcoder | CodeXGLUE base for bug/clone heads | not run (older than the two above) |
| | Salesforce/codet5p-110m-embedding | 110M, 0.44 GB | bsd-3, research-only note on card, needs trust_remote_code | ~UniXcoder | retrieval, 256-dim | not run (remote code) |
| | jinaai/jina-embeddings-v2-base-code | 161M, 0.64 GB | apache-2.0, remote code | ~UniXcoder | retrieval, 8k context | not run (remote code) |
| | nomic-ai/CodeRankEmbed | 137M, 0.55 GB | mit, remote code | ~UniXcoder | query-to-code retrieval | not run |
| | Qwen/Qwen3-Embedding-0.6B | 596M, 1.19 GB | apache-2.0 | MEASURED see T1 log | retrieval, text and code | T1 |
| | Qwen/Qwen3-Embedding-4B | 4.0B, 8.0 GB | apache-2.0 | too slow, over RAM line in fp32 | retrieval | skipped (size) |
| | BAAI/bge-code-v1 | 1.54B, 6.2 GB | apache-2.0 | over 4 GB RAM in fp32 | code retrieval | skipped (size) |
| | jinaai/jina-code-embeddings-0.5b / 1.5b | 0.49B / 1.54B | cc-by-nc-4.0 (NOT free for commercial) | | | skipped (licence) |
| | nomic-embed-code | 7.07B, 28 GB | apache-2.0 | impossible here | | skipped |
| (b) small code LLM | Qwen2.5-Coder-0.5B | 494M, 0.99 GB | apache-2.0 | MEASURED slow on busy PC (see log) | guess/propose; naturalness; mid-layer embedding | T2/T3 (done) |
| | Qwen2.5-Coder-1.5B | 1.54B, 3.1 GB (bf16) | apache-2.0 | ~3x slower than 0.5B (ESTIMATE); MODEL1 uses the gguf | guess/propose | MODEL1 |
| | Qwen2.5-Coder-7B | 7.6B, 15 GB | apache-2.0 | too big for download line | | skipped |
| | deepseek-coder-1.3b-base | 1.3B, 2.7 GB | "other" (DeepSeek licence) | | guess | not run |
| | bigcode/starcoder2-3b | 3.0B, 12 GB | bigcode-openrail-m | too big | | skipped |
| | google/codegemma-2b | 2.5B, 5 GB | gemma licence | | | skipped |
| | HuggingFaceTB/SmolLM2-360M | 362M, 0.72 GB | apache-2.0 | | general tiny LM, explainer, second naturalness opinion | downloaded, not run (time) |
| | microsoft/Phi-3.5-mini | 3.8B, 7.6 GB | mit | too big | | skipped |
| (c) execution-aware | facebook/cwm | 32.6B, 65 GB | fair-noncommercial research | impossible on this PC; no small variant exists in the HF listing | would be the ideal "trace-aware" model | none possible |
| (d) Lean / proofs | AI-MO/Kimina-Prover-Distill-1.7B (and Preview-Distill-1.5B) | 2.0B, 4.1 GB | apache-2.0 | long reasoning outputs: very slow on CPU (ESTIMATE) | proof tactic/whole-proof guess | not run: needs Lean statements and long generation; jepa1 already shows guess top-3 + Lean check lifts 0.15 to 0.65 with plain Qwen |
| | kaiyuy/leandojo-lean4-tacgen-byt5-small (ReProver tactic generator) | 300M, 1.2 GB | mit | feasible | tactic guess for Lean 4 (older Lean version risk) | not run |
| | kaiyuy/leandojo-lean4-retriever-byt5-small | 218M, 0.87 GB | mit | feasible | premise retrieval | not run |
| | DeepSeek-Prover-V2-7B / Goedel-Prover-V2-8B | 6.9B / 8.2B, 14-16 GB | other / apache | too big | | skipped |
| (e) bug / quality classifiers | mrm8488/codebert-base-finetuned-detect-insecure-code | 125M, 0.5 GB | no tag | feasible | vulnerability flag (C code, not our JS) | not run: wrong language |
| | microsoft/codereviewer | 223M(?), 0.9 GB | apache-2.0 | | review comment / refactor-needed signal | not run |
| (f) system 1 trees/MLPs | scikit-learn gradient boosting / small MLP | KB | BSD | milliseconds | decision, "will the engine solve this", question choice | T4 (done) |
| (g) speech etc | not needed | | | | | |

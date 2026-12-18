time: 2026-12-08T01:14:14.580Z
source: agent-adf67dd89cb1f7307.jsonl
(helper output, saved verbatim; not owner text)

MODEL2 finished. The full report is in fork_az/guided/model2/REPORT.md. The model catalogue is CATALOGUE.md and the pass lines are PASS_LINES.md, all in the same folder. Raw outputs are t1_all.txt, t2_out.txt, t3_out.txt, t_rul_out.txt, t3b_out.txt and t4_out.txt.

**What I read:** Hugging Face records (size, licence) for 33 models, the UniXcoder and CodeT5+ model pages, one web search on small Lean provers, and your listed reports.

**Setup:**
- CPU only, Idle priority, at most 2 processes. The PC was busy with other jobs, so my speeds are slow numbers.
- I skipped models that need `trust_remote_code` (CodeT5+ embedding, jina-v2-code, CodeRankEmbed). I skipped bge-code, Qwen3-Embedding-4B and jina-code-embeddings (too big, or non-commercial licence). CWM only exists as a 32B model, so it is unusable here.
- Downloads were 2.8 GB. GraphCodeBERT and SmolLM2 were never run and I deleted them. About 1.6 GB (UniXcoder, Qwen3) stays in hf/.
- `llama_cpp` from MODEL1's lib crashed on this CPU (illegal instruction), so I used torch.

**Results per role:**

1. **Same-meaning retrieval (183 questions): this works.**
   - I reproduced the old numbers: raw behaviour 0.346, words 0.329. The random-vector control scored 0.007.
   - UniXcoder alone scored 0.453, and Qwen3-Embedding-0.6B scored 0.446 (mean pool) and 0.527 (last-token pool, its official way). All beat words, with 95% intervals above 0.
   - The strong simple baseline is raw behaviour fused with words, at 0.449. Adding an embedding on top beats it: UniXcoder +0.054 (0.020 to 0.092) and Qwen3 last-token +0.065 (0.035 to 0.097).
   - Caveats: 45 groups, and the pool is public code, so some memorising is possible. Last-token pooling was my second look after the mean-pool result, and a centred variant (0.544) is post hoc. The mean-pool arm was pre-declared and also passes.
   - Cost is about 1 s per function for UniXcoder and 4 s for Qwen3, paid once per function.

2. **Taste on the 454 refactor pairs: FAIL.**
   - "After is more natural" is the wrong direction: 40.9% [35.6, 46.8]. The likelihood mostly reflects length.
   - The best signal is a repo-held-out logistic regression on the Qwen2.5-Coder-0.5B layer-6 difference vector, at 59.7 to 60.2% [53.4, 65.9]. Its permuted-label control is 45 to 48%.
   - That misses my line (63%, lower bound above 55%, and +5 over 'shorter'). It is a lead, not a result.
   - UniXcoder differences gave 48%, which is nothing.
   - On my rulings (127 decisive), everything is length: 84 to 87%, no gain over 'shorter'.

3. **Bug judging: weights add nothing proven.**
   - "Longer = fix" scores 81 to 85%. Naturalness gets 55% on the eval half of 60 pairs and 59% on all 145.
   - The vector-difference logistic regression gets 64 to 66% on all 145 with repo-held-out CV (control at chance). I did not test it on the eval half alone.
   - Nothing beat "longer". My attempt to combine vector and length in one regression drowned the length feature, so that was a bad test; I did not redo it with stacking.
   - The permuted control in the length-based regression was 63%, so those length-based numbers are not clean.

4. **System-1 trees on the exact boolean arena: works in the toy world.**
   - Boosted trees on exact truth-table features predict "engine solves it (minimal size ≤ 8)" with AUC 0.951 on a held-out seed with no shared functions. The two-feature baseline gets 0.867 and the shuffled-label control 0.43.
   - The pass line was written after the first run, so this is exploratory. The gain over the baseline is +0.084, a near miss against my +0.10 line.
   - The frozen-LLM arm was not run, since MODEL1 covers LLM guessing. Real code was not tested.

**Use X for role Y:**
- **Memory and same-meaning retrieval:** Qwen3-Embedding-0.6B (last-token), fused with raw behaviour and words, plus UniXcoder as the cheap second. Medium confidence, about +0.07 MRR.
- **Taste and bug judging:** no model beats "shorter" or "longer". The Qwen vector differences at 60% (taste) and 65% (bugs) are weak leads only.
- **"Will the engine solve it":** small boosted trees. Medium confidence, toy world only.
- **Proof tactics, explainer, intent front end:** not run. The catalogue names Kimina-Prover 1.7B and ReProver byT5 as the next to try. jepa1 already showed plain Qwen top-3 plus a Lean check lifting 0.15 to 0.65.

**Next ideas:**
1. Put Qwen3-Embedding in the rebuild memory step and re-run the coverage test.
2. Try the Qwen layer-6 vector difference on more refactor pairs and the owner's own rulings.
3. Test the small Lean provers on the Lean T5 set.

**Drop this line if:** the retrieval gain vanishes on fresh libraries.

I did not touch e2e/, pv4/, night*/, the Lean kernel or Ilvera OS. None of my processes are left running. Disk C has 105 GB free.

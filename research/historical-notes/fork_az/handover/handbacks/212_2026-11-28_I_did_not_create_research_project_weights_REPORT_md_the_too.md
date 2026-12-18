time: 2026-11-28T09:59:45.875Z
source: agent-a87afbc8cd1bd30d6.jsonl
(helper output, saved verbatim; not owner text)

I did not create research/project_weights/REPORT.md: the tool refused to write it. The empty folder exists. Please save the text below as that file.

Short answer:
- **Works, measured:** a small per-repo LoRA on a code model this size beats the plain model on completion inside that same repo.
- **Not measured anywhere:** no paper tests bug finding or translation with a per-repo adapter, so we would be first.
- **Not exact:** weights never hold a project exactly. Exact truth stays in project memory plus our checker.

I read paper abstracts and HTML result tables and ran no code. Every number is copied from the paper's own text or tables.

# Putting one project into the model (research, 2026-11-28)

## 1. Proven, with numbers

**A. Per-repo adapter, measured at our model size.**
- Code2LoRA / RepoPeftBench (https://arxiv.org/abs/2606.06492). Qwen2.5-Coder-1.5B, 604 Python repos, completion exact match (EM) inside one repo:

| method | EM |
|---|---|
| frozen model | 46.8 |
| RAG with 3 snippets | 42.1 (worse than frozen) |
| one shared LoRA | 50.4 |
| **per-repo LoRA** (rank 16, 3 epochs) | **64.0** |
| Code2LoRA (a network writes the LoRA) | 66.2 |

  - Cost: about 0.1 GPU-hour per repo.
  - Per-repo LoRA was worse than the frozen model on 10.5% of repos (41 of 389), mostly repos with fewer than 50 training pairs.
- Tencent, FSE 2025 (https://arxiv.org/abs/2505.15179). 160k C++ files. **Qwen2.5-Coder-0.5B** completion EM: base 21.09, fine-tuned 40.82, RAG (BM25) 52.52.
  - Averaged over 6 models: fine-tune 44.20, RAG 53.76, both 57.43.
  - Fine-tuning the 0.5B took 3.5 h on 8xA100 over 401M tokens.
- Company repos, 8B models (https://arxiv.org/abs/2602.05780). Fine-tuning beat RAG in every category. Example edit distance (lower is better): base 9,834, RAG 9,560, fine-tuned 45.
- **Whether RAG or fine-tuning wins depends on the setup. Fine-tuning gives a gain in all three papers.**

**B. Test-time training (train a small adapter on the task while using it).**
- ARC (https://arxiv.org/abs/2411.07279): a 1B model goes from 5% to 29%; an 8B model reaches 53.0%, and 61.9% combined with program search. One LoRA per task, about 250 augmented examples.
- Nearest-neighbour test-time training (https://arxiv.org/abs/2305.18466): about 20-50 similar texts, 1 gradient step each. On GitHub code, GPT-2-Large goes from 1.95 to 0.51 bits/byte.

**C. How you train matters.**
- EntiGraph (https://arxiv.org/abs/2409.07431): Llama-3-8B, a 1.3M-token corpus rewritten into 455M synthetic tokens. Closed-book QA goes 39.49 to 56.22 (RAG 60.35, both 62.60). Training on the raw text alone made the model worse than base.
- Ovadia (https://arxiv.org/abs/2312.05934): plain fine-tuning learns new facts poorly; it works better when each fact appears in many rewordings.
- Knowledge modules (https://arxiv.org/abs/2503.08727): training the adapter to copy the model's answers when the document is in its prompt beats plain next-token training.
- Cartridges (https://arxiv.org/abs/2506.06266): a small trained memory per corpus matches putting the whole corpus in the prompt, with 38.6x less memory. LoRA forgets more than this memory does (MMLU 54.7 to 45.3, versus 54.3). It has no code tests.

**D. Limits.**
- Code knowledge editing (https://arxiv.org/abs/2407.06249, 7B models). Fine-tuning on the doc text of a changed API: 3.2 to 3.6, no real gain. Fine-tuning on example programs that use it: 3.2 to 29.4, but unrelated code checks drop 67.1 to 37.3.
- Fine-tuning on new facts raises made-up answers (https://arxiv.org/abs/2405.05904).
- About 2 bits of knowledge per parameter (https://arxiv.org/abs/2404.05405). So weights are never an exact copy of a project.
- LoRA learns less code than full fine-tuning and forgets less (https://arxiv.org/abs/2405.09673).

**E. Memory layers and Titans.**
- Meta memory layers (https://arxiv.org/abs/2412.09764): 8B model plus 64B memory, 1T tokens. Facts up (TriviaQA 63.62 to 68.15). Code flat: HumanEval 29.88 to 31.71, MBPP 44.20 to 42.20.
- Titans (https://arxiv.org/abs/2501.00663): more than 2M context, no code results.
- Both need training from scratch. **Not usable for us.**

**F. Bug finding by "surprise".** Ray et al. (https://arxiv.org/abs/1506.01159), 10 Java projects. Buggy lines look more surprising to a model of that project, and less so after the fix. Ranking lines this way is about as good as the PMD/FindBugs bug-finding tools. This is the same idea as our gc3 scorer, but with a project-local model.

## 2. Weak claims
- What is measured is **completion match only**. Nobody has measured bug finding or translation with a per-repo adapter.
- No paper shows weights holding a project exactly.
- "RAG is always better" and "fine-tuning is always better": the papers disagree.
- Code2LoRA and the 2026 company paper are not yet repeated by others.
- Titans, memory layers and cartridges have no code evidence.
- "2 bits per parameter" was measured on synthetic text, not code.

## 3. One experiment (proposal, untested): PL1, per-library LoRA for the bug finder

**Question.** Does a LoRA trained on one library's own code make the gc3 scorer (frozen Qwen2.5-Coder-0.5B) better at finding the planted bug in that library?

**Items.** bm1 T4 test items from 4 repos: entities 13, radix3 10, polished 9, ip-address 6. That is 38 items. Sources are in `data_night/repos_new/<repo>/src` (100-310k chars each).

**Leak guard (most important).**
- Drop every file that defines a test function, and every test file that names one.
- Drop `dist/` and docs that copy code.
- Check with a string search that no training text contains the original function body.

**Training.**
- About 40k tokens per repo, plus 3-4 copies with locals renamed and functions reordered (no teacher model).
- LoRA on q, k, v, o; rank 16; 2 epochs; learning rate 2e-4; length 512.
- CPU fp32, 12 threads, Idle priority.
- `peft` is not installed. Use `pip install peft` (free), or write the LoRA by hand.
- My speed guess, not measured: 30-60 tokens/s, so about 6-8 h in total. If the first 10 minutes show under 20 tokens/s, do 2 repos only.

**Arms** (gc3 settings frozen: tau 2.5, budget 200):
1. No adapter.
2. Adapter trained on the item's own repo.
3. Adapter trained on a different repo, same size. This shows whether the gain is "knows this project" or just "saw more JS".
4. gc3 FRESH set (80 items) run with each adapter, to check forgetting.

**Pass lines (write them down before any number).**
- **L0:** arm 1 gives exactly the gc3 results on these 38 items.
- **L1:** the own-repo adapter lowers loss on held-out files of that repo more than the wrong-repo adapter. If not, stop.
- **L2 (main):** per bug item, the score for the right fix goes up with the own-repo adapter by more than 2 SE (paired) versus no adapter, **and** by more than 2 SE versus the wrong-repo adapter.
- **L3:** report accuracy for arms 1-3 with SE. The no-adapter score is already about 0.86, so a tie is written plainly as "no measured gain".
- **L4:** FRESH accuracy does not drop more than 2 SE below 0.912.
- **L5:** look at 10 changed items by hand.

If it passes, the next tests are an adapter trained only on checker-verified outcomes (MODEL.md §30), then translation T1 on the same repos. If it fails, keep project knowledge in exact memory plus retrieval, and try the cheap nearest-neighbour test-time training (1 step per similar function) as the second attempt.

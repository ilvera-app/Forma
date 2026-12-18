time: 2026-12-10T16:37:29.525Z
source: agent-aad480c3de0382d9d.jsonl
(helper output, saved verbatim; not owner text)

I wrote the research and recipe to C:\Users\ilver\Desktop\AI\fork_az\guided\loop_research\RESEARCH.md (folder created). It is desk research only: nothing was run, and the whole recipe is a proposal. I read the DreamCoder and CodeIt numbers in the papers' HTML. The other papers' details come from abstracts, search summaries and my memory of them, so check exact figures before quoting them.

**Main findings**
- **No paper shows exponential growth in tasks solved.** DreamCoder, CodeIt, STaR and ReST-EM all rise and then bend. What can multiply is search cost: each part that is reused by many tasks makes their programs shorter, and cost drops by a whole factor each time. "Tasks solved" only keeps climbing if there are always new, harder tasks to reach.
- **DreamCoder:** both sleep phases (new library parts and dreaming) mattered, and the full system was always best. In two of its domains no cut-down version passed 60% of held-out tasks, while the full system came close to 100%. The guide helps the library get deeper, and deeper libraries go with more tasks solved (r = 0.79); that link is where the compounding comes from. It took about a day on 20–100 CPUs per domain. The paper itself says its random dreams are a weakness.
- **CodeIt** (ARC, 400 held-out tasks, with tasks solved shown as all / net only):

| Version | Solved |
|---|---|
| Full system | 59 / 49 |
| Without the hindsight trick | 42 / 24 (stalls after about 30 rounds) |
| Without mutation (new varied programs) | 20 / 17 |
| Without the priority buffer | 58 / 38 |

  It almost never solves programs longer than 10 lines.
- **"Library Learning Doesn't"** found that the learned "library" parts in two LLM systems were almost never reused. Their gains came from retries. So we must count how many tasks use each part.
- **ReST-EM / STaR:** self-training on a small fixed task set stops helping after 2–3 rounds, then overfits. That is our 86-task situation.
- **Picking parts:** the best published methods use features that compare inputs to outputs, not raw numbers. They are "property signatures", used by BUSTLE and CrossBeam. Probe raises the weights of ops during the search itself, with no pretraining, which is cheap on a CPU. Heap Search is the right way to enumerate from learned weights.
- **Task supply:** keep tasks where the success rate sits around 20–80%, or is changing fastest (Teacher-Student Curriculum, Absolute Zero). Also filter out near-copies, as OMNI found.

**The loop (proposal)**
1. Build a pool of real training tasks plus new tasks made by mutating and combining archive programs, keeping only new behaviours.
2. Pick tasks at the edge of what is solved.
3. Search each one with a fixed budget, using per-task weights from the guide plus Probe-style in-search updates.
4. Store every behaviour the search made as a solved task for its own output (hindsight).
5. Build new parts with Stitch from solved programs. Keep a part only if 3 or more tasks use it; drop parts that go unused.
6. Rewrite all stored programs with the new parts.
7. Retrain a small guide network. It reads the input/output comparison features and predicts which ops and parts appear. Train it on half real tasks and half dream tasks chosen close to real ones.
8. Repeat.

**Smallest test:** 6–10 rounds on 8-bit tasks with a fixed held-out set and a fixed number of programs tried per task.
- The measurement is held-out tasks solved per round.
- It is compared against: no library, no guide, no hindsight, random instead of edge tasks, and the round-0 system given the same total compute.
- It proves compounding if the gain per round does not shrink and the full loop beats the round-0 system with equal compute. Programs tried per solve should also fall by a factor each round.

**Why we stayed log-linear**
- We had a fixed small task set.
- The part-picker had too few labels and weak features, and its labels were not in library terms.
- The dreams were random, far from real tasks.
- The library and the picker were never retrained together.
- The real wall is picking parts for each task, which is exactly what the guide is for.

**Honest odds**
- A big one-time jump from a better guide: good odds, because the right parts already give 36–40 of 40.
- Search cost falling by a factor per round: moderate odds.
- A truly exponential curve in tasks solved: low odds, because no paper shows one.

Main sources: [DreamCoder](https://arxiv.org/abs/2006.08381), [CodeIt](https://arxiv.org/abs/2402.04858), [Stitch](https://arxiv.org/abs/2211.16605), [Library Learning Doesn't](https://arxiv.org/abs/2410.20274), [ReST-EM](https://arxiv.org/abs/2312.06585), [Probe](https://arxiv.org/abs/2010.08663), [BUSTLE](https://arxiv.org/abs/2007.14381), [Heap Search](https://arxiv.org/abs/2110.12485), [Teacher-Student Curriculum](https://arxiv.org/abs/1707.00183), [OMNI](https://arxiv.org/abs/2306.01711), [Absolute Zero](https://arxiv.org/abs/2505.03335). The full list is in the file.

# How to build a self-improving synthesis loop that compounds (research recipe)

Date: 2026-12-10. Desk research only. Nothing here was run. Everything in sections 1-2 is a PROPOSAL.

## 0. The short answer

- No published system shows truly exponential growth in "tasks solved". All measured curves rise and then bend (S-curve or log). This includes DreamCoder, CodeIt, STaR, ReST-EM.
- What CAN compound is **search cost**. Each good new part makes some programs shorter. Search cost is roughly (branching)^(length). So cutting length by 1 cuts cost by a whole factor. Stacked, that is multiplicative. The "solved" count only looks exponential if there is always a new, harder layer of tasks to reach.
- The two pieces that mattered most in every ablation: (a) a **task-conditioned guide** trained on the system's own solutions, including **hindsight** ones; (b) a **steady supply of new tasks just past the edge** of what is solved.
- Our past runs had a fixed set of 86 tasks, a guide trained on few examples, and parts not chosen per task. That setup gives log growth by construction.

## 1. What each line of work found

### DreamCoder (wake / sleep: abstraction + dreaming)
- Loop: wake = search for each task with current library + guide. Sleep 1 = compress solved programs into new library parts. Sleep 2 ("dreaming") = sample programs from library, run them to make fake tasks, train the guide on 50% real solutions ("replays") and 50% fakes ("fantasies").
- Ablation: full system always best. Both sleeps matter. In LOGO and towers, no ablated version passes 60% held-out; full system nears 100%. Deeper library correlates with more tasks solved (r = 0.79). The guide makes the library deeper (guide helps library, library helps guide = the compounding link).
- Guide form: neural net predicts a task-conditioned distribution over the grammar (in the code: parent-to-child "bigram" weights). Trained on the best (MAP) program per task, which removes symmetric duplicates.
- Curves: 8-20 cycles. Rise, then flatten. Not exponential.
- Compute: about a day on 20-100 CPUs per domain; origami/Lisp about a CPU-year total.
- Limits stated: does not invent its own tasks; fantasies are random (not aimed at the edge); refactoring cost blows up with depth.
- Source: https://arxiv.org/abs/2006.08381 (HTML: https://ar5iv.labs.arxiv.org/html/2006.08381)

### Stitch, babble, LILO (fast library learning)
- Stitch: top-down search for the best abstraction. Same quality as DreamCoder's compressor, 1,000-10,000x faster, 100x less memory. Code: https://github.com/mlb2251/stitch . Paper: https://arxiv.org/abs/2211.16605
- babble: library learning with e-graphs + anti-unification; can use known equalities (e.g. x+0=x) so it finds parts hidden by different spellings. https://arxiv.org/abs/2212.04596
- LILO: Stitch + LLM search + auto-naming of parts. Names help an LLM use the parts. Not relevant without an LLM. https://arxiv.org/abs/2310.19791
- Key point: fast compression alone does not compound. It only shrinks programs you already found.
- Warning study: "Library Learning Doesn't" found that in LEGO-Prover and TroVE, learned functions were almost never reused; gains came from retries/self-consistency. https://arxiv.org/abs/2410.20274 ; follow-up https://arxiv.org/abs/2504.03048 . Lesson: **measure reuse count per part**. A part used by only one task is not a part.

### Expert iteration / AlphaZero-style / CodeIt
- Expert iteration (ExIt): search = expert, network = apprentice; network imitates search results; better network makes search better. https://arxiv.org/abs/1705.08439
- CodeIt (ARC, 220M model, up to 120 GPU-hours). Loop: sample programs + mutate, **relabel every program as a solved task for its own output**, train on a replay buffer with priority to programs that hit real targets. Ablation on 400 ARC eval tasks (cumulative solved): full 59; no relabeling 42; no ExIt 45; no priority 58; no pretraining 35; **no mutation 20**. No-relabeling stalls after ~30 iterations. Fails on long programs: almost never solves programs over 10 lines.
- Lesson: hindsight relabelling and a steady stream of new varied programs (mutation) mattered most. Prioritisation mostly stops forgetting.
- https://arxiv.org/abs/2402.04858 , code https://github.com/Qualcomm-AI-research/codeit
- SOAR (ICML 2025): same idea with LLM evolutionary search + hindsight fine-tuning on ARC. https://arxiv.org/abs/2507.14172

### STaR / ReST-EM (self-training on filtered own outputs)
- Sample, keep only verified-correct, retrain, repeat. Works. But gains shrink after 2-3 rounds and then overfit when the problem set is small. https://arxiv.org/abs/2312.06585 ; STaR https://arxiv.org/abs/2203.14465
- Lesson: a fixed small task set caps the loop. This is exactly our 86-task situation.

### Curriculum / self-made tasks at the edge
- Teacher-Student Curriculum: pick tasks where the success rate is changing fastest (absolute slope). Simple, cheap, works. https://arxiv.org/abs/1707.00183
- PowerPlay: keep inventing the simplest new task the current solver cannot yet do, then solve it without breaking old ones. https://arxiv.org/abs/1112.5309
- POET: generate environments, keep those that are "not too easy, not too hard", transfer solvers between them. https://arxiv.org/abs/1901.01753
- OMNI: learning progress alone picks many boring near-duplicate tasks; needs an "interesting / new" filter. https://arxiv.org/abs/2306.01711
- Absolute Zero (2025): one model proposes code tasks and solves them; reward to proposer = learnability (tasks solved sometimes, not always and not never); code executor checks. https://arxiv.org/abs/2505.03335
- Lesson: the task stream must sit at success rate roughly 20-80% for the current system, and be novel (not near-copies).

### Neural-guided search
- DeepCoder: net predicts which ops appear from I/O; used to order enumeration. Big speedups on short programs. https://arxiv.org/abs/1611.01989
- Property signatures: fixed vector of yes/no properties of input/output pairs (e.g. "out > in", "out even", "out == in xor c"). Transfer much better from random training programs to real tasks. https://arxiv.org/abs/2002.09030
- BUSTLE: bottom-up enumeration; the model scores each **intermediate value** against the target output (properties of (value, target) pairs). Reweights search on the fly. https://arxiv.org/abs/2007.14381
- CrossBeam / LambdaBeam: learned policy picks which existing values to combine; trained on its own search traces. https://arxiv.org/abs/2203.10452 , https://arxiv.org/abs/2306.02049
- Probe: **no pretraining**; during search, every partial program that solves some of the examples raises the weights of its ops; search restarts with new weights. Big wins over unguided bottom-up on SyGuS. CPU-cheap. https://arxiv.org/abs/2010.08663
- Heap Search / SQRT sampling: the right way to enumerate from a learned probabilistic grammar (best-first, provably optimal order); also parallelises. https://arxiv.org/abs/2110.12485
- Best-first bottom-up (Bee search): cost-ordered bottom-up with learned costs. https://arxiv.org/abs/2310.04327
- Lesson on I/O features: what matters is **relations between input and output** (and between intermediate value and output), not raw numbers. For bit-vectors: per-bit agreement, xor/and/or of in and out, popcount, sign, monotonic, parity, shift equal, "out = in op c for some c".

### Hindsight relabelling
- Every program the search writes is a correct program for its own outputs. Free, perfectly-labelled training data. HER (https://arxiv.org/abs/1707.01495) for RL; CodeIt for synthesis (+40% from it).
- Danger: relabelled tasks are from the search's own distribution (easy, random-looking). Fix: prioritise relabelled examples whose outputs are close to real target tasks, or that are novel and short-but-not-trivial.

## 2. The recipe for our case (PROPOSAL)

### 2.1 The loop (one "generation")
1. **Task pool.** Real tasks (train split only) + self-made tasks. Self-made = take archive programs, compose/mutate them with current library parts, run them, keep the I/O. Keep only tasks whose behaviour is new (not equal to any solved behaviour on the test inputs).
2. **Pick tasks at the edge.** For each task track success over the last runs. Sample with weight high where success is between ~20% and 80%, or where it changed recently (TSCL slope). Drop tasks that are always solved or never solved for many gens.
3. **Wake (search).** For each task: guide gives a per-task weight on every op and library part (and, better, parent-to-child weights). Enumerate best-first (Heap Search or cost-ordered bottom-up in our C engine) under a **fixed budget**. Inside the search, Probe-style: partial matches bump weights and restart.
4. **Hindsight.** Every distinct behaviour the search produced (not just solutions) gets stored: (I/O signature -> shortest program). This feeds the archive (already ~105k).
5. **Abstraction (sleep 1).** Run Stitch (or our own compressor) on the shortest programs for **solved tasks only, many tasks**. Accept a new part only if used in at least ~3 different tasks and it cuts total length. Delete parts unused for N gens.
6. **Rewrite.** Rewrite all stored programs with the new parts (so training labels use the new parts).
7. **Guide training (sleep 2).** Input = property-signature features of the task's I/O. Target = which ops/parts appear in the shortest known program (multi-label) and parent-child pairs. Data = 50% real solved tasks, 50% hindsight/dream tasks, with dream tasks **chosen near real tasks** (nearest in feature space) instead of random. Small MLP, CPU, minutes.
8. Back to 1. Data flowing back: solved programs -> library; library -> rewritten programs; rewritten programs + hindsight -> guide; guide -> cheaper search -> more and longer solutions -> new edge tasks.

### 2.2 Smallest test that could show compounding (a few CPU hours)
- Domain: our 8-bit functions, current DSL. Fixed held-out set H of real tasks (never trained on, never used for library). Use ~100+ tasks with a spread of solution lengths, so there is room to climb.
- Fixed compute per generation per task (e.g. same number of enumerated programs, not seconds, to avoid noise). 6-10 generations.
- **The one measurement:** held-out solved count at fixed budget, per generation, for:
  - A. full loop;
  - B. no library growth (guide only);
  - C. no guide (library + frequency prior);
  - D. no hindsight (guide trained only on solved real tasks);
  - E. no edge-curriculum (random self-made tasks);
  - F. frozen gen-0 system given the same total compute as all generations summed (this is the key control: is the loop better than just searching longer?).
- Compounding = the GAIN per generation for A does not shrink (or grows), and A beats F. Also log per gen: average enumerations to solve each already-solved held-out task (should fall by a factor each gen if compounding), max solved program length in primitive ops (should rise), and reuse count per library part.
- Disproof: if A's per-generation gain shrinks like B/C/D and A does not beat F, the loop is not compounding.
- Look at examples, not just counts: print 5 newly solved held-out programs per gen and the parts they used.

## 3. Why our past attempts likely stayed log-linear
| What we saw | Likely missing ingredient | Fix |
|---|---|---|
| Library 48 -> 55 of 86, log growth | Fixed small task set (like ReST-EM overfitting); nothing new at the edge. Parts only compress what is already solved. | Self-made edge tasks (TSCL / Absolute Zero learnability); measure on held-out with room above. |
| Learned part-picker barely beats KNN / frequency | Too few labels (only real solves), weak features (raw values), labels not in library terms. | Train on ~105k hindsight archive with property-signature relational features; rewrite labels with current library; predict per-task op weights, not a global ranking. |
| "Dreaming" no better than random | Dreams were random programs, far from real tasks (DreamCoder itself flags this). | Dreams near real tasks in feature space; 50/50 real/dream mix; keep dreams at the edge. |
| Reuse x1.5 on new families, no compounding | Library and guide not coupled: picker did not learn to pick new parts, so parts did not cut search. Possibly single-use parts. | Retrain guide every gen after rewrite; keep parts used by >=3 tasks; check reuse counts. |
| Right parts -> 36-40/40 solved | Bottleneck is per-task selection, i.e. the guide. | All effort on the task-conditioned guide + Probe-style in-search reweighting. This is the cheapest big win. |

## 4. Honest odds and limits
- Odds that the guide fix alone gives a big one-time jump (e.g. many more held-out tasks at fixed budget): good, because "given right parts, 36-40/40" says the ceiling is high. Probe and BUSTLE results back this.
- Odds of a true **exponential** curve in solved tasks: low. No paper shows it. Expect an S-curve. Realistic target: per-gen gain that does not shrink for several gens, and clear wins over the "just search longer" control (F).
- Odds of compounding in **search cost** (enumerations per solve falling by a factor per gen) on a task family with deep structure: moderate. Needs tasks whose solutions really share parts.
- Known failure modes: overfitting to a small task set; single-use "library" parts; dreams too easy/random; catastrophic forgetting (use a replay buffer); long programs (>10 steps) stay out of reach in CodeIt; library bloat slows enumeration (each new part raises branching).
- Compute: DreamCoder used 20-100 CPUs for a day per domain; our fast C engine and small MLP should make a 6-10 generation test fit in hours on 16 cores, but that is an estimate, not a measurement.

## Sources (all above, collected)
- DreamCoder https://arxiv.org/abs/2006.08381
- Stitch https://arxiv.org/abs/2211.16605 ; babble https://arxiv.org/abs/2212.04596 ; LILO https://arxiv.org/abs/2310.19791
- Library Learning Doesn't https://arxiv.org/abs/2410.20274 ; LEGO-Prover case https://arxiv.org/abs/2504.03048
- ExIt https://arxiv.org/abs/1705.08439 ; CodeIt https://arxiv.org/abs/2402.04858 ; SOAR https://arxiv.org/abs/2507.14172
- STaR https://arxiv.org/abs/2203.14465 ; ReST-EM https://arxiv.org/abs/2312.06585
- TSCL https://arxiv.org/abs/1707.00183 ; PowerPlay https://arxiv.org/abs/1112.5309 ; POET https://arxiv.org/abs/1901.01753 ; OMNI https://arxiv.org/abs/2306.01711 ; Absolute Zero https://arxiv.org/abs/2505.03335
- DeepCoder https://arxiv.org/abs/1611.01989 ; Property signatures https://arxiv.org/abs/2002.09030 ; BUSTLE https://arxiv.org/abs/2007.14381 ; CrossBeam https://arxiv.org/abs/2203.10452 ; LambdaBeam https://arxiv.org/abs/2306.02049 ; Probe https://arxiv.org/abs/2010.08663 ; Heap Search https://arxiv.org/abs/2110.12485 ; Bee search https://arxiv.org/abs/2310.04327
- HER https://arxiv.org/abs/1707.01495
- Note: numbers for DreamCoder and CodeIt were read from the papers' HTML; other links' details are from abstracts/search summaries and memory of the papers, so check before quoting exact figures.

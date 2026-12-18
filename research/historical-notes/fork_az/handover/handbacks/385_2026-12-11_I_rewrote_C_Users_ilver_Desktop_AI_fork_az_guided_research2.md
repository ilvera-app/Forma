time: 2026-12-11T10:31:02.610Z
source: agent-a80c448283eaeeb94.jsonl
(helper output, saved verbatim; not owner text)

I rewrote C:\Users\ilver\Desktop\AI\fork_az\guided\research2\PAPERS.md with 25 entries: 13 main papers and 12 in a "Small but interesting" section. Each entry has a plain line, the gap it hits, numbers, and a 30-minute test labelled PROPOSAL. Nothing was run and nothing was downloaded.

**Deep reads.** I read Ruler, AbstractBeam and SLACC in their own full text; those numbers are marked [CHECKED]. Enumo's 2026 arXiv page returned 404, so its numbers are not checked. All other numbers come from abstracts and search summaries.

**What the deep reads showed:**
- **Ruler:** it groups terms by the outputs they give on fixed sample inputs, which is our raw probe fingerprint.
  - On 3-connective bitvectors it made 272 rules vs CVC4's 1978. Overall it was about 25x faster and 5.8x smaller.
  - Its 50 rules derive all 52 of Herbie's expert rules.
  - When the input space is small enough to test every input, every rule it finds is correct. With random samples, wrong rules slipped in, and adding edge-case values fixed that better than more random values.
- **AbstractBeam:** the gain over LambdaBeam is small and one-time.
  - 53.6% vs 50.2% and 39.6% vs 36.0% on hand-written list tasks.
  - No gain on synthetic tasks, and slower there.
  - No per-round curve is reported, so it shows nothing about compounding. This is the same "one jump, then flat" pattern we see.
- **SLACC:** it fingerprints real code by running each piece on 256 inputs.
  - Precision 86.7% vs 30.7% for the older tool on Java; 87.3% on Python; 94.1% across Java and Python.
  - It could run only 78% of Java methods.
  - The paper says "6x" more groups in one place and "66x" in another.

**New main entries:**
- MLGO: a small learned guide in LLVM's inliner. It gives 3-7% smaller code on software it was not trained on, and it is in production.
- Getafix: mines fix patterns from real human fixes, no net. Its top 5 suggestions fixed 526 of 1,268 bugs.
- Enhanced POET was added to the Go-Explore entry.

**Small but interesting (12):**
- **Synthesis of Sorting Kernels (CGO 2025):** plain A* search, no net. About 100x faster than AlphaDev on a notebook, and it proves the shortest length-4 sort kernel has 20 instructions. So AlphaDev-level invention did not need learning.
- **CHOMPY (2026):** mines rules that hold only under a condition. Its no-LLM mode derives 71% of Caviar's rules (repo README, not peer-reviewed).
- **Knuth-Bendix completion for equality saturation (2026):** fills in missing rules in a rule set.
- **Halide rule synthesis (2020 paper + 2021 thesis):** found 4 wrong and 8 looping rules in a real compiler.
- **Minotaur (2024):** real-code speedups are small, 7.3% on GMP and 1.5% on SPEC, so real-code speed pass lines should be in single-digit percents.
- **Guided equality saturation (POPL 2024):** sketches with holes, very close to our child contracts. Seconds and under 1 GB instead of failing at 1 hour and 60 GB.
- **Oriented metrics (2025):** orders the search by how far outputs are from the goal, a graded fingerprint distance. Over 10x faster.
- **ExeDec (2024) + REGISM (2025):** splitting into subgoals helps mainly on longer programs and new combinations.
- **MCTS-GEB (2023) + Omelette thesis (2022):** learn the order in which rules fire.
- **"Library Learning Doesn't" (2024 workshop) + follow-ups:** library parts were almost never reused, and the gains came from extra compute. It is a warning on how to measure compounding.
- **Informed down-sampled lexicase (2023/2024):** test programs on a small, diverse subset of cases each round.
- **Prospective compression (2026):** pick library parts for future tasks, not only to compress past ones.

**Top 3 tests, ranked:**
1. **Mine moves like Ruler, plus CHOMPY-style conditional moves.** Group small terms by probe fingerprint, seeded with edge cases, and confirm each pair with the exact checker. Pass line: they recover at least half of our hand-shaped moves, plus new ones.
2. **SLACC-style fingerprint on 300 of the proj2 real functions.** Pass line: at least 85% of groups truly behave the same; also count how many functions cannot be run.
3. **Go-Explore archive keyed by fingerprint, with lexicase parents.** Log per-round curves on tasks near and far from training, and add the reuse check, so a one-time jump cannot pass as compounding.

As a quick side check, A* on sort3 (30 min) would set the invention bar that any learned guide must beat.

**Not found:** no 2025-2026 system without an LLM shows compounding on code, and no paper reports per-round curves that keep rising.

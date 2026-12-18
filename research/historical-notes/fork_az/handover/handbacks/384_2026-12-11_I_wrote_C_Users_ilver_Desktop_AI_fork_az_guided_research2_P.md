time: 2026-12-11T10:26:51.707Z
source: agent-a80c448283eaeeb94.jsonl
(helper output, saved verbatim; not owner text)

I wrote C:\Users\ilver\Desktop\AI\fork_az\guided\research2\PAPERS.md. It covers 12 papers or systems, none with an LLM at the core. No code was run and nothing was downloaded.

The numbers are the papers' own claims, taken from abstracts and search summaries. I did not read the full papers, so check before quoting.

**What is in the file:**
- **Ruler + Enumo (G1, G3):** they find rewrite rules by grouping small terms with the same outputs on sample inputs, which is our raw fingerprint. Ruler's rule sets are 5.8x smaller and found 25x faster than a CVC4-based rule finder.
- **Isaria (G1, G4):** a whole vectorizing compiler built from rules mined this way, with no hand-written rules. Kernels up to 6.9x faster than existing libraries.
- **STOKE + Bunel "Learning to superoptimize" (G1, G3):** random small edits with a cost, then a learned choice of which edit to try. STOKE made one OpenSSL routine 1.6x faster than gcc -O3. I did not get Bunel's exact numbers.
- **AlphaDev (G1):** sort3 in 17 vs 18 instructions, sort5 in 42 vs 46. Up to 70% faster short-list sorting in libc++.
- **Hydra + Souper (G1, G4):** turn one missed trick in real LLVM code into a general, verified rule. Hydra generalizes 75% of the missed optimizations posted on LLVM's issue tracker.
- **Learned rule order inside equality saturation (MCTS-GEB, Aurora, a 2026 strategy paper) (G3).**
- **AbstractBeam (G2):** library learning inside execution-guided search. It beats LambdaBeam on integer list tasks.
- **Go-Explore (G2):** keep an archive of states, go back, explore. Over 43,000 on Montezuma's Revenge, about 4x the previous best.
- **MAP-Elites / novelty search / novelty-lexicase (G2):** novelty search alone did poorly on program synthesis. It only worked when mixed with a task signal.
- **SLACC (G4, G3):** groups real Java and Python code by input/output behaviour. Precision 86.7% vs 30.7% for the previous best; 94.1% across languages.
- **Trace embeddings: DYPRO, LiGer, Code Vectors (G3, G4):** use these only where raw fingerprints break, since our JEPA1 run showed a learned trace embedding only ties the fingerprint.
- **"Prospective compression" (2026, G2):** pick library parts for future tasks, not just to compress past ones.

I found no 2025-2026 system without an LLM that clearly shows compounding on code. The newest assembly superoptimizers use LLMs.

Each entry ends with a 30-minute test, labelled PROPOSAL.

**Top 3 tests, ranked:**
1. **Mine moves like Ruler (G1).** Enumerate small terms, fingerprint them on our 60 probes, and keep the equal pairs that pass the exact checker as candidate moves. Pass line: they recover at least half of our hand-shaped moves, plus new ones.
2. **SLACC-style fingerprint on real code (G4, G3).** Fuzz 300 of the 5,485 real functions from proj2, group them by behaviour, and hand-check 20 groups. Pass line: at least 80% of groups truly behave the same.
3. **Go-Explore archive keyed by fingerprint (G2).** A cell is (fingerprint, cost bucket). Each round, mutate programs from rarely seen cells. Variant: pick parents by lexicase. Pass line: distinct behaviours and task hits keep rising for 10 rounds, where every loop so far went flat.

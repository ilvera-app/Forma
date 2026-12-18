time: 2026-11-23T21:48:27.452Z
source: agent-a956986192f669e6b.jsonl
(helper output, saved verbatim; not owner text)

Notes saved to C:\Users\ilver\Desktop\AI\model\research\NOTES.md. Full per-item "what / results / copy-or-avoid" lines are in the file. SEEN = seen in search results this session; UNVERIFIED = memory or snippet only.

**1. Models over specs and proof states**
- AlphaProof (Nature, Nov 2025): RL on Lean, about 80M auto-formalised statements, and Test-Time RL on variants of the hard problem. formal-IMO 53.9% at 50 TPU-days.
- HyperTree Proof Search (2022): a proof is an AND-tree of subgoals. Metamath 65.4% rising to 82.6% with online training.
- DeepSeek-Prover-V2 (2025): a planner writes a Lean skeleton with `sorry` holes, a 7B prover fills them, and only fully proven cases are kept as data.
- Seed-Prover (2025): a lemma pool plus a conjecture-first mode. PutnamBench 331/657.
- Draft, Sketch, Prove: miniF2F 20.9% to 39.3%.
- LEGO-Prover: a growing lemma library of about 22.5k skills.
- Spec-to-program benchmarks (Clover, Verina, vericoding): proofs are the weak step. Verina has only 3.6% proofs; Lean vericoding is about 27%.

**2. Diffusion on graphs and trees**
- Tree Diffusion (ICLR 2025): small valid tree edits as noise, a net that undoes them, and the program's output fed back each step. Closest to our design. I saw only the abstract, so exact numbers are UNVERIFIED.
- DiGress (ICLR 2023): categorical noise on nodes and edges, a graph transformer, cross-entropy per node and edge, and structure features recomputed each round.
- DiffuCoder, Dream-Coder, Mercury: diffusion language models for code. DiffuCoder's RL variant gave +4.4% on EvalPlus.
- TreeDiff: AST-guided noise. I saw the title only, so results are UNVERIFIED.

**3. Concept and library discovery**
- DreamCoder (2021, outside the date range): the wake/sleep loop.
- Stitch (POPL 2023): 3-4 orders of magnitude faster than DreamCoder, runs on CPU, but finds shape and gives no proofs.
- LILO (ICLR 2024): Stitch plus auto-naming. It got worse without the naming step.
- Graph2Tac (ICML 2024): embeds new definitions on the fly. The online task gave 1.5x more theorems.

**4. Graph nets on small budgets**
- Graph premise selection with a relational GCN on Lean beats ReProver by over 25% on LeanDojo.
- I found no CPU-budget numbers anywhere, so whether CPU training works is UNVERIFIED and has to be tested.

**5. Accuracy that does not fall with size**
- MAKER (Nov 2025): Towers of Hanoi with 20 disks (over 1M dependent steps) with zero errors, using tiny subtasks plus voting. The cut is given in advance there; finding the cut is the open problem.
- I found no paper showing a flat size-vs-accuracy curve for real programs.

**Top 5 design choices for the thinker**
1. Architecture: a small DiGress-style graph transformer with per-node and per-edge heads. Recompute structure features each round, and embed new concepts from their neighbours without retraining.
2. Training objective: categorical denoising where the noise is valid edits (drop, merge or blur statements, merge or split concepts), with cross-entropy per node and edge. Feed the checker's last result back in as input.
3. Data: our own expert-iteration loop, keeping only fully checked graphs. Add training on variants of the hard task, and warm up on graphs mined by READ.
4. Search: treat a cut as an AND-node where all sub-concepts must succeed. Add a value head for "can this part be done", search best-first, and show "can't" when it says no.
5. Library: Stitch-style compression to mine repeated concepts, then prove their laws. Add a generalising pass after proof, and keep each concept's spec statement as its name.

**Top 3 risks**
1. Learning good cuts. MAKER hands the cut over and DeepSeek-Prover-V2 uses a huge planner. Proof generation is still weak (Verina 3.6%), so keep tests as a second checker and allow "tested, not proven" labels.
2. Little data. AlphaProof used about 80M statements; we have 180 functions plus some repos. Self-play may collapse onto easy cuts.
3. The spec logic is new. I found no paper on a language-independent spec logic over concept graphs. It may be too weak to say anything or too rich for Lean to check.

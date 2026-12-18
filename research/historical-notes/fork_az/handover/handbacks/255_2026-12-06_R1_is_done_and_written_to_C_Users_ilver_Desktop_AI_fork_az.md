time: 2026-12-06T20:36:35.771Z
source: agent-a20f14f7c532ef3e8.jsonl
(helper output, saved verbatim; not owner text)

R1 is done and written to C:\Users\ilver\Desktop\AI\fork_az\research\R1.md. I only read papers, so nothing was built or run. I did not rerun any paper's numbers.

**How I read**
- I read about 20 papers from the PDF text, the key parts on judge, tasks, collapse, compute and limits. The file lists them.
- Some papers I only skimmed: MAP-Elites, SPIN and the Wang-Deng conjecture generator. I read just the abstract and intro of babble, LILO and Expert Iteration. For AlphaZero I read only the training and compute parts.
- AlphaProof is from the DeepMind blog and a search summary only, because the Nature page was blocked. MCC (minimal criterion coevolution) is from search snippets and how the POET paper describes it. Treat both as weak.
- Several 2026 papers came out of my searches:
  - "Survive or Collapse" (2605.22217) and the triadic-loop paper (2603.02218), which I read.
  - The AC/DC paper (2604.14969), abstract only.
  - Propose-Solve-Verify (2512.18160, Dec 2025), which I read.
  - Self-play SWE-RL (2512.18552, v3 Jun 2026), which I read.
- I found no paper that combines open task-making, library learning and quality-diversity on a tiny exact world with no pretrained model. That was one search round, so it is not proof.

**Main findings**
1. **Judge:** every success had a judge that cannot be fooled. Our exhaustive judge on small domains is as good or better.
2. **Gate:** "Survive or Collapse" (2026) says the main lever is the gate, meaning which self-made tasks may enter training. With a strict gate every reward they tried was stable. Without it every reward collapsed. Our exact judge allows a perfect gate: deterministic, not seen before, not trivial, not hard-codable, solve rate between 0 and 1.
3. **Collapse seen in the papers:**
   - Trivial tasks (f(g(x))=g(x), "0=0").
   - "Harder" meaning only longer. Minimo never grew its library.
   - R-Zero peaked then fell, and its label accuracy dropped from 79% to 63%. We have no such problem because our judge is exact.
   - Reward hacking: hard-coded answers in LambdaBeam, test weakening in SSR, weak specs in PSV.
4. **Compute:** nearly every big result needs a GPU farm.
   - AZR used 3–5 days on A800 GPUs.
   - SSR used 512 H100 GPUs with a 32B model.
   - Minimo used 288 GPU-hours.
   - CrossBeam and LambdaBeam used 8 V100 GPUs for days.
   - DreamCoder needed about a day on 20–100 CPUs.
   - POET used 256 CPU cores.
   - Stitch gives library learning in seconds to minutes (3–4 orders of magnitude faster than DreamCoder).
5. **What fits one CPU PC:**
   - The exact judge.
   - Bottom-up enumeration.
   - CrossBeam's cheap task trick (enumerate, take found values as targets, so every task is solvable with a known size).
   - Stitch.
   - A quality-diversity (MAP-Elites) archive.
   - POET's "not too easy, not too hard" band.
   - Hindsight relabelling.
   - A tiny guide model.
   - The LLM reinforcement learning does not fit.
6. **Transfer:** no paper shows toy-world self-play transferring to real functions. What did transfer was grounded in real code. SSR injects bugs into real repos, AZR leans on a pretrained model, and AlphaDev's sorts went into LLVM. This matches your own "toy wins did not transfer" finding. So the arena must be seeded with the real pool and real bugs and tested on held-out real functions.

The file also has the paper-by-paper table (judge, tasks, stopper, compute, transfer, CPU use), a mechanism map, and a failure-mode to blocker table.

**(a) Three best ideas (all proposals)**
1. **Exact-gate arena.** Tasks come from solvable-by-construction enumeration plus mutations of real pool functions and real bugs.
2. **Library-growth loop.** Stitch-style compression is the elegance score. Minimo shows what happens without it: statements get longer, not deeper.
3. **Curriculum.** A learnability band, hindsight relabelling and a MAP-Elites archive, with POET-style cross-niche tries.

**(b) Cheapest decisive tests**
Pass lines are mine, to be agreed before any numbers are seen. All three must also beat your best simple baseline on the same real set (memory rebuild 27–31%, and "longer = fixed" if the bug test is used).
1. Train the guide only on gated arena tasks. Test on held-out real pool functions with 20 examples each. Pass: at least +5 points absolute over plain enumeration at the same node budget, on 3 seeds. Controls: gate off, shuffled labels, random-grammar tasks only (to see if real seeding matters).
2. Grow the library over 3 rounds against a frozen language. Pass: the held-out solve rate rises and solution size falls, beyond a random-subtree library of the same size. Stitch is third-party Rust, so run it sandboxed on our own trees only.
3. At equal compute, the learnability band with hindsight and archive against uniform random tasks. Pass: a higher held-out real solve rate, and the archive keeps filling. Log the held-out real score every round and stop on a fall.

**(c) Drop the whole fork if**
- F1 shows the world is trivial or empty, with no difficulty ladder.
- Real pool functions mostly cannot enter the exact judge (coverage walls), so the arena only ever sees toy tasks.
- Idea 1 with real seeding fails to beat plain enumeration on held-out real functions, and the random-library control in idea 2 does as well as the learned library. That would be the third toy-wins-don't-transfer result.
- The held-out real score keeps falling while the arena score rises, and the gate or band changes do not fix it.

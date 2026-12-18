time: 2026-12-06T06:38:49.901Z
source: agent-abb89b88de0fda09b.jsonl
(helper output, saved verbatim; not owner text)

N3-A (twin factory) FAILS. The factory works as a machine, but training on its pairs does not help on the N2-A test. Full report: C:\Users\ilver\Desktop\AI\night3\a\REPORT.md. Pass lines (with one amendment, written before any test number) are in PASS_LINES.md in the same folder.

**What the factory did**
- It rewrote 1,526 real training-pool functions with about 60 rewrite kinds, e.g. loop to while to recursion, built-ins replaced by hand-written code, if/else to ternary, helper inlining and outlining, state-machine flattening, regex spelled another way, and numbers or text spelled another way.
- A rewrite was accepted only if, under the node --permission sandbox, the rewritten function was the one that ran and every inserted marker ran at least once. Outputs also had to equal the original on N2-A's 1,262 calls and on 1,200 new calls.
- Run C judged 7,167 rewrites and accepted 4,258 (59%). 8% were rejected because behaviour differed.
- Runs A and C together give 5,746 distinct accepted rewrites of 1,297 functions.
- Planted-bug check: 77% of planted bugs were caught and 23% were not. Some of those are harmless changes, but some are real misses, so "nearly perfect" is not "perfect".
- I read 40 random accepted pairs: 40/40 same meaning, so the label line (95%) passes. About 9 of the 40 are only wrapper changes.

**Pass lines**
- K1 (at least 800 functions with 4 or more rewrites): met only by mixing runs A and C (820). Run C alone gave 631.
- K2 (early check, at least +0.02 on separate validation): **not met**, which is the kill signal.
  - The first try gave +0.018.
  - Run C alone gave -0.011.
  - The final choice (A+C, weigh encoder, 1,000 steps) gave +0.011, on only 52 validation queries.
- D (the trap): **FAIL**.
  - With no training, graph features find a rewrite's original at MRR 0.904 (top-1 86%); the line needed under 0.80.
  - Median cosine of (original, rewrite) is 0.80. For N2-A's 19 hand-judged real same-meaning pairs it is 0.05, and for random pairs 0.02.
  - So the rewrites are too shallow: they keep built-in names, strings and the data-flow skeleton, which real twins do not share.
  - Rewrites using the 8 kinds I held out score about the untrained level (0.885), so there is little to separate "learned to ignore the rewrite" from "nothing learned".
- L1, L2, L3 all fail, so "works" is not met. L4 and L5 also fail.

**Test** (exactly N2-A's 183 questions and 45 groups; checked identical to N2-A's saved questions; run once, 5 seeds)

| arm | MRR (95%) |
|---|---|
| N3-A trained on factory pairs | 0.232 [0.169, 0.298] |
| untrained encoder | 0.242 |
| N2-A twin-trained | 0.238 |
| shuffled factory pairs | 0.211 |
| graph features, no training | 0.248 |
| own words (N2-A) | 0.329 |
| words + helpers (N2-A) | 0.341 |
| 4-word chunks (N2-A) | 0.149 |
| behaviour ceiling, raw outputs (N2-A) | 0.346 |

Differences from the factory-trained encoder:
- Versus untrained: -0.010 [-0.033, +0.012].
- Versus shuffled factory pairs: +0.021 [-0.001, +0.042], a narrow miss.
- Versus N2-A twin-trained: -0.006 [-0.029, +0.017].
- Versus own words: -0.098 [-0.185, -0.007].
- Versus words + helpers: -0.109 [-0.183, -0.035].
- Versus chunks: +0.082 [+0.019, +0.145], the only line it beats.

Training on shuffled pairs hurts: -0.031 versus untrained [-0.059, -0.005].

**Process notes**
- Run A (shallow kinds) failed K2 and showed the trap. I added deeper rewrite kinds (run C) and merged A+C, recorded as Amendment 1 in PASS_LINES.md before any test number.
- Run B had a bug where a rewrite kind altered the marker numbers. I discarded it (kept in `dead/`).
- Rounds 2-7 of run A were generated but never verified, so they are unused.
- Encoder families and training code are N2-A's, unchanged. Validation was small (52 queries), and picking the best step on it is optimistic.
- A second job from night3/b was running on this PC at the same time. I stopped only my own processes.

**Safety**
- Sandbox self-test re-run with my harness: write, child process, network, worker and outside read all blocked. The source swap is in memory only.
- Everything ran at idle priority, one process at a time, 1 thread.
- No money, no GPU, no other machines. e2e/, the Lean kernel and Ilvera OS were untouched. night2/a was used read-only and its pool was not copied.
- Disk C has about 110 GB free; night3/a is about 390 MB.

**Next (proposals, untested)**
- Do not push more of this kind of rewrite. Useful pairs would need a different algorithm for the same job, not a respelling of the same one.
- Raw behaviour of runnable code remains the strong signal (0.346 versus about 0.24 for any code-only vector tried).

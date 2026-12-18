time: 2026-12-07T16:49:42.454Z
source: agent-a54144e96ae7bd810.jsonl
(helper output, saved verbatim; not owner text)

PATH C (from zero) is done, and the main pass line FAILS. The full report is in C:\Users\ilver\Desktop\AI\fork_az\pc\REPORT.md; the pass lines, written before any result, are in PASS_LINES.md in the same folder.

**Verdict:** From zero, the system learned only trivial concepts, and it solved 1-2 of the 17 real hard bit-trick tasks where the pass line needed 3.

**What I built:**
- A new C engine (enum.c) built on the t2 engine, with learned concepts. A concept is a small pattern with at most 2 holes and costs 1 step.
- A curriculum made by the exact gate (new behaviour, needs at least 3 steps, solved by the current system).
- Concepts are accepted only if they shorten held-out solved tasks. I ran 4 rounds with 3 seeds, plus 9 random-library controls and a textbook-library run.
- The engine reproduces the t2 candidate counts exactly.

**Setup:**
- Held-out set: 107 random tasks that plain 4-op search cannot solve.
- Hard-task set U: the 17 of the 40 bit-trick tasks that plain does not solve under the strict check (exact table plus wide check plus masked-shift check).
- Every system gets the same candidate budget and memory cap.

**Pass-line table:**

| Line | Needed | Got | Result |
|---|---|---|---|
| PC-0 early kill: round 1 gives a new reachable held-out task | at least 1 | 10 of 107 (plain 0) | PASS |
| PC-1 solves at least 3 of the 17 hard tasks, in all 3 seeds | min over seeds ≥ 3 | 1, 2, 1 (absdu; absdu and ispow2; absdu) | FAIL |
| PC-2 learned beats plain on the held-out set, 3/3 seeds | ≥ 1.5x plain, and > 0 | 19, 19, 19 vs 0 | PASS |
| PC-3 learned beats the random library | held-out part and hard-task part | held-out 19.0 vs 10.0 (bound 17.2): ok. Hard tasks 1.33 vs 1.00 (needed 2.0) | FAIL |
| PC-4 ladder: a band where plain is under 10% and learned reaches at least 30%, 3/3 seeds | yes | plain 0% everywhere; learned best 8 of 32 (25%) | FAIL |
| PC-6 honest concept list | list | all 36 learned concepts are trivial 2-3 op combos, for example "not of an add" | no real new concept |

**Other numbers:**
- **40-task total (strict):** plain 23, learned 23/24/23, random about 23, textbook 24.
- **Textbook library:** it solves absdu, invgray and parity of the hard 17, and 9 of the 107 held-out tasks. That is more of the hard 17 than learned, and fewer held-out tasks.
- **Random library:** one random draw (of 9) happened to contain the "x xor (x shr k)" fold concept and solved parity and invgray. Learned never found that concept.
- **Never solved by anyone:** popcount, reverse, clp2, flp2, clamp, med3.
- **Exploratory, after seeing numbers, one run:** requiring concepts of at least 3 ops gave 25 of 40, 2 hard tasks, and 7 of 107 held-out. It was not better.

**What it means:** The win over plain is real but small in kind. The learned concepts are extra 2-op blocks at cost 1, which a random library partly gives too. They do not transfer to the real bit tricks. The curriculum is random programs, so the concepts that recur are random pairs.

**Changes after seeing numbers:** My first run hit the memory wall (U8/B4/T3) in the library systems. Once you allowed more RAM I raised the caps for all systems and re-ran every one. Old results are in pc/oldcap. No pass line changed.

**Limits:**
- Numbers and bits only; text and list primitives not done.
- Concepts have at most 2 holes, so there are no 3-hole concepts (bsel or popcount-style steps).
- The held-out tasks come from the same random source as the curriculum.
- The curriculum train/validation split is not bit-reproducible (Python string hash). The evaluation is.
- Run-time learning of what primitives do is only commutativity, found by probing.

**Next ideas:**
1. Mine concepts from the engine's own cheap functions (up to 3 ops) instead of random task solutions, and allow 3 holes.
2. Make the gate pick tasks with real shared structure.
3. Add a branching penalty per concept and test against more random-library draws.

Drop this line if a structured curriculum plus 3-hole concepts still does no better than a random library.

I checked Idle priority and memory, left no processes running, and used under 1 MB of disk. I did not touch fork_az/work, e2e, pv4, the night folders, or the Lean kernel.

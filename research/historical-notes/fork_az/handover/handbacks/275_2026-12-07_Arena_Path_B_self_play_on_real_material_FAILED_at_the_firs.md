time: 2026-12-07T16:47:17.213Z
source: agent-accbae68e32cbb1ec.jsonl
(helper output, saved verbatim; not owner text)

Arena Path B (self-play on real material) FAILED at the first kill line. After round 1 the arena was no better than the frozen memory, so I stopped.

Pass lines are in fork_az/pb/PASS_LINES.md, written before any number. The full report is fork_az/pb/REPORT.md.

**Numbers (same 240 strict held-out real targets as night3/b, 20 examples each)**
- Frozen memory: 67 of 240 rebuilt (27.9%). Best single piece (find only): 62.
- After arena round 1: 66 of 240 (27.5%). That is -1 target, -0.4 points, with a 95% range over libraries of -1.9 to +0.9.
- The kill line was "round 1 gain <= +1 point", so it fired. I did not change it.
- Rounds 2 and 3, the random-library control and the shuffled-credit control were not run, because the kill rule says stop. So L1 (+5 points), L2 (beats random library) and L3 (beats shuffled credit) are all FAIL / not shown, not "partly".

**What the arena did in round 1**
- It made 396 proposals and the solver ran 250 times (2,212 s).
- 63 tasks were admitted (61 distinct new pieces): 31 pipes, 22 fallbacks, 10 small input/output changes.
- Rejected by the gate: 88 trivial, 80 solved by the cheap solver, 56 equal to an existing pool function.
- Admitted tasks used 106 different pool pieces, and no more than 3 tasks shared one. Only 6 of 63 found programs were text-identical to the hidden witness; the rest were look-alike substitutions.
- Gate on versus gate off (a separate diagnostic of 73 solver runs, different seed, no library change): with the gate off, 26 of 40 admitted tasks (65%) were trivial or already existing. With it on, 0 were. This matches the e3 finding.

**Why there was no gain**
- Only 7 of 240 targets chose a program that touches a new piece.
- One target was gained (is-decimal). Its program looks like luck, not a real rebuild.
- Two were lost (lodash mapKeys, b4a byteLength). The policy tie-break changed which equal-cost programs vote, and the vote then got 2–4% of the unseen inputs wrong.
- The new pieces are compositions the level-2 search could already find. They add 2.5% to a memory of 2,447. Finding still does all the work.

**Checks**
- Every new piece and success carries its provenance, including the hidden witness. For each target, only pieces and policy counts clear of its removed set were used. The leak check found 0 leaks in 22 library uses.
- This frozen baseline is slightly below night3/b (67 versus 72 for BUILD). I banned a fixed list of 249 slow functions so all conditions share the same set.
- The unseen test set is 1,232 inputs, not the ~1,400 in the brief; that is the real night2/b number.
- Hand check: the only gain is doubtful, so L4 (>= 70% of gains are not hidden copies) is not met. A hand check of the one gain is not meaningful.
- I did not read every success by eye, only the 3 changed targets.

**Limits**
- One seed and one round. The policy is only a tie-break; no learned guide net was tried.
- At this rate a 3-round library would be about 7% of memory, so +5 points is very unlikely from this loop.

**Proposal (untested)**
Drop "library from own successes" as the lever. The one thing that grew results in night3/b was more real functions (+2.7 points at the last doubling), and arena tasks do not add real functions.

**Safety and cleanup**
- Third-party code ran only under `node --permission` with no writes or child processes, a cleared environment and network blocked.
- Idle priority, 1 process at a time, RSS about 0.4–0.7 GB, outputs under 1 MB. None of my processes are left running.
- I did not touch e2e/, pv4/, night*/, the Lean kernel or Ilvera OS.

Files are in C:\Users\ilver\Desktop\AI\fork_az\pb\:
- REPORT.md
- PASS_LINES.md
- psearch.js
- drv.py
- analyze.py
- out\eval_frozen.jsonl
- out\eval_L1.jsonl
- out\arena_L_r1.json
- out\arena_L_r1_gateoff.json
- out\state_L.json

To rerun: `python prep.py; python drv.py eval frozen none none; python drv.py arena L 1 learned 3000 2700 250; python drv.py eval L1 L@1 learned; python analyze.py frozen L1`.

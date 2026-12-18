time: 2026-12-08T06:11:24.217Z
source: agent-af465b0126b9d0e70.jsonl
(helper output, saved verbatim; not owner text)

COMP1 finished. Full report: C:\Users\ilver\Desktop\AI\fork_az\guided\comp1\REPORT.md (pass lines: PASS_LINES.md in the same folder). All files are in comp1/; nothing else was changed.

RESULT: memory does NOT compound through new BUILD pieces. 240 experience tasks gave 13 new pieces. They changed 0 of 240 held-out targets at 2.4k and 5k.

Protocol as run:
- Experience stream: 240 real tasks from T3, whose libraries are disjoint from T1/T2. Four online waves of 60. Pieces from earlier waves were usable by later tasks.
- Eval: 120 T1 + 120 T2, fixed seed. Strict removal also applied to the new pieces.
- Controls: random real members (RVO), random stream tasks regardless of solve (RVE), and twin copies (TW). 5 picker draws each. Positive check: adding the target itself raises 13 to 56 of 60, so the code reacts to added pieces.

Per-step numbers:
- Experience tasks: 240. BUILD verified 26 (10.8%). The frozen BUILD alone verified 27.
- Solved only thanks to earlier new pieces: 0. Pieces made from pieces: 0.
- A single memory piece also solves it (dropped as a duplicate): 13. New pieces added: 13.
- "No single piece solves" (literal): 13 of 240 = 5.4% [3.2, 9.1]. But 9 of the 13 are constant text around x, such as "inject.db."+x. Real compositions: 4 (countWords, toSnakeCase, uncapitalize, reverseDigits), which is 1.7% [0.7, 4.2]. Hand check: 4 of 13 = 31% real.
- Single-piece level, 240-target subset at 2.4k: frozen, EXP, leak-test variant, RVO, RVE and TW are all 37.6. Every difference is +0.00 [0, 0].
- At 5k (3 memory draws): all arms are the same, except RVE +0.2 in one draw.
- BUILD level at 2.4k: F0 44, EXP 44, RVO 45, RVE 44. EXP - RVO = -1.
- BUILD at 5k: NOT RUN (about 1,000 s per target).

Pass lines:
- C1 FAIL (0, [0, 0]).
- C2 FAIL.
- C3 FAIL. There was no gain to defend, and the leak check itself is clean.
- C4 FAIL (31%).
- C5 FAIL (-1).
- C6: the literal count passes (13 of 240 = 5.4%), but real compositions are 1.7%. I do not claim a pass. The kill line was not hit literally, because the literal count was 13 and the real count was 4. I ran everything anyway.
- C7 (cache): no benefit. 60 tasks took 657 s without the cache and 972 s with it. The hit rate was 2.7%.

Extrapolation (not measured). The reference is about 0.008 targets per extra real piece from earlier work (k2).
- Needing +3 targets would take about 21,000 experience tasks [8,600 to 55,000] if only real compositions count.
- It would take about 6,700 [4,000 to 11,000] if every verified piece counts.
- This assumes experience pieces are as useful as random real members. The data here cannot test that.

Amendment: one amendment to PASS_LINES.md, written before any eval number. The second half of the leak test as first written deleted every possible gain by definition, so I replaced it with loose-relation deletion.

Limits:
- 13 pieces is a small sample.
- BUILD level had one draw.
- T2 is hard at 2.4k (5 of 120 solved by memory alone).

Process notes:
- I killed one stuck node/python pair of my own (comp1 only) and resumed from the saved files.
- A broad python kill was blocked by the permission system and not retried.
- A few waiters overlapped briefly; I stopped the extras.

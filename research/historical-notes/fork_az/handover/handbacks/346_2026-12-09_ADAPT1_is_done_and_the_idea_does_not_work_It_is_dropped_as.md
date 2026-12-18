time: 2026-12-09T00:51:05.364Z
source: agent-adb9cfb54f5524c96.jsonl
(helper output, saved verbatim; not owner text)

ADAPT1 is done and the idea does not work. It is dropped, as the pass lines say. Full report: C:\Users\ilver\Desktop\AI\fork_az\guided\adapt1\REPORT.md. The numbers are in analysis.txt and PASS_LINES.md was written before any number. I appended a line to MASTER.md section 6. Nothing outside adapt1/ was changed.

**Setup.** I copied the zero3 engine. The adapter is the 65 numbers of the guide's last layer. Every k nodes (2k, 5k or 10k) it takes a few logistic steps. Then the whole open frontier is re-scored.
- **Hits:** the 6 stored values closest in Hamming distance to the target, plus all the sub-terms they are built from. This definition is my proposal, not proven.
- **Guides:** LATE is the zero3 round-24 net (91 of 120 solved at sizes 13-14). EARLY is the zero3 round-1 net. The round-8 net was never saved, so EARLY stands in for it.
- **Test sets:** E is 60 tasks of sizes 9-11 with the EARLY guide. L is all 120 tasks of sizes 13-14 with the LATE guide. 60,000 nodes per task, 2 seeds.
- **Seeds:** on E the seed changes the task draw. On L the tasks are the same, so L seed 1 is a repeat, not new evidence.
- **Judge:** every solution was re-checked by the independent judge. 0 were bad.

**Results.** Intervals are paired bootstrap over tasks, 95%.

| Arm (seed 0 / seed 1) | Set E, weak guide (60 tasks, frozen solves 12 / 10) | Set L, strong guide (120 tasks, frozen solves 91) |
|---|---|---|
| TTT with true hits, best arm | +2 [-4,+8] / +6 [+1,+12] | -11 [-20,-2] at best, down to -32 |
| TTT with shuffled hits (control) | +8 / +8 | -55 |
| Surprise-triggered bigger step | -1 / +5 | -12 / -14 |
| Cheap kNN re-rank variant | up to +8 / +14 | -9 to -29 |
| Fixed distance-to-target bonus 0.1, no learning | +20 [+11,+28] / +24 [+15,+32] | +7 [-2,+16] |

- **P1 fails.** The best true-hit arm is +2 / +6 against the +10 line. Adding the distance bonus to TTT reaches +13 / +18, but the bonus alone is better.
- **P2 fails.** Every true-hit arm is worse than frozen at size 13-14.
- **P3 fails.** Shuffled hits do as well as true hits. TTT plus the distance bonus gives +13 / +17 with shuffled hits and +13 / +18 with true hits. The gain on the weak guide is a generic nudge, not hit learning.
- **P4, cost.** Adaptation takes 25-60% of wall time. That is about 7-13 µs per node against 4-5 µs frozen, and 20-30 µs for kNN with k=2k. All comparisons were at equal nodes, and it still loses. Timings were taken under other load on the PC, so only the ratios mean anything.
- **P5, carry-over.** With the weak guide the carried adapter solved 17/19 (seed 0) and 21/23 (seed 1) against frozen 12 and 10. But carrying an adapter trained on shuffled hits gave 25/24 and 21/28, so it is not the hits. With the strong guide the carried adapter solved 64-82 against 91 frozen. On the earlier size 9-10 band it scored 29-30, same as without the adapter, so I saw no forgetting.

**What hits look like.** Examples are in the report (examples.py, EARLY guide, size-10 tasks).
- They are mostly big near-miss programs, 40 or more ops, at Hamming distance 4-12 of 64 from the target.
- The guide already ranks them in the top 5-25% of stored values, so there is little surprise to learn from.
- The best distance often sticks at 4, 6 or 9 for the whole run.

**Side finding.** A fixed Hamming-distance-to-target bonus on the guide, with no learning, beats everything else. It gives about +20 to +24 of 60 on the weak guide and +7 of 120 on the strong one (interval -2 to +16, not clean). It is cheap and worth a proper test, for example on the zero3 HAND and mix comparison.

**Limits.**
- Only one trained net family was used.
- The grid was run on both seeds, with no separate confirmation split, so "best arm" picks are slightly optimistic. They still fail.
- Only last-layer adaptation was tried. No deeper fine-tuning, no Hebbian memory, and no other hit definitions.
- I did not use the zero5 C engine. The Python engine already ran about 1 s per task.

**Process.** I briefly had 4 of my own processes at once because a wait loop used `pgrep`, which is not installed here. I killed the extras at once and reran their steps. Other jobs on the PC were running at the same time. After that I stayed at 2 or fewer. No waiters were left running, RAM stayed small, and the C: drive had about 94 GB free.

Code is in adapt1/: ttt.py, run1.py, run2.py, examples.py, analyze1.py, res_*.json, carry_*.json, nets.npz.

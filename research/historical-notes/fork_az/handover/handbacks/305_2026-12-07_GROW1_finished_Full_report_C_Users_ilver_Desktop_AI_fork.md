time: 2026-12-07T23:11:31.349Z
source: agent-a71480d624ccec74b.jsonl
(helper output, saved verbatim; not owner text)

GROW1 finished. Full report: C:\Users\ilver\Desktop\AI\fork_az\guided\grow1\REPORT.md. All raw tables: results.md. Pass lines: PASS_LINES.md, written before any result.

VERDICT: The strict held-out rebuilt rate grows about linearly in log(memory). It gains +6 to +7 points per doubling up to 12.3k pieces. It is not exponential. The ceiling is 45.8% (any single piece that works), so the curve has to bend. A better picker adds about +5 points on top.

WHAT I BUILT
- A harness with its own read-only snapshot of the G2 store (12,395 distinct pieces: 2,447 old + 9,948 new). It uses strict removal, runs from stored outputs, and is resumable. There are 3 seeds of random subsets, and gaps use a paired bootstrap over libraries.
- T1 is the old 240 targets. T2 is a new second frozen set: 240 targets from 205 new-package libraries, with the same strict rules.
- One command: pipeline/grow_pipeline.py (README.md next to it).
- The snapshot has no 20k size yet, so the largest size is "all" (12.3k).

PICKER CURVES (T1, rebuilt %)
Sizes are 1.2k / 2.4k / 5k / 10k / all.
- find, shortest wins: 13.5 / 18.9 / 25.8 / 32.3 / 33.8
- vote: 13.8 / 19.7 / 27.3 / 34.3 / 36.2
- twin (3 extra judge questions where tied pieces disagree most): 14.4 / 21.7 / 29.2 / 35.7 / 37.9
- twin+vote, the best simple combination: 14.5 / 21.7 / 29.4 / 36.3 / 39.2
- adapt (same 20-question budget): 12.7 / - / 28.8 / 34.4 / 38.1
- twin+adapt+vote: 14.1 / - / 29.2 / 37.3 / 39.3

CONTROLS
- Shuffled example outputs: 1.7% on T1 (not 0) and 0.4% on T2.
- A random question instead of max-disagreement: same as find at "all", +0.5 at 5k. The max-disagreement choice is what helps.
- Same-size memory at 2.4k:
  - old pieces only: 26.0%
  - random mix: 18.9%
  - new pieces only: 12.1%
  New G2 pieces are much less useful per piece than the old pool.

PASS LINES
- P1 PASS. twin+vote beats find at the largest size by +5.4 [+2.8, +8.5]. All 3 seeds give +5.4, but at full memory the seed only changes which questions are sampled, so the seeds are not independent.
  - On T2 the gain at "all" is +2.5 [+0.4, +4.9].
  - On T2 at 5k it is +0.2 [-1.4, +2.0], so no gain there.
- P2 borderline PASS, by my own reading. 20 random new successes: 15 real, 5 flagged. Three are cousins or near copies (validator isFullWidth, to-constant-case, path join). Two are probe coincidences. That is 75%.
- P3 PASS. The last measured doubling (5k to 10k) gives +6.9 [+4.7, +9.1] for twin+vote. From 10k to all, which is only 0.3 of a doubling, find gains +1.5 and twin+vote +2.9.
- P4 right-context flag. TWIN, ADAPT and VOTE are useless or negative at 1.2k (intervals include 0) and clearly positive at 5k and above.

| component | 1.2k | 5k | all |
|---|---|---|---|
| TWIN | +1.0 [-0.2, +2.1] | +3.3 [+1.6, +5.1] | +4.2 [+1.9, +6.7] |
| ADAPT | -0.7 [-2.3, +0.7] | +3.0 [+1.1, +5.0] | +4.3 [+2.0, +7.0] |
| VOTE | +0.3 [-0.0, +0.7] | +1.5 [+0.6, +2.5] | +2.5 [+0.4, +5.0] |

  Averaged over the other pickers, the gains are about half of these, because they fix the same targets.
- P5 PASS. twin+vote loses 0 of the 81 targets that find solves at "all".

FALSE FRIENDS (your K1 point)
In my data, from 2.4k to all, find loses 5 targets and gains 46. twin+vote loses 5 and gains 47. So the picker does not remove false friends here. K1 saw more losses, probably because it includes python pieces and uses a different picker.

GROWTH FIT (95% by bootstrap over libraries)
- Slope per doubling over 2.4k to all: find 6.4 [4.1, 8.5]; twin+vote 7.3 [5.2, 9.3].
- Power law is rejected: it predicted 41.7 at all against a truth of 33.8.
- Saturating (ceiling fixed at 45.8%) fits best. Linear in log fits worse. With 7 points and a maximum of 12k, the data cannot separate them.
- Extrapolation for twin+vote at 24.6k pieces: 41-45. At 10x it is 45 (saturating) versus 60 (linear in log).
- These are not measured, because the memory does not exist yet. I think saturating near 43-46% is more likely unless new kinds of pieces are added.
- "Exponential" would need compounding: solved targets becoming new pieces that unlock more. Pieces here are copied real functions, so nothing compounds. I did not test a compounding loop.
- Packages versus units: same growth either way, since they move together.
- Plateau rule: not triggered, because the last doubling is still above +2. The 10k to all step is flatter.

NOT RUN (no number claimed)
- BUILD chains/glue at big sizes. Only the old result exists: BUILD 72 vs find 64 at 2.4k.
- Repair at big sizes. Old result: +1 target at 2.4k.
- K2 backward decomposition (no results exist).
- Learned library (pc, pe).
- MODEL1/2 frozen-model guesser.
- Embeddings tie-break.
The harness has no switches for these yet.

RESEARCH
- I read search summaries only, not full papers: Shao 2024 (trillion-token datastore, no saturation seen), Singh 2026 RAG scaling, a DreamCoder summary.
- The kNN-LM and RETRO fetches failed, so I did not read them.

LIMITS
- Everything runs on stored answers. TWIN uses 3 extra judge questions, drawn from 611 unused input columns, not the test inputs.
- The hand check is my own reading.
- I briefly ran two of my own processes against one cache file. All table cells that were used are present.

SAFETY
- Nothing was executed this run, because it uses stored outputs only. I did not touch G2's files or processes. No money was spent.
- I killed my own processes; none are running.

NEXT IDEAS
1. Add BUILD and repair as switches at 5k and 12k on a 60-target subset.
2. Targeted fetch of packages like the missing targets versus random fetch of the same size.
3. A false-friend filter (reject a twin that disagrees with a second near twin on a judge input) and stronger probes.

DROP THIS LINE IF
The next doubling (about 24k pieces) gives less than +2 points, or twin+vote falls below +2 over find at that size.

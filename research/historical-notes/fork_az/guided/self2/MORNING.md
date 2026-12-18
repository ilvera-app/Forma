# MORNING (SELF2, final, 12 rounds). Plain words.
- It trains in rounds: add outside pieces, try to make its own, test on 240 held-out targets (T1) and 240 from other repos (T2), audit.
- Result: rebuilt T1 went 17% -> 36% (memory 1,400 -> 10,200 pieces). T2 3% -> 9%.
- That is a straight line in log(memory): about +7 points per doubling. NOT exponential. It bends toward the ceiling (about 41-46%).
- Its own made items (macros): about 1 per round. They add NOTHING over random pieces of the same count. 18% of them are wrong on the audit (up to 47% with weaker checking).
- Need for outside knowledge: does NOT fall (aid index 0.9997).
- Learning speed falls, it does not rise: +3 points per round at first, +0.6 at the end.
- Six ideas tried (targeted fetch, frontier order, compounding macros, learned picker, gate fetch, diversity fetch): none passed. Two of them hurt.
- The strict ratchet rule would roll back 10 of 12 rounds because false friends always cost 4-6 targets. Rule needs a new design (your decision).
- Biggest lever seen: PICKING the right piece. Right piece exists for 43% of targets, we pick it for 35%.
Look at: REPORT.md (all pass lines), FINAL_ANALYSIS.md and rounds_norat_v2.md (tables).
T1 % by round (3-seed mean): 17.4 20.4 22.2 25.8 28.2 29.9 31.7 33.2 34.0 35.0 35.8 36.4

# COMP1 report (2026-12-08). Short, plain words. Pass lines: PASS_LINES.md (written first; one amendment, before any eval number).

## One line
NO compounding. 240 experience tasks gave 13 new pieces (only 4 are real compositions). They changed 0 of 240 held-out targets, at 2.4k and 5k, single-piece and BUILD level. All pass lines for the gain FAIL.

## What was run
- Experience stream: 240 real tasks from T3 (libraries disjoint from T1/T2), random order, 4 waves of 60. Online: pieces from earlier waves were usable by later tasks (relatives dropped). BUILD (night3/b search, 2 judge questions), full pair search, 45 s cap (never hit), memory 2.4k (2,153 alive executable pieces) minus the task's relatives.
- Verified = unseen inputs >= 99% / informative >= 95%. Verified pieces get a fingerprint run in the sandbox; behaviour-duplicates of memory are dropped.
- Eval: 120 T1 + 120 T2 (fixed random subset, seed 20261208), strict removal also for new pieces (rel matrix + base pieces). Arms: FROZEN, EXP, EXPL (leak test: also drops loose relatives), RVO (same count of random real T3 tasks not in the stream), RVE (same count of random stream tasks, solved or not), TW (twin copies of random pieces). 5 picker draws each (twin+vote). Sanity check: adding the target itself lifts 13 -> 56 of 60, so the code does react to added pieces.
- BUILD at eval time at 2.4k with F0/EXP/RVO/RVE (1 draw). BUILD at 5k: NOT RUN (about 1,000 s per target in G2; not feasible). 5k = single-piece level only, 3 memory draws.
- Node: node --permission, no writes/children, cleared env, no network. Priority BelowNormal, 2-3 node processes.

## Per-step table
| step | result |
|---|---|
| experience tasks | 240 |
| verified solved (BUILD) | 26 (10.8%); frozen BUILD alone: 27 |
| solved only thanks to earlier new pieces (compounding in stream) | 0 |
| single memory piece also solves (behaviour-duplicate, dropped) | 13 |
| new pieces added | 13 |
| of these "no single piece solves" (literal) | 13 of 240 = 5.4% [3.2, 9.1] |
| of these real compositions (hand check) | 4 = 1.7% of tasks [0.7, 4.2]; 9 of 13 are constant text around x ("inject.db."+x) |
| depth-3 pieces (pieces made from new pieces) | 0 |
| FIND 2.4k, 240 subset: FROZEN / EXP / EXPL / RVO / RVE / TW | 37.6 / 37.6 / 37.6 / 37.6 / 37.6 / 37.6 (T1 32.6, T2 5.0) |
| FIND 5k (3 memory draws) pooled | F 34.0/34.2/40.4; EXP same each; RVE +0.2 in one draw; others same |
| EXP - RVO, EXP - RVE, EXP - TW (2.4k) | +0.00 [0,0] each |
| BUILD 2.4k: F0 / EXP / RVO / RVE | 44 / 44 / 45 / 44 (T1 33/33/33/33, T2 11/11/12/11) |
| BUILD time | mean 13.5 s per eval target (3 conds), 11 s per experience task |
| cache (60 tasks, one process) | no cache 657 s; cache 972 s (slower, +48%); hit rate 2.7% (90.8M of 3.38G pair-input calls) |

## Pass lines
- C1 EXP - RVO >= +3 with interval > 0: FAIL (0, [0,0]).
- C2 EXP - RVE and EXP - TW >= +3: FAIL (0 and 0).
- C3 leak test: FAIL (nothing to defend: EXP = EXPL = frozen; no gained target exists). The leak check itself is clean: strict + loose removal change nothing.
- C4 hand check >= 70% real: FAIL, 4 of 13 = 31%. Real: countWords = count(parse(x)); toSnakeCase = snake(humanize(x)); uncapitalize = lowerFirst(trimcase(x)); reverseDigits = toInt(reverse(x)). The other 9 are text wrappers (e.g. "field:"+x, "mcp__pi__"+x, " "+x).
- C5 BUILD level EXP - RVO >= +3: FAIL (-1; EXP - F0 = 0).
- C6 composition-new >= 5% of tasks: literal count passes (13 of 240 = 5.4%), but it is not real: 9 of the 13 are constant wrappers. Real compositions are 1.7% = FAIL in spirit. I do not claim a pass. KILL line (<5 composition-new) not hit literally; real count 4 is below 5. I ran everything anyway.
- C7 cache: measured, no benefit (see table). Random tasks use different example inputs, so the same (pair, input) almost never repeats. The STORE1 idea only pays if a pair is evaluated on ALL inputs once (that costs ~30x more per pair); not tested.

## How many experience tasks would be needed (extrapolation, NOT measured)
Measured: 0 targets gained from 13 pieces, so no direct rate. Reference from earlier work (k2): about +20 targets of 240 per doubling of real memory (2.4k), i.e. about 0.008 targets per extra real piece. Experience pieces are at best as good as real members. +3 targets then needs about 360 useful pieces. Real compositions are 1.7% [0.7, 4.2] of tasks, so about 21,000 tasks [8,600 to 55,000]. If every verified piece counted (5.4% [3.2, 9.1]): about 6,700 tasks [4,000 to 11,000]. This assumes pieces are as useful as random real members and that rates stay flat; the data here (13 pieces, 0 effect) cannot test it.

## Honest reading
BUILD solves about 11% of fresh tasks, but most are tasks a single piece solves anyway, or constant text around x. Real new logic is about 1 task in 60. Those pieces are cousins of things already in memory, so held-out targets do not change. Nothing compounds, also not through new behaviours in the stream (0 of 26 solved thanks to earlier new pieces). Limits: 13 pieces is a small sample; BUILD at 5k not run; one draw at BUILD level; T2 is hard at 2.4k (5 of 120 solved by memory alone).

## Files (fork_az/guided/comp1/)
common.py, pc.py, asearch.js (BUILD worker: units, tcap, optional cache), train.py (waves; out/state.json = pieces + per-task log), evalfind.py + analyze.py (single piece), evalbuild.py + bres.py (BUILD level), cachebench.py. Nothing outside comp1/ was changed.

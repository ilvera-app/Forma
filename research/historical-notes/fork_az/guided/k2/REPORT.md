# K2: can the machine WRITE new logic? (backward decomposition) 2026-12-07/08

## Verdict in one line
FAIL on the pass lines (written first, PASS_LINES.md). Backward decomposition rebuilt 68 of 240 (BUILD 72, FIND 64; needed 82). It writes almost no new logic. Memory growth: oracle coverage grows about +20 targets per doubling (log-like, not linear, not exponential); compositions add about 9 of 240 and do not grow in my test (but my 2-chain search was cut by time on 153 of 240 targets, so "not decided").

## Research (what I really read, short)
READ (arXiv abstract pages only): ExeDec (execution decomposition: predict a sub-goal, run it, continue; better compositional generalisation), CrossBeam (learned bottom-up search policy over explored programs), LambdaBeam (builds lambdas for higher-order functions).
FROM MY OWN KNOWLEDGE, NOT RE-READ (labelled): FlashMeta/PROSE witness functions (invert an operator on the spec: given output, what must the input be), Escher/Myth (type+example directed, residual goals), Probe (weights learned from partial solutions), sketch/CEGIS (hole + counter-example loop), observational equivalence (bottom-up, drop programs with same outputs), DreamCoder/library learning (abstract common sub-programs into new pieces).
What I took: (1) residual spec: if f = h(g(x)) then h must fit table (g(x_i), y_i); (2) witness for structure: split input and output in step, pool the parts into one bigger table (data amplification); (3) case split by a predicate. Not built: learned policy (no GPU, no data), CEGIS asking new inputs (proposal below).

## What I built (fork_az/guided/k2/search_k2.js, run_k2.py)
Same 240 strict targets, 20 examples, same unseen inputs, same REBUILT rule, same sandbox (node --permission, no writes/children, cleared env, no network), Idle priority, 2 processes. Program must fit all 20 examples.
- residual chain: first piece g (any memory piece), residual table, then find piece h (2 stages); beam 40 x 120 then find (3 stages)
- structure: split x and y by separator pair (27 x 20 incl. camelCase, non-alphanumeric, chars), pooled part table, solve it by a piece, or by a piece for first part + one for the rest, or a character table (default: unchanged)
- case split: predicate (30 text features or any piece truthy/unchanged/throws), sides >= 3 examples, each solved (up to 3 stages)
- constant text before/after

## Results (strict 240, k = 20)
| | rebuilt |
|---|---|
| FIND (night3/b) | 64 |
| BUILD (night3/b) | 72 |
| K2 (this, voted answer) | 68 |
| K2 or BUILD | 81 |
K2 solved 9 that BUILD did not and lost 13 that BUILD solved (voting and time-limits differ). Mean 21 s per target.
- Pass line K1 (>= 82): FAIL (68; even the union is 81).
- Early kill (first ~60 targets, <= 1 target beyond BUILD+FIND): HIT. After 69 targets: 0. After all 240: 3 (291, 594, 621). I let the full run finish only because the growth question needed it.
- K2 hand check (20 K2-only wanted; only 9 exist): 7 are a single piece found by the vote (36 hypot, 192 entities.encode, 480/600 typebox sets, 636 btoa, 666 camelCase, 594 is-absolute): NOT compositions. 291 = chain of three escape-family pieces (twins/cousins). 621 = isPunctuator(toHexByte(x)) on a yes/no function that is almost always false: a coincidence. Real compositions: 0 of 9. FAIL (needs 70%).
- Controls K3 (forward-only at equal time, random decomposition, shuffled examples): NOT RUN because the early kill was hit first. No claim made about them. (Reference from night3/b: shuffled examples ~1%, random chains 59 of 240.)

## Which shapes can it write, which not (plain)
CAN (all small, seen): "piece P applied to a part of the input" (first char), "piece after piece" (2 steps), "if the text has X use P else Q", "apply P to every line / word". Of 240, composition correct where NO single piece is correct: 9 (3.8%, 95% range 4 to 16 targets). Hand look at those 9: about 4 real small tricks (jsonify.parse = json-buffer.parse(strnum(x)); iconv canonicalize = slug(camelCase(x)); isAlphanumerical = isAlphanumeric(first char); isDecimal = isNumber(first char)); the other 5 are coincidences on mostly-false yes/no targets, escape cousins, or a "map over lines" that is the same as the whole piece. Real about 4 of 9 = 44% (below 70%).
CANNOT: a new algorithm; anything where no memory piece is near (102 of 169 unsolved earlier, x1); edge-case differences between algorithms (12 of 23 near-piece cases); numbers/dates/colours given as text; anything needing state. The character table rule rebuilt nothing. Case split looks strong (59 correct) but 50+ of those are "if p then P else P'" where one piece already works: not new logic.
Why backward decomposition adds so little here: the residual for h still needs a memory piece that matches; a chain g then h exists in memory only if the two pieces exist. Backward only prunes the search (it makes depth 3 cheap), it does not create pieces. Depth 3 reached in 1 target.

## Growth question (coordinator): oracle coverage vs memory size
Oracle = some program in the memory subset is correct on unseen inputs (>= 99% all, >= 95% informative), picker ignored. Same 240 targets, strict removals (g2 prep, 82 removed per target). Single-piece oracle from the stored outputs of 12,559 pieces (g2/H.npy, A.npy), 20 random subsets per size, 95% interval = bootstrap over targets.
| memory | old pool only: oracle / picker | all (12.5k): oracle / picker |
|---|---|---|
| 150 | 19.8 (15-25) / 18.1 | |
| 300 | 33.2 (26-42) / 30.4 | 13.8 (10-17) / 12.2 |
| 600 | 48.4 (39-58) / 43.0 | 24.4 (19-31) / 21.6 |
| 1,200 | 63.7 (52-76) / 53.8 | 38.6 (30-47) / 31.4 |
| 2,400 | 77.0 (63-90) / 62.0 | 58.2 (47-69) / 46.0 |
| 5,000 | | 81.0 (69-93) / 59.2 |
| 10,000 | | 103.2 (89-117) / 76.7 |
| 12,559 | | 110.0 (94-125) / 81.0 |
(counts of targets out of 240; picker = most examples matched, shortest on ties, the g2 rule. K1's alert of 57 used another rule; with the g2 rule full memory gives 81. The picking rule matters a lot.)
Reading: gain per doubling is about +14 targets on old pieces (13, 15, 15, 13) and about +20 on the mixed 12k memory (11, 14, 20, 23, 22), then the last 1.26x gives +7. That is log-like growth (a fixed number of targets per doubling), not linear in pieces and not exponential. The gap oracle minus picker grows: 3, 5, 10, 15, 12, 22, 26, 29 targets. So at 12.5k pieces the picker leaves 29 targets (12%) on the table that exist in memory; this is the biggest lever I measured. Caveat: no leak hand check of the new pieces (G3 of g2) was done by me; some new pieces may be cousins of targets.
Composition oracle (my search, subset of old memory; the 600 run was started but starved of CPU by another job and killed, NOT measured). 167 targets in common for sizes 1,200 and 2,447 (same random subsets in my search and in numpy):
| size | single-piece oracle | composition correct (any kind) | composition correct where NO single piece is correct |
|---|---|---|---|
| 1,200 | 51/167 | 53/167 | 6/167 |
| 2,447 | 55/167 | 57/167 | 6/167 |
Full 240 at 2,447: single 77, any composition 80, composition-new 9 (4 to 16).
G-line (set before looking): composition-new must grow >= 2x faster than single AND be >= 10 targets at 2,447. Result: 6 -> 6 vs 51 -> 55, and 9 < 10: FAIL on the data I have. HONEST LIMITS: (1) my 2-chain search hit its 12-second cap on 153 of 240 targets at 2,447 pieces (47 of 167 at 1,200), so compositions are UNDERCOUNTED more at the larger size: "not decided" for those targets; (2) 3-stage search hit its cap on 125 of 240; (3) sizes 5k and 10k: NOT RUN (pairs N^2 ~ 100M, loading 12k pieces crashed g2's own BUILD at 12.5k); (4) only 2 sizes. So: no evidence that composition grows faster than single pieces; also no proof that it does not.

## Answer to "is growth super-linear?"
On what I measured: no. Single-piece oracle: log-like. Composition: small (about +3 to +4 points of 240) and flat from 1.2k to 2.4k, undecided beyond. The picker is the lever: oracle 110 vs picker 81 at 12.5k.

## Cost
Mean 21 s per target (cap 40 s; 3 stages hit the cap often), 2 workers, about 5 minutes load per process. Night2 BUILD took about the same per target. Slower under CPU contention (my Idle-priority processes got almost no CPU for 20+ minutes at the end).

## Next 3 ideas (proposals, untested)
1. Picker: ask 1 to 3 extra inputs where pieces that fit all 20 examples disagree (CEGIS-like, the exact best-question asker); target gap = oracle minus picker (29 of 240 at 12.5k, 15 at 2.4k; night3/b already got 60 -> 66 with 3 questions). This is the one lever that the data shows.
2. Library learning: store each verified composition (e.g. isAlphanumeric(firstChar)) as a new piece, so memory grows by products without N^2 search; test whether stored compositions raise the 2,447-piece oracle on held-out targets.
3. Widen what a piece can eat (numbers, lists, two arguments): 574 of 988 python functions were dead only for input type (K1) and class D targets give nothing on text; more reachable pieces and targets beat deeper search.
## Drop this line if
Another run with the full time budget (no cap hit), sizes 600 to 5,000, still shows composition-new below 10 of 240 and not growing; or a hand check of 20 composition-new targets finds under 70% real.

## Files (fork_az/guided/k2/)
PASS_LINES.md, search_k2.js (search), run_k2.py, box.js (sandbox copy), banned.json, score_k2.py, curve_k2.py (composition vs memory), oracle_single.py/.json (single oracle curves), hand_k2.py, quick.py, res_k2_*.jsonl (full 240), res_s1200_*.jsonl (167 targets), logs. No other folder changed. All my processes stopped.

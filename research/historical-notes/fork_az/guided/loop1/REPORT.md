# LOOP1 REPORT (2026-12-09). Loop combinator, search with it, learning the loop. Plain words.
Pass lines were written first: PASS_LINES.md. Code: lang.py (exact evaluators, DO schema, judges), dosearch.py (search with DO + C-free numpy engine), flat.py (flat control), induce.py (learning the loop), lists.py (non-bit families), run_p2/p3/p4/p4b/p5/p6.py. Logs: p2_*.log, p3_s*.log, p4_s*.log, p5_s*.log, p6.log, flat*.log.

## One line
With a loop (DO) in the language, flat search finds the "ladder" programs once, and the SAME small program is exactly right at widths 8, 16, 32, 64 (and up to 4096 in my own judge): 6 of the 8 hard tricks fall (invgray, parity, clp2, flp2, popcount with the loop; selnz with plain search at cost 5), reverse and absdu do not. The system also learns the loop from flat programs of widths 2, 4, 8 and gets 16..256 exact, BUT only when the flat programs come from a human-written generator (7 of 7 bit families, 6 of 6 list families). With flat programs the system found itself, learning works for 1 of 7 families. Reach then doubles each round for 12 rounds at constant cost, but that is because a constant-size loop program is checked, not because anything got cheaper: the hard part (finding the loop step) costs 2k to 5M nodes once.

## Pass lines (written first) and result
| Line | Needed | Got | Result |
|---|---|---|---|
| L2a hard tricks found by search with DO, width 8, same program exact at 16/32/64 (both judges), both seeds | >= 3 of 8 | 6 of 8: invgray, parity, flp2, clp2, popcount (loop, both seeds, widths 8/16/32/64) and selnz (flat part of the engine, cost 5, both seeds, no loop needed). rev: not found. absdu: not found | PASS |
| L2b nodes per task flat over searched width 8/16/32/64 | max/min <= 3 | ratio 1.00 (identical up to sample noise): the search space does not depend on width | PASS (by construction, see honesty) |
| L3a induction from widths 2,4,8 exact at 16,32,64 | >= 4 of 6 families | instances from the human-written generator: 7 of 7. Instances found by the system's own flat search (widths 2,4; width 8 is out of reach): 1 of 7 | PASS only with human-written instances; FAIL for self-found instances |
| L4 reach doubles >= 4 consecutive rounds at ~constant nodes | 4 rounds | V3 (given instances): 12 of 12 rounds for 7 families; V2 (own DO search, reuse): 12 rounds for 6 families (smear invgray parity flp2 clp2 popc) after 2-3 search rounds; V1 (only own flat search): 12 rounds for invgray, stalls at width 2-4 for the other 6 | PASS for V2/V3; V1 passes for 1 of 7 only |
| Part 5 >= 3 non-bit families induced | 3 | 6 of 6 (prefix sum, running max, all-reduce, bitonic merge, NTT butterflies mod 257, list reverse), n=16,32,64,128 | PASS (instances human-written) |
| Part 6 discovered vs hand-given formulas | same success | enumerated formulas 13/13 = hand library 13/13; no level index: 0/13 | PASS (details: aid table) |

## Controls (run before results)
- Wrong program (smear with shifts 1,2,3) is rejected by my judge AND pelib at widths 8 and 16.
- No generalisation: the width-8 flat program used at 16 and 32: wrong for 7 of 7 families.
- Random induction (random formula for every slot and the count, skeleton from data), 300 trials per family per seed, tested on 150 adversarial points at 16/32/64: smear 3 and 4 hits (idempotent: repeating the smear step many times is also correct), flp2 1 and 0 hits, all other families 0. So luck gives a correct program only where extra rounds are harmless.
- Induction from ONE width: from width 2: 0 of 7 (no repeating block); from width 4: 0 of 7 (6 wrong, popcount no block); from width 8: 6 of 7 correct (popcount wrong). This control does NOT fail at width 8: three levels (1,2,4) already fix the formula. From widths {2,4}: 0 of 7; from {4,8}: 7 of 7. So the "several widths" are only needed down to {4,8}; width 2 adds nothing.
- Flat search (no DO, same machine, per-width mask constants) stalls: table below.
- Judge sanity: the same code accepts the textbook programs at every width (sources.py self-test) and rejects the wrong ones.

## Part 2: search with DO (DO form: PRE ; DO(step, levels j=0..log2 w, order up or down) ; POST; level constants S, (1<<S)-1, FULL//((1<<S)+1) given)
Cost = number of operations in the program text (width independent). Nodes = grid evaluations + loop runs + post tests (all counted).
| task | cost (ops) | nodes at w=8 (seed 0 / seed 1) | w=16 | w=32 | w=64 | textbook flat ops at w=8 / 64 | found program |
|---|---|---|---|---|---|---|---|
| smear | 2 | 1,943 / 1,943 | same | same | same | 6 / 12 | a \|= a>>S |
| invgray (prefix xor) | 2 | 1,946 / 1,946 | same | same | same | 6 / 12 | a ^= a>>S |
| parity | 3 | 29,074 / 29,074 | same | same | same | 7 / 13 | a ^= a>>S; then &1 |
| flp2 | 4 | 1,355,662 / 1,355,696 | same | same | 1,355,696 / 1,355,458 | 8 / 14 | smear, then a ^ (a>>1) |
| clp2 | 4 | 1,106,406 / 1,106,436 | same | same | 1,106,436 / 1,106,226 | 8 / 14 | (x-1), smear, +1 |
| popcount | 4 | 5,057,737 / 5,057,907 | 5,058,227 / 5,058,595 | 5,058,295 / 5,058,553 | 5,058,077 / 5,057,297 | 11 / 17 | a = (a & M) + ((a>>S) & M), M = FULL//((1<<S)+1) |
| reverse | 5 expected (swap halves per level, found only by induction) | NOT found: 40,054,942 nodes (seed 0), cost 4 fully searched, cost-5 level not finished. A 150M-node run was stopped by me after about 42 minutes of CPU with no answer (no node count, so it counts for nothing) | | | | 15 / 30 | - |
| absdu | not loop-shaped (DO adds nothing) | flat engine at w=8: NOT found, 12M-budget (18.9M / 21.0M nodes used), cost 6 reached, textbook is 6 shared / 8 tree | | | | 6 shared | - |
| selnz | 5 (flat, no loop needed) | flat engine at w=6: FOUND, 11,995,611 / 12,414,449 nodes, y ^ ((y^z) & -(x<1)); pelib judge ok, generalises True, exhaustive at w=4 and w=6 | | | | 5 | - |
Every found program: exact (exhaustive at 8 and 16 bits, about 6000 random or boundary points (pelib) plus about 700 adversarial points at 32 and 64, both shift rules) in my judge and in fork_az/pe/pelib on the unrolled program: all True. Programs found by search are the same as the textbook ones (cost = textbook loop step), none cheaper.
Flat control (no DO), tree-cost search, nodes in millions (seed 0 / seed 1), "NO" = not found within the budget (12M-16M at w=2,4; 3M at w>=8):
| task | w=2 | w=4 | w=8 | w=16 | w=32 |
|---|---|---|---|---|---|
| smear | yes(0.0M)/yes(0.0M) | yes(10.4M)/yes(10.4M) | NO(3.0M)/NO(3.0M) | NO(3.2M)/- | NO(3.7M)/- |
| invgray | yes(0.0M)/yes(0.0M) | yes(10.4M)/yes(10.4M) | NO(3.0M)/NO(3.0M) | NO(3.2M)/- | NO(3.7M)/- |
| parity | yes(0.0M)/yes(0.0M) | yes(0.3M)/yes(0.3M) | NO(3.0M)/NO(3.0M) | NO(3.2M)/- | NO(3.7M)/- |
| flp2 | yes(0.0M)/yes(0.0M) | NO(16.3M)/NO(16.3M) | NO(3.0M)/NO(3.0M) | NO(3.2M)/- | NO(3.7M)/- |
| clp2 | yes(0.0M)/yes(0.0M) | NO(16.3M)/NO(16.3M) | NO(3.0M)/NO(3.0M) | NO(3.2M)/- | NO(3.7M)/- |
| popc | yes(0.0M)/yes(0.0M) | yes(8.9M)/yes(8.9M) | NO(3.0M)/NO(3.0M) | NO(3.2M)/- | NO(3.7M)/- |
| rev | yes(0.0M)/yes(0.0M) | NO(16.3M)/NO(16.3M) | NO(3.0M)/NO(3.0M) | NO(3.2M)/- | NO(3.7M)/- |
(w=16 and 32: seed 0 only; both seeds agree at w<=8.)
Flat search solves width 2 always, width 4 for smear/invgray/parity/popc (8-10M nodes; the flat width-4 programs are odd chains or width-4 tricks, e.g. parity at w=4 is ((3 - (x ^ (x<<2))) >> 1) >> 2), and nothing at width 8, 16, 32. The DO programs at width 8 cost 1.9k to 5M nodes and then work at every width.

## Part 3: learning the loop (fold + fit)
How it works: take the flat program, make it straight-line code, find a repeating block (start, length, count) whose operations and wiring repeat; the constants in the repeated slots become sequences; fit each slot (and the block count) by enumerating small formulas over (level j, log2 w = L, w, 0, 1, 2, FULL) with + - * << >> // (size <= 4), smallest first, so ALL given widths must agree. Then run the induced program at the next widths and judge exactly.
| family | induced program (width independent) | exact at 16, 32, 64 (+128, 256 own judge) |
|---|---|---|
| smear | DO L: a \|= a >> (1<<j) | yes, yes |
| invgray | a ^= a >> (1<<j) | yes |
| parity | DO L: a ^= a >> (w>>(j+1)); then &1 (descending shifts found) | yes |
| popcount | PRE: stage 1 (sub form); DO L-1: a = (a&M)+((a>>S)&M), S = 2<<j, M = F//(1+(1<<(2<<j))) | yes |
| reverse | DO L: swap-bit-groups with S = 1<<j, M = F//(1+(1<<S)) | yes |
| flp2 | smear loop, post a - (a>>1) | yes |
| clp2 | pre x-1, smear loop, post +1 | yes |
| popcount, classic textbook (last stage written differently) | no repeating block found: FAIL | no |
- Instances here come from a human-written generator (sources.py) = aid. Two seeds give identical results (the induction is deterministic; seeds only change test inputs).
- Self-found instances (flat search, widths 2 and 4, width 8 never reached): smear and parity and popcount stall at width 4 (flat search finds odd width-4 programs that do not repeat); flp2, clp2, reverse: flat search does not even reach width 4 in 16M nodes. invgray: the flat width-4 program is a chain x ^ ((x ^ ((x ^ (x>>1))>>1))>>1); the learner folds it with block count w-1 and shift 1 (a linear loop, w rounds) and it is exactly right up to width 4096. So 1 of 7.
- Hand library vs enumerated formulas: identical results (13 of 13 families both). No level index: 0 of 13.

## Part 4: self-driven ladder (AICc fits of log2(width) against round)
| variant | what the system gets | rounds solved (families) | nodes per round |
|---|---|---|---|
| V3 | flat instances at 2,4,8 from the generator (aid), then induced program checked at 16, 32, ... 4096 | 12 of 12 for 7 of 7 | rounds 4-12: 1 program check each |
| V2 | own DO search at width 2, 4, ...; reuse program if exact at next width, else search again | 12 of 12 for smear, invgray, parity, flp2, clp2, popcount | smear 264, 1943, then 1 x10; parity 174, 29050, then 1; flp2 4236, 1.31M, then 1; clp2 4236, 1.07M, then 1; popcount 384, 4.28M, 5.06M, then 1 |
| V1 | only flat search; learning from what it finds | invgray 12 of 12; smear 2, parity 2, popcount 2, flp2 1, clp2 1, reverse 1 | invgray: 89, 10.4M, then 1; others stall: 3M-16M nodes at the next width, no answer |
- In V2 the width-2 and width-4 programs found by search are often width-specific (popcount at width 4 is found with 4.3M nodes and fails at 8), so the loop has to re-search; the first general program appears at width 4 or 8.
- Fits: log2(width) = round exactly (slope 1.00): linear AICc -356, exponential -1, saturating -210: linear wins. In words: width doubles each round (exponential reach in rounds) at constant program size; "rounds" are cheap because one exact check replaces a search.
- Cost that is NOT constant: one check of width w costs time that grows with w (about w words of work per sample for the log-loop, and w^2 for the linear invgray loop); widths above 64 are checked on 250 sampled adversarial inputs, not exhaustively.

## Part 5: families outside bit tricks (list domain, values mod 257, lanes n = 2^k)
Ops given (aid): vadd vmax vmin vshift(d) perm_xor(d) compare-exchange ce(d) butterfly bfly(d) (twiddles inside) brev.
| family | induced loop (from n=2,4,8) | exact at n=16, 32, 64, 128 |
|---|---|---|
| prefix sum (Hillis-Steele) | a = a + shift(a, 1<<j) | yes |
| running max | a = max(a, shift(a, 1<<j)) | yes |
| all-reduce sum | a = a + perm_xor(a, 1<<j) | yes |
| bitonic merge (sorting network) | a = ce(a, w>>(j+1)) | yes |
| NTT butterflies mod 257 | pre brev; a = bfly(a, 1<<j) | yes |
| list reverse | a = perm_xor(a, 1<<j) | yes |
Checks: random + adversarial lists, not exhaustive (n lanes of 257 values). Controls: from n=8 alone 6 of 6 correct; from n=4 alone 0 of 6; from {2,4} 0 of 6. Instances human-written. Not done: full bitonic SORT (needs a nested loop), and search for these programs in the list language (only induction).

## Part 6: honest accounting (what is hand-given vs learned)
| piece | hand-given (aid) | learned / found |
|---|---|---|
| DO combinator: repeat a step over levels j = 0..L-1, ascending or descending | yes | no |
| level constants S=1<<j, low-ones mask, FULL//((1<<S)+1) in the search language | yes (search language) | in induction they are NOT given: found as formulas |
| op sets (shifts, and/or/xor/add/sub; list ops) | yes | no |
| which step (a \|= a>>S, popcount step, ...) | no | found by search (2k to 5M nodes) |
| pre/post parts (x-1, +1, &1, a^(a>>1)) | no | found by search |
| repeating structure in flat programs, count formula, slot formulas | formula vocabulary (leaves j L w 0 1 2 F; + - * << >> //) is given | block boundaries, counts, all slot formulas found from the data |
| flat instances at widths 2,4,8 | human-written generator for all 7+6 families | own flat search gives widths 2 and 4 for 4 of 7 families, odd programs, 1 of 7 learnable |
- Discovery test: enumerated formulas reproduce all 13 hand-library results (largest formula size 4 for popcount and reverse masks), hand library adds nothing; without the level index nothing works. The combinator itself (repeat with a changing parameter) is NOT invented: the fold step is a search over repeat schemes (start, block length, count) but its space is built around exactly that form. A different loop shape (nested loops, two indices) is not covered.
- Not done: nested loops (full bitonic sort, 2D), FFT with sign/permutation induced from data without a brev op, searching for the loop step in the list language, C engine (all Python/numpy; popcount search 4-5 minutes).

## Honest limits
- Nodes flat across width is by construction: the program space and the grid do not change with width. What is real: with DO the whole tower of widths costs the width-8 search once; without DO flat search does not reach width 8.
- Programs found equal the textbook loop steps; none is cheaper. Executed operations per run still grow like log w (or w for the linear loop): the loop shortens the TEXT, not the work.
- Exhaustive only at <= 16 bits; 32/64 random + adversarial (own judge and pe judge); wider only own judge on sampled inputs.
- Self-driven learning is the weak spot: flat search is too weak to hand the learner regular instances at width 8. The pass for part 3 is with human-written instances.
- Memory: the unfinished reverse run reached about 1.9 GB (seen-set capped at 12M entries; the stored-F table limited to cost <= 3 for reverse so it cannot use a post-step at cost 5; other searches store cost <= 4). Reverse is the one loop trick the search misses; the learner gets it from the flat instances.
- Resources: at most 2 of my processes at a time, BelowNormal priority, disk C well above 20 GB. Machine also had other agents' jobs running.

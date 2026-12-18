# M4c loop3 pass lines (written BEFORE the final runs; never changed)
Setup: loop3 = loop2 + (1) E27 inverse search (gated conditions, recursive branches, depth 5, bank 4) as a proposal/realise source inside the loop (root: before/after the whole realise; children: short try; "no cut left": longer try), (2) realiser time cut: realise budget divided by 1.3 (overrun), fail cache by table fingerprint (a failed table blocks every superset table, across rounds and counter-example rounds), open concepts ordered easiest first, realiser sees at most 20 rows (result checked on all rows), (3) 40 start rows, up to 12 counter-example rows per round, up to 14 rounds. Thinker1 child-table ranker NOT used (not built in time; see REPORT).
Settings are tuned ONLY on dev programs (every 5th toy_train program: d3-11 / d12-25 / e20-25) and on nothing of the final sets.
Final sets (same as loop2): big 40 (data1 test sizes 26-40), toy_heldout buckets h3-11 / h12-25 / h26-40 (24 programs each). Cap 45 s per program; big 40 also at 120 s. NEW: the 164 big test programs of E27 (data1 test, every 4th program, set "e164"), cap 45 s per program.
Reference: loop2 (same sets, saved in model/loop2/out/final_summary.txt): big40 16 (45 s), 18 (120 s); h3-11 22; h12-25 11; h26-40 9. E27: 56/164 (0 WRONG; 15 s per round, 10 rounds, no total cap).
Judge = same final judge (2000 fresh + edge sets vs hidden program).

L1  WRONG = 0 in every run of every set.
L2  big 40 at 45 s: loop3 built >= 20.
L3  e164 (164 programs, 45 s cap): loop3 built >= 56.
L4  NOT WORSE THAN LOOP2 ON ANY BUCKET (45 s): big40 >= 16, h3-11 >= 22, h12-25 >= 11, h26-40 >= 9.
L5  big 40 at 120 s built >= big 40 at 45 s.
Words: PASS only if met as written; otherwise FAIL. No "partly". Also reported (no pass line): mean seconds per program, how many built programs used the inverse source, fail-cache hits.

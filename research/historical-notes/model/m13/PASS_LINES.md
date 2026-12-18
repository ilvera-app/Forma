# M13 PASS_LINES (PROVEN MOVES INSIDE THE LOOP). Written BEFORE the final runs. Never changed after.
Setup. Two loops, each run twice back to back on this PC: MOVES=1 (proven moves on) and MOVES=0 (same code, moves off).
 - COMBINED = copy of loop3fix (hand cuts + hand inverse + learned head), dir m13/comb, tags C1 / C0, 3 processes.
 - LEARNED-ONLY = copy of thinker2 loop with LEARNED=1 INV=0 (hand cuts and hand inverse OFF, thinker server on), dir m13/lrn, tags L1 / L0, 2 loop processes + server.
Sets (same as before): big 40 (data1 test sizes 26-40) and toy_heldout buckets h3-11, h12-25, h26-40 (24 programs each), cap 45 s per program. Judge = the same final judge (2000 fresh + edge sets vs the hidden program).
What "moves on" means: (a) every final program is rewritten to its normal form with the proven move table (84 M12 moves + comm add/mul + map fusion; each step = one Lean theorem name); (b) the finished program is CERTIFIED equal to the spec program: same normal form by moves, else by the sound prover rules (Lean theorems EqClose.rule_*); a certified program skips the test rounds (no counter-example search); (c) map fusion as a decomposition (hard list concept -> two easy lambda concepts) when the realiser fails on a list concept.
"Full proof trail" of a built program = it is certified (kind same / moves / prover): equal to the spec by theorem steps only, no tests. The cuts of the loop are only checked on the table rows (tests), so they do NOT count as proof; a program that is only tested has NO full trail.

L1  WRONG = 0 in every run (4 sets x 2 loops x 2 arms = 16 runs).
L2  Built (right) with moves >= built without moves, on EACH of the 4 sets, for EACH loop (8 comparisons), both arms from this session.
L3  Full proof trail: >= 30% of the built programs (big40 + 3 buckets pooled) carry a full proof trail, for EACH loop (2 numbers).
L4  Soundness: 0 programs that were certified are judged WRONG; the move self-test (lib/test_moves.ts: every move on random typed instances + 653 real programs, exact compare) has 0 bad.
L5  Time: mean seconds per program with moves <= 1.10 x mean seconds without moves, pooled over the 4 sets, for EACH loop.
Also reported (no pass line): share by certificate kind, prover rules used, fusion wins (and a synthetic fusion set), examples of trails.
Words: PASS only if met as written; otherwise FAIL. No "partly".

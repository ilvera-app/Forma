# combo1 pass lines (smoke checks of the HARNESS; written BEFORE the final smoke runs; not changed afterwards)
Scope: the harness works and each part really does something. This is NOT a test of which architecture is better (that is the grid, later, with more CPU).
Smoke setup: 1 process, MS=8000 (short), first 6 programs of b1 (3-11) and b2 (12-25) per config; library signal: 10 programs of b3 (26-40), standard MS=20000, BUDGET=1500.
Noise: 1 program = 10 points on 10 programs. Differences of 1-2 programs are not a signal.

H1  Baseline reproduces scale1: config `scale1` (q3 questions, no cache, model W2D3) on the first 10 programs of b3 (the same fixed 40 big programs as scale1) builds within +-2 programs of what scale1's own W2D3 run built on the same 10 programs (read from scale1/results/W2D3_test_*.jsonl by name order), and 0 WRONG.
H2  Zero WRONG: in every smoke run of every config (all 9 configs x 2 benches, plus the library signal) the number of built-but-not-right programs is 0.
H3  Each part changes behaviour (a counter or a row differs from `base` on the smoke sample, not just a label):
    lib: library moves are produced for at least 3 of 12 b2 wishes and at least 5 of them pass the kernel check (dbg2.ts), and `libSolved` or `bankSolved` > 0 in a lib run.
    bu: `bankSolved` > 0 and more pieces in the bank than base (bankSolved of bu > 0 while base has 0).
    rev: `reviewK` > 0 in at least one program (a review round really ran) and the rows (checks or ms) differ from base.
    sketch / sketch_rev: rows carry the sketch info (rounds, h0, hEnd) and `sketch` (draft only, 0 review rounds) has different ms/checks than top-first `base`; sketch_rev runs at least one review round.
    val (placeholder) and val_learned: the checks column differs from base on at least one program.
    edge (questions): extraQ differs from `base` (more questions asked) on b1 or b2.
H4  Grid runner works: `node grid.ts` with 2 processes runs a 4-config factorial (mkfactorial L,R) on b1 with per=4 and writes all result files; `node summ.ts` prints the table and the interaction tables without error.
H5  Library is learned from TRAIN shards only: lib file says trainFiles = 16 and only train_*.prog.jsonl files are read (check in lib.ts); no test shard, no benchmark program is read by lib.ts.
H6  Library signal (first real look, 10 big programs, 1 process): "signal" only if lib built >= base built + 2 with 0 WRONG on both. Fewer: "no signal on 10 programs" (not a negative proof either). Reported as measured, never rounded.
H7  Benchmark file integrity: bench/b1..b4 each have 40 programs, sizes inside the bucket (3-11, 12-25, 26-40, 41-60), none from a data1 TRAIN shard (b1, b2, b4 = fresh seeds 31001-31004; b3 = data1 test seeds 9000+).
Verdict rule: harness "works" only if H1, H2, H3 (all parts), H4, H5, H7 pass. H6 is a measurement, not a harness line.

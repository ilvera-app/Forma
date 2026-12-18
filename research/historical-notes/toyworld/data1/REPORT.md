# data1: free training data from random core programs (2026-11-23)
(Written by a helper agent; saved by the main session because the helper could not write files.)

## Summary
1. toyworld/data1/: seeded generator, dead-part filter with repair, per-node wish + split label, replay check, both evaluators, independent verifier, controls, ambiguity sampler, stats.
2. Train: 248,080 records from 22,427 programs (sizes 3-25). Held-out test: 20,262 records from 653 programs (sizes 26-40, seeds 9000+, none shared). 292 MB.
3. Split check: 0 failures in the generator and 0 in an independent pass from the files (268,342 records, 205,804 child wishes replayed). 0 evaluator disagreements.
4. Dead parts: 0 found by the slow independent check on 2,322 sampled programs; planted dead parts caught 4/4.
5. Pass lines PASS 1, 2, 3, 5, 8, 9; FAIL 4, 6, 7 as written (lines not changed).
6. Lines 4 and 7 failed only on WALL time (PC shared; 32 processes on 8 cores). CPU time alone: 260 records/s per process, about 32 min CPU total.
7. Line 6 failed by 0.2 points (89.8% vs 90%): a flaw in the control (a NaN output "changed" to NaN), not a checker flaw.
8. Duplicate wishes 23.2% of train records (9.4% non-leaf); 3.6% of distinct wishes have two different ideas as labels.
9. Ambiguity (enumerator, lower bound): about 17% of non-leaf records of size 2-5 also have a correct split with another top idea.
10. About 916 MB per million records.

## Pass lines (out_final/passcheck.txt)
1 split check 0 failures PASS (0 and 0; 205,804 children checked, 39,458 forward-only, 0 no-witness). 2 evaluators 0 disagreements PASS. 3 sizes/counts/seeds PASS.
4 speed (wall) FAIL as written: 45 rec/s under contention (CPU alone 260 train, 42 test). 5 no dead parts PASS. 6 must-fail controls FAIL by 0.2 (C2 539/600; others 913/915, 600/600, 4/4, BADRULE 134 failures).
7 disk < 3 GB PASS (0.29), CPU < 60 min FAIL as written (wall-sum 157; CPU about 32). 8 every idea >= 100 times PASS (rarest get 0.07%). 9 enumerator re-finds true idea >= 95% PASS (96.4%).
Train shard 0 and test shard 0 re-run alone: byte-identical output (deterministic).

## Numbers
- Train mean program size 11.1 (1,830 programs at size 3 down to 229 at 25); test 26-40, mean 31. 52% of records are leaves (var 33%, lit 19%).
- Child wishes: exact 130,751; symbolic 58,183; forward-only by rule 26,182; forward because the inverse failed 10,537 (mostly edge inputs NaN/Infinity/0; mul gets a child wish only 2 of 19 times in the dev sample).
- Distinct wishes 190,535 of 248,080; test 32.5% duplicates; train/test overlap 0.
- Conflicts: 6,910 distinct wishes (3.6%) with 2+ idea labels (16,166 records).
- Ambiguity: 158 of 954 non-lambda records size 2-5 have another top idea meeting the wish (16.6%); 17 of 63 lambda records have a non-lambda alternative (e.g. lt/le at NaN, add/sub, not/lt, slice/sat). Lower bound.

## Example records (shortened)
1. add(1, y), both children exact: `{"id":"train_0-189","sc":[["x","num"],["y","num"]],"rt":"num","ex":[[[NaN,-0],1],[[Inf,0],1],...],"idea":"add","ch":[{"c":1,"k":"exact","es":[1,1,1,...]},{"c":2,"k":"exact","es":[0,0,1,-1,0.5,...]}]}`
2. mul, second child forward-only (inverse failed): `"idea":"mul","ch":[{"c":1,"k":"exact","es":[NaN,NaN,-Inf,-0,0,1,...]},{"c":2,"k":"forward","fb":1}]`
3. map (size 5): body gets one example per list element: `"idea":"map","ar":"e0","ch":[{"c":1,"k":"forward"},{"c":3,"k":"exact","nv":["e0","num"],"es":[[1,0,{a:0,b:"-"}],...]}]`

## TESTED vs PROPOSAL
- TESTED: everything above. A node's wish is the true table of the program on its own inputs (F1). Derived child wishes with don't-cares ($any) and conditions ($pred) are in the labels.
- PROPOSAL: train on derived wishes top-down (a child sees a don't-care wish, not the true table); boost rare ideas (get, and, or, let).

## Limits
Dead-part test = "no constant works on these 16 inputs" (test, not proof). Symbolic-child replay only checks a witness exists (partly circular). Forward-only children (15%) not replayed. Edge inputs make inverses fail more (4%). Ambiguity is a lower bound. Test sizes need tolerance 3 (1% yield). get/and/or rare. Timings in stats files are wall-clock under contention.

## Files and re-run (toyworld/data1/)
lib.ts, fast.ts, gen.ts, verify.ts, control.ts, ambig.ts, stats.ts, passcheck.ts, run.sh, FORMAT.md, PASS_LINES.md, run_final.log, out_final/ (train_0..15, test_0..15 .rec.jsonl/.prog.jsonl/.stats.json/.verify.json, summaries, control.txt, passcheck.txt), cpu_probe/.
`cd toyworld/data1; sh run.sh final`; `node passcheck.ts final`; one shard `node gen.ts out/x 42 5000 3 25` then `node verify.ts out/x 10`; controls `node control.ts out/x`, `BADRULE=1 node gen.ts out/bad 3 3000 3 25`.

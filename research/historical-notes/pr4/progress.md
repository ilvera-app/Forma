# PR4 progress
- 20:46 start. PROVEN 65 (official all1 table). Task 1: suncalc rerun (log pr4/out/sc1.log).
- Task 2 list (typed functions blocked by arrays, from e2e graphs): percentile validateInput (Vec<num> param, reduce+push),
  fast-diff remove_empty_tuples (Vec<Tup<num,str>> param, index loop+push), make_edit_splice (returns Nul<Vec<Option<Tup>>>, fixed 4-item array, needs Tup type only),
  ngeohash neighbor_int (Vec<num> read at index 0,1; also callee timeouts). Vec returns of fixed length: decode_bbox(_int), bboxes_int (other blockers: parse/timeout).
  So the array method can unlock at most ~3 now; most array use is blocked earlier, in the typing step (99 untyped).
- Plan: symbolic arrays = z3 sequences (input Vec<num> = Seq(F64) param, arrays changed in a loop = havoc'd Seq(JV)), JS reduce and Rust for-in rewritten to index loops, then the existing lockstep loop-invariant check (inv.py) with an EQ fact on the two arrays.
- 21:00 suncalc solarDayTransit: PROVEN in the rerun (cache). Waiting for the run end, then plants.
- pv4 note: with Vec params the 4 length-plans have no length literal, so paths of different lengths are compared -> never BOUNDED/PROVEN (seen on validateInput: "diff" from len 0 vs len 1).
- Built e2e/pv_pr4.py (symbolic arrays, reduce/for rewrites, array loop invariant, Rust clone = copy, assumption slicing). Tested via pr4/tools/dbg4.py (not hooked in yet so the running official suncalc run is not changed).
- pv4 soundness holes found (proposal fixes in pv_pr4): (1) inv.py checks only item COUNT of old heap objects in a loop step (a write of another value into an old object is missed); (2) rust3 clone()/to_vec() returns the same object (alias), not a copy.
- 21:23 hooked pv_pr4 into the real glue (pv_t4helpers, pv_glue SUBS, mind GLUE_SHA + retry of why-None UNKNOWNs; backups *_before_pr4_a). validateInput PROVEN in a debug run. Recheck of all PROVEN with the fixes started (pr4/out/recheck.jsonl).
- 21:33 suncalc run done: proven 21 -> 22 (solarDayTransit). PROVEN 66 by graphs. validateInput hand plants: h1 REFUTED, h2 UNKNOWN, h3 REFUTED (no PROVEN).
- vi_h4 (bug only for arrays with >6 errors; tests cannot see it): prover UNKNOWN (good, not PROVEN). Recheck worker 1 restarted.
- 21:55 validateInput plants: 7 random (5 REFUTED, 2 UNKNOWN), 4 hand (2 REFUTED, 2 UNKNOWN). None PROVEN. Official percentile run started (pr4/out/pc1.log).
- 21:56 official percentile run: proven 4 -> 5 (validateInput PROVEN by the array method). Graph count now 67.
- 22:31 recheck v1 (64 fns) found drops isTokenValid, diff_commonPrefix (timeouts) + assertValidOperator (import). Cause for isTokenValid: my F1 heap check compared z3 term IDs (ids of dropped terms are reused) -> false 'loop changes the heap'. Fixed (_Sig compares the terms). v1 results kept as pr4/out/recheck_v1_buggysig.jsonl; recheck redone as recheck.jsonl.
- 22:45 both pv4 holes shown REAL by demos (pr4/demo):
  loop_heap.py: A writes a[0]=i, B writes a[0]=i+1 in a loop (differ at n=1). Old pv4: loop invariant accepted, end check "equal, all inputs" = FALSE PROOF. With F1: refused.
  clone_alias.py: Rust `let mut b = a.to_vec(); b.push(1); a.to_vec()` on [5,6,7]. Old pv4 model: result has 4 items (wrong). With F2: 3 items (right).
- 23:12 solarDayTransit hand plants: h1 (None arm -1 ms) UNKNOWN, h2 (offset sign) REFUTED, h3 (offset ignored) UNKNOWN, h4 (match arms swapped = SAME program) PROVEN (equivalent: allowed). Recheck v2: only diff_commonPrefix dropped so far (goal timeouts); testing why (PR4 off / no-slice runs).
- 23:16 RECHECK v2 DONE: 66 of 67 still PROVEN with the fixes. Only fast-diff diff_commonPrefix -> UNKNOWN (solver timeout on 3 end goals). Cause test running.
- 23:28 cause of diff_commonPrefix drop = A6 slicing (no-slice run: PROVEN). A6 now only for Vec-param functions. Recheck v3 (final config) started; v2 kept as recheck_v2_slice.jsonl.
- 30.11 08:13 PC was asleep ~23:35-08:10: wall-clock limits broke. Killed the two hung commonPrefix runs; recheck rows made across the sleep are removed and redone.
- 08:44 RECHECK v3 FINAL: 67 of 67 PROVEN with F1+F2 (sleep-broken rows redone). solarDayTransit random plants so far: cos-sin REFUTED, asin-acos PROVEN = same program (it changes field dec of sun_coords; dec is never read in solarDayTransit's code; js_acos is pure).
- 30.11 13:30 PC slept again ~08:50-13:30 (not my doing). neighbor_int debug run killed (limits broken). solarDayTransit plants: minus-plus REFUTED.
- 30.11 14:0x solarDayTransit random plants: 5 REFUTED, 1 PROVEN (asin-acos = same program: field dec never read). DONE.
- FINAL: official table PROVEN 65 -> 67 (suncalc solarDayTransit, percentile validateInput). Recheck: 67/67 PROVEN with F1+F2.
  Not done: remove_empty_tuples (array of tuples), neighbor_int (callee timeouts; run broken by PC sleep), object-growing loops, task 4 timeouts.

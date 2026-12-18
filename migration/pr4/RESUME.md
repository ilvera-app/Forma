# PR4 resume notes (keep current)
Goal: e2e official PROVEN up honestly. Start: 65 (all1 table). Log: pr4/progress.md. Trust: pr4/TRUST_ADD.md.
## Code
- e2e/pv_pr4.py: soundness fixes F1 (loop heap check full content) F2 (Rust clone = copy); symbolic arrays A1-A4; A6 slicing speed-up.
  Hooked by e2e/pv_t4helpers.py (end of install), e2e/pv_glue.py SUBS (prep_js, inv also with Vec params), e2e/mind.py GLUE_SHA + retry of why-None UNKNOWN.
  Backups *_before_pr4_a.py. pv_pr3.py B5: unlifted import skipped (backup pv_pr3_before_pr4_a.py).
## Tools (pr4/tools)
- dbg4.py / dbg4c.py: debug prover call (P2REC full record; dbg4c logs every invariant check).
- recheck.py OUT W NW: rerun prover on every PROVEN in e2e graphs with the current glue -> pr4/out/recheck.jsonl (resumable).
- hand.sh: hand plants from pr4/hand/*.rs -> pr4/out/hand.log. Random plants: pr3/tools/plant.py.
## State
- 22:36: F1 heap check fixed (compare terms, not z3 ids). Full recheck v2 running: pr4/out/recheck.jsonl (2 workers). v1 (buggy) kept: recheck_v1_buggysig.jsonl.
- percentile official run: validateInput PROVEN (5/6). solarDayTransit hand plants: sd_h1 UNKNOWN; sd_h2..h4 running (pr4/out/hand.log).
- suncalc rerun (pr4/out/sc1.log): solarDayTransit PROVEN (cache, old glue) -> needs plants + recheck with new glue.
- validateInput PROVEN in debug run (array method). Plants running (pr4/out/plant_vi.log, pr4/out/hand.log).
- Recheck of all PROVEN running (worker 0 only; worker 1 stopped for CPU, resume: python pr4/tools/recheck.py pr4/out/recheck.jsonl 1 2).

## Final state (30.11 ~14:00)
- Official SUMMARY.md: PROVEN 67 of 181. Recheck v3 (final config): 67/67 PROVEN (pr4/out/recheck.jsonl).
- Plants: validateInput 11 (none PROVEN), solarDayTransit 10 (2 PROVEN, both shown to be the same program).
- Next ideas: neighbor_int (Vec read at 0/1 works; callees decode_int/encode_int time out), tuples in symbolic arrays (remove_empty_tuples,
  make_edit_splice needs Tup/Nul<Vec> types + Rust tuple parsing), object-growing loops, timeouts.
- PC went to sleep twice during the night: wall-clock limits break; rerun anything that timed out across a sleep.

# PR3 resume notes (keep current)

Goal: e2e official PROVEN 57 -> as many of 181 as possible. Census: census_run13.md. Pass lines: PASS_LINES.md. Log: progress.md.

## Where the code is
- type step = t4/ty1 (tprint.mjs printer, run.mjs driver). e2e reads t4/ty1/out/results.json + t4/gate/out/rejudge_ty1.json.
- prover = pv4 (unchanged on disk) through e2e/pv_glue.py (+ e2e/pv_t4helpers.py, e2e/pv_uni.py models).
- Backups: <file>_before_pr3_<step>.<ext>; results_before_pr3.json, rejudge_ty1_before_pr3.json = run13 state.

## Tools (pr3/tools)
- t4merge.sh FILTER LIB : rerun t4 type step for matching functions, merge into results.json, rejudge LIB, merge.
- dbg_glue.py OUTDIR <pv_glue args> : same prover call, dumps goals + loop-invariant result (debug only).

## State
- B1 (prover time limits) in progress: diff_commonPrefix loop invariant fails only by 8 s solver limit (checks are unsat without limit).
- B2 started: printer Boolean(x) (t4/ty1/tprint.mjs, backup tprint_before_pr3_b2.mjs). isEscaped now typed + judged clean (474 cases). Not proven yet.
- B1 fix built: e2e/pv_abs.py (string-observer abstraction, installed by pv_t4helpers.py), e2e/config.json longer limits
  (p2_timeout_s 2400, budget 7200/lib, p2_env INV_SECS=900 EQ_TOTAL=300), mind.py: GLUE_SHA includes pv_abs/pv_pr3, timeout UNKNOWNs retried.
  Backups: mind_before_pr3_b1.py, config_before_pr3_b1.json, pv_t4helpers_before_pr3_b1.py.
  diff_commonPrefix: PROVEN in a direct run (pr3/out/dbg_cp9.log, loop invariant 571 s).
- B2a: e2e/pv_pr3.py models re_replace (regex replace) as the JS-side unknown function; check pr3/tools/rechk.
- Official per-library runs started: pr3/tools/run_libs.sh runA strip-json-comments fast-diff content-type range-parser ngeohash suncalc
  (log pr3/out/runA.log). After it: plant-check every new PROVEN (pr3/tools/plant.py, with p2_env limits in env).
- 14:40: strip-json-comments stripWithWhitespace PROVEN, fast-diff diff_commonPrefix PROVEN (official per-lib runs). isEscaped UNKNOWN (1 goal timeout), commonSuffix UNKNOWN (5 goals timeout), commonOverlap_ time limit (RUN_SECS now 600 in config p2_env).
- Built B3 (pv_pr3.install_b3: URI functions, try-closure shape, Nul<T> return) and B4 (install_b4 replace-with-proven-callback, install_retest, install_reconst). Direct runs: querystringify decode/encode, jsonpointer untilde PROVEN.
- pr3/tools/queue1.sh: waits for runA, then runB (querystringify, jsonpointer), hand plants (pr3/out/hand.log), pv4-method plants (pr3/out/plants1.log, QDONE at end).
- 14:55: built B5 (cross-file literal import: t4/ty1/run.mjs + pv_pr3.install_import), B6 (printed helpers parseFloat/replace: tprint PR3_HELPERS + pv_pr3.install_b6, sha-locked), B7 (call-site specialisation in tprint walkCall + valueOf on num; extra recordings e2e/rec_extra/suncalc.* from pr3/tools/record_extra_pr3.mjs, backups *_before_pr3_b7.*).
  Direct PROVEN: compare-versions validate, tinyduration parseNum. Typed now: suncalc solarDayTransit, moonTransit (wait for runA suncalc).
  queue2.sh (compare-versions run + plants), queue3.sh (tinyduration run + plants) chained after queue1.
- mind.py retry rule now also retries BOUNDED and 'error' UNKNOWNs made by an older glue.
- 15:12: B8 built (tprint pr3_num_to_str_radix helper = V8 DoubleToRadixCString port; pv_pr3.install_b8 + s_to_upper/lower models). jsesc hexadecimal direct PROVEN. queue4.sh (jsesc run + plants) after queue3.
- config now p2_timeout_s 1500, INV_SECS 800 (runA was too slow at 2400).
- 17:50: official per-lib runs done for strip-json-comments, fast-diff, content-type, range-parser, suncalc, querystringify, jsonpointer, compare-versions, tinyduration, jsesc (ngeohash run stopped: timeouts). PROVEN 65 (count: python pr3/tools/count.py).
  Plants done: hand.log, plants1-4.log: no planted bug came out PROVEN.
- queue5 (commonPrefix hand plants) then queue6: full `bash e2e/migrate.sh all` -> pr3/out/run_all1.log (ALL1DONE at end).
- Removed 3 PR3 cache entries to force a retry with EQ_MS2=60000 (pr3/cache_removed/).
- Ideas not done (proposals): Vec params unbounded (symbolic arrays) - blocks most array functions; pow bit-exactness (FINDINGS 1); trimTabAndSpaces (split/map/join composite); ngeohash dict table parse.
- 20:45 FULL RUN all1 done: PROVEN 65 (+8: diff_commonPrefix, stripWithWhitespace, qs decode, qs encode, untilde, validate, parseNum, hexadecimal).
- NEXT: solarDayTransit still UNKNOWN ('=>' token bug in install_match, FIXED after the run: rerun `bash e2e/migrate.sh suncalc`, then plant it).
  moonTransit/getSetJ/refineMoonCross: engine time limit (RUN_SECS 600). ngeohash 4 int fns, content-type 3, range-parser parsePos, fast-diff commonSuffix/Overlap: solver limits.
  Big blockers left (proposals): Vec params unbounded (symbolic arrays), heap-growing loops, any-typed inputs (kind-of, jsesc, minimist), leb128 bn.js, Math.pow bit-exactness (FINDINGS.md 1).
- Waiters: use ONE waiter at a time (main's request).

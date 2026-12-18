# data_night: D1, the night data set (2026-11-25)
Real code READ as concepts, each at 8 blur levels (one fact, fuzzy to exact), plus fact items. Built for the final long training (G2/T1).

## Files
- out/train.jsonl (78,986 items), out/held.jsonl (7,250 items): one JSON item per line.
- out/groups.jsonl: one line per group (concept or fact); `levels` maps blur level 0..7 to the item id (shared = the same content was already an item of another group; twin_removed = removed from train because a held-out item has the same behaviour).
- out/stats_build.json, out/stats_final.json, out/spotcheck*.json: counts and the spot checks.
- VERSIONS.txt: 166 new repos (name, commit, url). repos_new/ = the source (read only, never installed). repos_excluded/ = arktype and typebox (hang on 20% of functions).
- py/ (builders), reader/ (copy of the real4 reader, changed only for paths and 2 workers), PASS_LINES.md, EXTRA_LINES.md.

## Item format (same field names as the factory items of gpu/lib/prep_fact.py: scope, out, rows[in,out]; NO `expr`)
```
{"id": "<group>@<blur>", "src": "real|law|rule|prim|r9", "set": "train|held", "repo": ..., "group": ..., "blur": 0..7,
 "kind": "fn|plain|shape|closure|callback|method|state|law|rule|prim|step", "scope": [[name, type],...], "out": type,
 "rows": [{"in": [wire,...], "out": wire}, ...],              // factory wire ($num, $rec, ...)
 "stmts": [{"text", "k", "label": "tested|proven|by-construction+tested", "origin": "read|derived", "type"?, "term"?, "evidence"?}],
 "file"?, "name"?, "nrows_full", "nstmts_full", "w": number of groups that had exactly this item}
```
Blur: L0 up to 40 rows + all statements; L1..L4 keep 80/60/40/20% of the rows and the weakest 80/60/45/30% of statements (nested subsets, so a true L0 gives true lower levels); L5 no rows, weakest 20%; L6 no rows, the 1-2 weakest statements; L7 only kind + types.
`term` = the statement as a checkable term (spec2.ts language). Derived facts are statements with origin "derived".
IMPORTANT for G2: the factory items are (table -> program `expr`). These items have NO program: the real functions are black boxes. G2/T1 needs a small reader for this format (not written here; gpu2 was not touched).

## Counts (final)
See REPORT.md for the table per source and blur level. Short: real concepts 13,664 (12,652 train / 1,012 held), laws 343, kept rules 446, primitives 53, r9 classes 124; items 86,236.

## Re-run
1. `bash` clone: `cat repos_list.txt repos_list2.txt | xargs -P2 -L1 ./clone.sh` (hashes go to VERSIONS.txt).
2. reader/model/real4/r1: `node extract.js; LIMIT=30 node run.ts; node build.ts`; r2: `node extract2.js; LIMIT=30 node run2.ts; bash build_loop.sh` (NODE_PATH=tsmeasure/tools/node_modules, TZ=UTC, Idle priority, 2 workers).
3. py/: `python -I assemble.py jobs`; `python -I node_run.py derive work/derive_jobs.json work/derived.jsonl <workdirs>`; `python -I assemble.py filterjobs`; `RECHECK_SEEDS=... RECHECK_N=400 python -I node_run.py recheck work/filter_jobs.json work/filter.jsonl <workdirs>`; `python -I assemble.py build`; `RECHECK_SEEDS=<new> python -I spotcheck.py`; `python -I report_stats.py`; `python -I validate.py`.

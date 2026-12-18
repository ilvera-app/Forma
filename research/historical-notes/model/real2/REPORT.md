# R2: widen READ: classes, callbacks, closures, any/union types -> concept graphs (2026-11-24 day)
(Written by a helper agent; saved by the main session. Main session read out/stats2.json (second fresh set: 27 refuted of 6,926; replay 9,128 cases, 0 bad) and checked merged_train.json (15 MB) / merged_heldout.json (4 MB).)

## Summary
1. +873 new REAL concept graphs (831 functions + 42 classes with 117 method sub-concepts); merged with R1: 1,535 train / 360 held-out graphs, split by file.
2. New kinds: callback functions 191, closures 190, any/union-typed 290, state objects/closures 82, classes 42.
3. 6,899 new statements (5,896 non-trivial), incl. new kinds: STATE statements over call sequences, callback-trace statements, "rejects" (which input shapes fail).
4. 0.39% refuted on a second fresh set (dropped); every table replays exactly (9,128 cases, 0 mismatches).
5. Classes read as STATE CONCEPTS (example es-toolkit Queue: "enqueue raises size by 1", "enqueue then dequeue restores size"); callbacks as recording stubs (flatMap: "callback called once per item, in order"); closures as curried tables (negate, once).
6. All new concepts are OPEN (no core realisation): the core set has no ideas for state, callbacks, closures yet.
7. Still unread: `this` outside classes (332), I/O, async, library-object parameters.

## Files (model/real2/)
PASS_LINES.md, GRAPH_FORMAT2.md, extract2.js, spec2.ts, mine2.ts, w2.ts, fnbox.ts, state.ts, probe2.ts, run2.ts, build2.ts, out/ (merged_train.json, merged_heldout.json, functions2.jsonl, stats2.json).
`node extract2.js`; `node run2.ts`; `TZ=UTC node --max-old-space-size=4000 build2.ts`.

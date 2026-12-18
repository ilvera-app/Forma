# PASS LINES for model/real2 (R2: widen READ), written 2026-11-24 BEFORE the final runs
Data: the same 10 repos as R1 (date-fns, ky, swr, trpc, zod, es-toolkit, remeda, radash, just, change-case). R2 only reads what R1 had to skip (R1-kept functions are not redone; their R1 graphs are merged in unchanged).
Black box: repo code is only RUN (single functions / classes as black boxes, no install scripts); the static pass only finds names, types and what must be linked.

Q1  MORE KEPT: at least +600 more functions become concept graphs (a class counts as 1 concept + 1 per method sub-concept that has at least one statement; functions counted one each). Reported by kind: class / method, callback function, closure, shape-probed (any/union), other (R1 reasons now lifted).
Q2  REFUTED: on a second fresh set (new seed, build2.ts) at most 1% of the statements that survive mining + first fresh check are refuted; refuted ones are dropped and the share is reported (statements of state concepts and function statements separately).
Q3  EVERY SKIP HAS A REASON: found = kept + skipped for the new records (classes + functions), skips grouped by reason, table adds up. A function R1 already kept is "kept in R1" (not a skip).
Q4  SPLIT BY FILE: same rule as R1 (hash of repo/file mod 5 = held-out); no file in both train and held-out; the merged files (R1 + R2) keep that.
Q5  EACH KEPT CONCEPT HAS AN EXACT TABLE (function: case table incl. callback traces; state concept: replayable call sequences) and the table replays exactly (0 mismatches on re-run; nondeterministic ones are skipped with that reason).
Q6  LOOK AT EXAMPLES: 3 examples read by eye (one class, one callback function, one closure) and described in plain words; 10 random statements and 10 random skips looked at by eye (numbers can be wrong).
Q7  NO SILENT DROPS: hanging functions are killed by the supervisor, retried once tame, then recorded as skips with the reason.
Q8  NEW STATEMENT KINDS ARE DOCUMENTED in GRAPH_FORMAT2.md and the graph files validate against it (every statement kind known, every concept id unique, every method concept has a parent).
Honest note: these are TESTED statements, not proofs; the cut (made-of / realised) of state and callback concepts is "open" (the core set has no state idea).

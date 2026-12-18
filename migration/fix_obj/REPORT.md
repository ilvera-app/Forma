# fix_obj: objects, properties, method calls (2026-11-23 night, 75-min blocker helper)
(Written by a helper agent; saved by the main session. Main session recounted results_all.json: 59 functions, RIGHT 24 (incl. isUrl, which the helper found WRONG by hand), WRONG 1, CANT 34.
HONEST COUNT: 23 right, 2 WRONG (isUrl, splitPair), 34 can't. The helper's report text said 22 / 35; the file says 23 / 34.)

## Summary
1. New core copy (lang.js) with general records, dicts, optional fields, ?., ??, set-as-new-value ({...o,k:v}), omit, in/hasOwn, Object.keys, 40+ string/list/number methods. Two evaluators agree on 400,000 cases.
2. Builder sees only inputs -> outputs; splits: record field by field, "same record with a few changed fields", field present only sometimes, optional result, map, filter, prefix/suffix strip.
3. 59 HAND-WRITTEN real-shaped functions (repo source not on disk): 23 right, 2 WRONG, 34 can't.
4. Both WRONG come from strings the input maker never produced ("http://", ":"): the check had a hole. Same lesson as fix_outer: inputs must include the original's own constants (found by probing).
5. Can't: mostly size 6 search limit / memory; fold and sort left out; constants like 18 not findable.
6. Not done: kernel check of the split rules.
Examples right: renameUser ({...o,user:{...o.user,name:n}}), deepOpt (o?.a?.b ?? -1), dropEmptyNick (a key present only sometimes).

## Files (fix_obj/)
lang.js, xcheck.js, build.js, funcs.js, run.js, res/, results_all.json.

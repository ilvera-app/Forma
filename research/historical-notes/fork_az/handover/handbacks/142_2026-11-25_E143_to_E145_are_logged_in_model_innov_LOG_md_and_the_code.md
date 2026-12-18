time: 2026-11-25T03:40:34.453Z
source: agent-a462bf931c075aafb.jsonl
(helper output, saved verbatim; not owner text)

E143 to E145 are logged in model/innov/LOG.md, and the code is in model/innov/e143/. Only about 12% of real concepts are expressible, about a third of the old "exact-checked" programs were trivial fits, and I did not run the op-adding fix. I stopped earlier than the 2-hour loop; the typed-subset result below is not yet a result.

**E143, why real concepts fail.** I took 300 random train real L0 concepts. The classifier is model/innov/e143/cause.py.
- 100 (33%) have no table at all (method state facts only).
- 75 (25%) pass class or instance values, or have a "cls" inside a union.
- 50 (17%) take any/union inputs with fewer than 8 typed rows. 11 (4%) are the same but have 8 or more typed rows.
- 10 (3%) take a function argument.
- 9 (3%) use a record or list type outside the 24 sorts.
- 7 (2%) output any.
- 1 has more than 6 params.
- 37 (12%) are expressible.
- Of those 37 (start net, K300 HR6): 5 exact-checked, 29 open, 3 error. The errors are a string-concat bug in realise.py on dict values.

Across all 10,326 train concepts, 6,793 have rows and 1,048 are expressible. Missing types by items blocked:

| Type | Items |
|---|---|
| union | 2753 |
| any | 2400 |
| empty record | 1118 |
| list<any> | 1096 |
| fn | 637 |
| instance | 514 |
| other record | 510 |
| map | 66 |

For missing operations I scanned the source of about 525 expressible functions, and the match for each operation is loose. The most common blockers among the unsolved ones:
- string concat or template strings, regex, bit ops, array methods and loops each appear in roughly 100 to 175.
- replace about 56, charCodeAt about 40, indexOf/includes about 38, Math.round/abs/min/max about 37.

The net vocabulary has no toLower, trim, split, indexOf or Math tokens at all, only the core ops.

**E145, killing trivial fits (your requested experiment).** I added an `inputs` option to the exact checker in e143/ts/exact.ts and wrote e143/e145.py. It builds aimed inputs from each function's own string literals, regex characters and number literals (plus or minus 1, times 2), spliced into its table rows.
- Run on t1/round1_final.jsonl, 44 of the 141 "exact-checked" programs (31%) are refuted by the real function. Examples: demodulize came out as identity, canBeEmpty as p0=="", matchesSlash as constant false.
- 48 survive, and 49 could not be tested because they have no string or number input to aim at.
- So the honest count is at most 97, not 141.

**E144, fixes.**
- **Typed subset:** for items with any/union params, keep only the rows that fit the 24 sorts and retype the item to that signature.
  - This adds 816 expressible items, which is +78% on top of the 1,048.
  - The realiser fits 429 of them (53%) to the table.
  - 357 of those are not identity or constant, but many are still trivial, for example `formatTrim = p0` and `constant = p0`.
  - None can be proven: filter_jobs excludes these functions, so there is no way to re-run them on the real function. They are table fits only.
  - Next step: build re-run jobs with sorts narrowed to the subset, then apply the E145 check before counting any of them.
- **Adding operations:** not run. It needs a decoder retrain, which is T1's lane. The ranked list of missing ops is in the E143 line.

**E145b, wild idea (proposal, not built).** Add a type-erased "dynamic value" sort with is_num / is_str / is_null guards, and treat FAIL rows as their own output class (does it fail? then the value). Real tables are built from mixed-type inputs and FAIL outputs, which the 24 fixed sorts cannot express.

**Top 3.**
1. Count at most 97 proven real programs, not 141. Run the E145 literal-aimed check on every future exact-checked label, and on the T1 pseudo-labels before using them as training data.
2. The main block is types, not operations. 33% of concepts have no table and 25% involve class values, so only about 12% of real concepts are expressible. Making the typed-subset items re-runnable would roughly double the checkable real set.
3. Missing string and regex ops matter next. Retrain the decoder with the r7 primitive tokens: toLower, trim, split, indexOf, replace, Math.round/abs/min/max.

Messages to main were sent after E143/E145 and after E144.

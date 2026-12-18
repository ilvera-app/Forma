# core1: core set v1, split rules, and 3 wish formats compared (2026-11-22)
(Written by a helper agent; saved by the main session because the helper could not write files.)

## Summary
1. CORE SET v1: 31 ideas over number, boolean, string, list, record, with JS meaning. Two evaluators: A by hand, B prints JavaScript run by node.
2. A and B agree on 400,000 cases (20,000 random programs). 6 of 6 must-fail controls caught.
3. SPLIT RULES for every idea. Over 31,885 (node, child) pairs the kernel check failed 0 times; bad-rule control failed it 2,483 times.
4. How a wish passes through one child: 60% plain examples, 24% needs a symbolic condition, 14% no inverse (only checked forward), 2% float inverse not found.
5. Formats compared on 180 hidden programs: F1 examples, F2 examples + properties, F3 a queryable reference. All PROPOSALS.
6. MAIN FINDING: all three lose intent at about the same rate for the same number of answers. At 64 answers 7.6% (F1) and 9.8% (F3) of built programs are wrong.
7. Almost all wrong results differ only on RARE inputs: NaN, Infinity, exactly 0.5, an exact boundary like 10.
8. F2 properties almost never helped (fixed 2, broke 0; only 36 of 180 programs had any property).
9. "Can't" grows with size: 3% small to 47% big (the plain enumerator's limit; always visible).
10. Pass lines 1, 2, 3, 4, 8 PASS; 5, 6, 7 FAIL. 0 built programs broke their own wish.

## The core set (31 ideas)
lit, var; let (sharing; builder leaves it out); add sub mul div mod neg (exact JS doubles); floor; lt le (numbers and strings, UTF-16 order); eq (=== on num/bool/str; NaN != NaN, -0 == 0);
not and or; if; cat; slen (UTF-16 units); slice (JS slice rules); sindex (indexOf); sat (charAt); list; llen; lget (total, with default); lcat; map, filter, fold (left to right); rec, get.
Left out of v1: number-to-string, sort, nested lists, state, async, outside world.

## Exact JSON format (for other helpers)
- program = {"params": [[name, type], ...], "ret": type, "body": expr}
- type = "num" | "bool" | "str" | {"list": type} | {"rec": [[field, type], ...]} (field order fixed)
- expr = ["lit", v] | ["var", name] | ["let", name, e, body] | [op, e1, e2, ...] (add sub mul div mod neg floor lt le eq not and or if cat slen slice sindex sat llen lget lcat; e.g. ["slice", s, i, j], ["lget", l, i, default])
  | ["list", elemType, e...] | ["map", l, x, body] | ["filter", l, x, body] | ["fold", l, init, acc, x, body] | ["rec", [[field, e], ...]] | ["get", r, field]
- value = JSON number (finite, not -0) or {"$num": "NaN"|"Infinity"|"-Infinity"|"-0"}; true/false; JSON string (UTF-16; lone surrogates as \ud800); [value...]; {"$rec": {field: value}}
- Example: {"params":[["l",{"list":"num"}],["s","str"]],"ret":{"list":{"rec":[["a","num"],["b","str"]]}},"body":["map",["filter",["var","l"],"x",["lt",["lit",0],["var","x"]]],"y",["rec",[["a",["div",["var","y"],["lit",2]]],["b",["slice",["var","s"],["lit",0],["var","y"]]]]]]}
  -> JS `v_l.filter((v_x) => (0 < v_x)).map((v_y) => ({"a": (v_y / 2), "b": v_s.slice(0, v_y)}))`; input [[3,{"$num":"-0"},{"$num":"NaN"},1.5],"h😀i"] -> [{"$rec":{"a":1.5,"b":"h😀"}},{"$rec":{"a":0.75,"b":"h"}}] in both evaluators.
- core.ts exports typeOf, evalA, toJS, compileB, same (Object.is for numbers, deep for lists/records), toJ/fromJ, genProg (seeded).

## Split rules (counts from 3,000 random programs)
| idea | child | rule | kind | original child meets derived wish |
|---|---|---|---|---|
| add, sub, mul, div | either | w = inverse, run forward; not exactly v -> fail | exact or fail (2-50% fail: NaN/Infinity/rounding) | 93-98% |
| neg, not | 1 | w = -v / !v | exact | 100% |
| mod | both | none | forward only | - |
| floor | 1 | floor(w) = v | symbolic | 100% |
| lt, le | either | w < b (or not) | symbolic | 100% |
| eq | either | true: w = b; false: w != b | exact / symbolic | 99.8% |
| and, or | either | other side true: w = v; else don't care | exact | 100% |
| if | cond/then/else | cond: which branch gives v; branch: v where taken, don't care elsewhere | exact | 100% |
| cat, lcat | either | strip known prefix/suffix or fail | exact | 100% |
| slen, llen | 1 | length = v | symbolic | 100% |
| slice | s / i,j | none / index in a set | forward only / symbolic | - / 100% |
| sindex | both | none | forward only | - |
| sat | s / i | char at i = v / index in a set | symbolic | 100% |
| list | each item | w = v[i] | exact | 100% |
| lget | default / list,index | v if out of range / w[i] = v, index in a set | exact / symbolic | 100% |
| map | body / list | one example per element / none | exact / forward only | 100% / - |
| filter | body / list | keep/drop per element / none | exact / forward only | 100% / - |
| fold | all 3 | none (in-between results hidden) | forward only | - |
| rec / get | field / record | w = v.field / record with that field = v | exact | 100% |
| let | body / bound value | same wish / none | exact / forward only | 100% / - |
- The split check never trusts the rule: it takes any value meeting each child wish (random for don't-care, 3 tries), runs the idea forward, needs the parent exactly. 0 failures on 31,885; control 2,483.
- No exact inverse (mod, sindex, fold, slice/map/filter list side, let bound value): child chosen from already-built pieces, node checked forward.

## Format comparison (PROPOSALS; 180 hidden programs seed 2, 60 each of sizes 3-5, 6-8, 9-12; bottom-up enumerator up to size 8, 400,000 candidates; "wrong" = accepted but differs on at least one of 2,000 fresh inputs)
| format / setting | built | right | WRONG | can't | wrong of built | answers (mean) | candidates (median/mean) | ms |
|---|---|---|---|---|---|---|---|---|
| F1 1 example | 87.8% | 40.0% | 47.8% | 12.2% | 54.4% | 1 | 730 / 59k | 406 |
| F1 4 | 77.2% | 54.4% | 22.8% | 22.8% | 29.5% | 4 | 9.9k / 103k | 686 |
| F1 16 | 75.0% | 61.1% | 13.9% | 25.0% | 18.5% | 16 | 11k / 114k | 1,702 |
| F1 64 | 73.3% | 67.8% | 5.6% | 26.7% | 7.6% | 64 | 12.7k / 123k | 5,567 |
| F2 4 + properties | 77.8% | 54.4% | 23.3% | 22.2% | 30.0% | 4 (+104 inputs w/o outputs) | 9.9k / 103k | 3,145 |
| F2 16 | 75.6% | 61.7% | 13.9% | 24.4% | 18.4% | 16 | 10.7k / 113k | 4,188 |
| F2 32 | 74.4% | 65.0% | 9.4% | 25.6% | 12.7% | 32 | 11.2k / 117k | 5,291 |
| F3 4 passes in a row | 78.9% | 55.6% | 23.3% | 21.1% | 29.6% | 5.6 queries | 8.4k / 100k | 425 |
| F3 16 | 75.6% | 60.6% | 15.0% | 24.4% | 19.9% | 15.8 | 10.9k / 117k | 507 |
| F3 64 | 73.9% | 66.7% | 7.2% | 26.1% | 9.8% | 55.7 | 12.8k / 133k | 652 |
Wrong of built at the top setting by size: small F1 1.7% / F3 6.9%; mid 9.3% both; big F1 16.1% / F3 15.6%. Full tables in results/final_run_log.txt.
- (a) Local exact check: F1 yes on the finite example table (exact only about listed inputs; only 60% of child wishes are plain examples). F2 symbolic part: of 5,335 (node, property) pairs 24.9% settled by the idea, 33.1% passed down, 42.0% no local rule (testing only); passed-down property true for the original child 93.9%. F3 never exact (checked only on queried inputs; following the old program's sub-parts would be a transpiler).
- (b) Lost rate about equal across formats; wrong results differ almost only on rare inputs. (c) None under 5% wrong overall even at 64 answers. (d) Search work similar; F3 cheaper per build but 1-30 rebuild rounds.

## Real examples
- Hidden eq(n, n): F1/64 and F3/64 built `true`; differ only at n = NaN.
- Hidden lt(y, 0.5): F3/64 built lt(y, 1) (88 queries); differ only for y in [0.5, 1).
- Hidden if(le(10, x), [x], []): F1/64 built filter([x], el => lt(10, x)); wrong at exactly x = 10.
- Hidden fold(l, false, (a, x) => eq(0.5, x)) ("last element is 0.5"): F1/64 built `false`.
- Hidden map(lcat(l, l), x => div(x, x)) (dev): F1 with 2 examples built map(lcat(l,l), el => 1); wrong with NaN or 0 in the list.
- Right: lcat([], map(l, x => {a: 3, b: x})) -> map(l, el => {a: 3, b: el}); [n, n] -> lcat([n], [n]).

## Pass lines (written before the final runs)
1 PASS (A vs B 0 of 400,000; JSON round trip 0; 6/6 controls; note: Object.is control crashed on the first final run due to a broken regex, replaced by a tree-based print, re-ran, caught 18).
2 PASS (0 kernel-check failures; control 2,483; every rule-bearing idea used >= 128 times). 3 PASS (0 built programs fail their own wish). 4 PASS (rows add up).
5 FAIL barely (F2 worse than F1 only at N=4: 30.0% vs 29.5%; head to head F2 fixed 2, broke 0). 6 FAIL (F3/64 9.8% vs line 2%). 7 FAIL (F1/64 7.6% vs line 5%). 8 PASS (11 minutes on 14 processes).

## TESTED vs PROPOSAL
- TESTED: core set + both evaluators; split rules + kernel check; property-transfer table; all format numbers (CPU, these seeds).
- PROPOSAL: which format; none fixes the rare-input problem alone. Likely fix: add edge values (NaN, -0, Infinity, boundaries next to the program's constants) to chosen inputs in F1 or F3 (untested). F2 with richer properties. Learned splitting on this core set.

## Honest limits
- Hidden programs random, often redundant (e.g. if(false, r, r)). Builder plain enumerator (size 8, lambda bodies up to 3, no let): many "can't" are its limit.
- "Right" = same on 2,000 fresh inputs (test, not proof). F2 properties found by testing the hidden program 300 times. F3 queries random inputs only (does not pick inputs that tell candidates apart).
- Evaluator A uses JS's own number operators, so independent of B only for strings, lists, records, slicing, index rules. Builder literals = generator literals (small advantage).

## Files (toyworld/core1/) and re-run
core.ts, crosscheck.ts, split.ts (BADRULE=1 control), proptransfer.ts, enumerate.ts, formats.ts, summarize.ts, run.sh, PASS_LINES.md, results/ (final_crosscheck.txt, final_split.txt, final_split_badrule.txt, final_proptransfer.txt, final_run_log.txt, final_*.jsonl, dev_*).
`node crosscheck.ts 20000 20 1`; `node split.ts 3000 5`; `BADRULE=1 node split.ts 3000 5`; `node proptransfer.ts 2000 9`; `CAP=400000 SMAX=8 sh run.sh final 60 2 14`.

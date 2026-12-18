time: 2026-11-22T22:36:17.728Z
source: agent-a6a903debeb35e896.jsonl
(helper output, saved verbatim; not owner text)

## core1: core set v1, split rules, and 3 wish formats compared

### Summary
1. CORE SET v1 is built: 31 ideas over number, boolean, string, list and record, with JS meaning. It has two evaluators: A is written by hand, B prints JavaScript and node runs it.
2. A and B agree on 400,000 cases (20,000 random programs). All 6 must-fail controls were caught.
3. SPLIT RULES exist for every idea. Over 31,885 (node, child) pairs the kernel check failed 0 times. The bad-rule control failed it 2,483 times, so the check works.
4. How a wish passes down through one child: 60% plain examples, 24% needs a symbolic condition, 14% has no inverse (only checked forward), 2% float inverse not found.
5. Formats compared on 180 hidden programs: F1 examples, F2 examples + properties, F3 a reference you can query. All three are PROPOSALS.
6. Main finding: all three formats lose intent at about the same rate, if they get the same number of answers. At 64 answers, 7.6% (F1) and 9.8% (F3) of built programs are wrong.
7. Almost all wrong results differ only on rare inputs: NaN, Infinity, exactly 0.5, an exact boundary like 10. Random examples or random queries rarely hit these.
8. The properties in F2 almost never helped. They fixed 2 cases and broke 0, and only 36 of 180 programs had any property.
9. "Can't" grows with size: 3% of small programs, 47% of big ones, at the top settings. That is the plain enumerator's limit, and it is always visible.
10. Pass lines: 1, 2, 3, 4 and 8 PASS. 5, 6 and 7 (the guesses) FAIL. 0 built programs broke their own wish.

### The core set (31 ideas, one reason each)
- `lit`, `var`: constants and inputs are needed by everything.
- `let`: names a value once (sharing). It adds no power, so the builder leaves it out.
- `add sub mul div mod neg`: the JS number operations, exact on doubles (-0, NaN, Infinity included).
- `floor`: whole-number steps (paging, indexes). Without it many real functions can't be written.
- `lt le`: order, on numbers and on strings (UTF-16 code-unit order).
- `eq`: `===` on number, boolean, string. NaN is not equal to NaN; -0 equals 0.
- `not and or`: boolean logic (always total, so the order of evaluation does not matter).
- `if`: choice; it is the main way a wish gets split.
- `cat`: join strings.
- `slen`: string length in UTF-16 units (emoji = 2).
- `slice`: JS `slice` (negative indexes, NaN becomes 0, clamped to the ends).
- `sindex`: JS `indexOf` (finding text).
- `sat`: JS `charAt` (out of range gives "").
- `list`: write a list out.
- `llen`: list length.
- `lget`: `l[i]` with a default. It is total: a non-integer or out-of-range index gives the default, so there is no runtime failure.
- `lcat`: join lists.
- `map`, `filter`, `fold`: the three list loops (fold goes left to right).
- `rec`, `get`: records with fixed fields, made and read.

Left out on purpose in v1: number-to-string (JS shortest printing is hard to write exactly by hand), sort, nested lists, state, async and the outside world.

### Exact JSON format (for other helpers)
- **program** = `{"params": [[name, type], ...], "ret": type, "body": expr}`
- **type** = `"num"` | `"bool"` | `"str"` | `{"list": type}` | `{"rec": [[field, type], ...]}`. Field order is fixed. Tests use one record type, `{"rec":[["a","num"],["b","str"]]}`.
- **expr** = a JSON array, `["idea", ...]`:
  - `["lit", v]`: number, boolean or string only.
  - `["var", name]`, `["let", name, e, body]`.
  - `[op, e1, e2, ...]` for add sub mul div mod neg floor lt le eq not and or if cat slen slice sindex sat llen lget lcat. For example `["slice", s, i, j]` and `["lget", l, i, default]`.
  - `["list", elemType, e...]`. The element type is written out so an empty list has a type.
  - `["map", l, x, body]`, `["filter", l, x, body]`, `["fold", l, init, acc, x, body]`.
  - `["rec", [[field, e], ...]]`, `["get", r, field]`.
- **value** =
  - a JSON number (finite, not -0), or `{"$num": "NaN" | "Infinity" | "-Infinity" | "-0"}`
  - `true` / `false`
  - a JSON string (UTF-16; lone surrogates written as `\ud800`)
  - `[value...]`
  - `{"$rec": {field: value}}`
- Example program:
  ```
  {"params":[["l",{"list":"num"}],["s","str"]],"ret":{"list":{"rec":[["a","num"],["b","str"]]}},
   "body":["map",["filter",["var","l"],"x",["lt",["lit",0],["var","x"]]],"y",["rec",[["a",["div",["var","y"],["lit",2]]],["b",["slice",["var","s"],["lit",0],["var","y"]]]]]]}
  ```
  - Printed JS: `v_l.filter((v_x) => (0 < v_x)).map((v_y) => ({"a": (v_y / 2), "b": v_s.slice(0, v_y)}))`
  - Input `[[3,{"$num":"-0"},{"$num":"NaN"},1.5],"h😀i"]` gives `[{"$rec":{"a":1.5,"b":"h😀"}},{"$rec":{"a":0.75,"b":"h"}}]` in both evaluators. `slice(s,0,1.5)` = "h": the index is cut to 1 and counts UTF-16 units.
- Code: `core.ts` exports `typeOf` (type check), `evalA`, `toJS`, `compileB`, `same` (exact equality: Object.is for numbers, deep for lists and records), `toJ`/`fromJ` (wire JSON), and `genProg` (seeded generator).

### Split rules table
How a wish passes to each child when the other children are already known. All counts come from 3,000 random programs.

| idea | child | rule | kind | original child meets the derived wish |
|---|---|---|---|---|
| add, sub, mul, div | either | w = inverse (for example v - a), then run forward; if it does not give v exactly, "fail" | exact, or fail (2-50% fail, from NaN/Infinity/rounding) | 93-98% (floats have several valid w; the rule picks one) |
| neg, not | 1 | w = -v / !v | exact | 100% |
| mod | both | none | forward only | - |
| floor | 1 | floor(w) = v | symbolic | 100% |
| lt, le | either | w < b (or not) | symbolic | 100% |
| eq | either | true: w = b; false: w != b | exact on true, symbolic on false (72%) | 99.8% |
| and, or | either | other side true: w = v; else don't care (or fail) | exact | 100% |
| if | cond / then / else | cond: which branch gives v; branch: v where it is taken, don't care elsewhere | exact | 100% |
| cat, lcat | either | strip the known prefix or suffix, or fail | exact | 100% |
| slen, llen | 1 | length = v | symbolic | 100% |
| slice | s | none | forward only | - |
| slice | i, j | index in a set | symbolic | 100% |
| sindex | both | none | forward only | - |
| sat | s / i | character at i = v / index in a set | symbolic | 100% |
| list | each item | w = v[i] (length must match) | exact | 100% |
| lget | default | v if index out of range, else don't care | exact | 100% |
| lget | list, index | w[i] = v / index in a set | symbolic | 100% |
| map | body | one example per element: x -> v[i] | exact (new example table) | 100% |
| map | list | none | forward only | - |
| filter | body | keep / drop per element (greedy match) | exact | 100% |
| filter | list | none | forward only | - |
| fold | all 3 | none: the in-between results are hidden | forward only | - |
| rec | field | w = v.field | exact | 100% |
| get | record | record with that field = v, other fields don't care | exact | 100% |
| let | body | same wish, more names | exact | 100% |
| let | bound value | none | forward only | - |

- The split check never trusts the rule. It takes any value that meets each child wish (a random one for don't-care, 3 tries), runs the idea forward, and needs the parent value exactly.
- Result: 0 failures on 31,885 pairs. The control (rules without that check: if-branches swapped, lcat keeping the wrong end, add without the forward check) gave 2,483 failures.
- No exact inverse (mod, sindex, fold, slice/map/filter on the list side, let's bound value): the child must be chosen from pieces already built, and the node is checked forward.

### Format comparison (all PROPOSALS)
- Setup: 180 hidden programs, seed 2 (60 each of sizes 3-5, 6-8, 9-12).
- Builder: a plain bottom-up enumerator, smallest program first, up to size 8 and 400,000 candidates.
- "Wrong" (lost) = accepted, but different from the hidden program on at least one of 2,000 fresh inputs.

| format / setting | built | right | WRONG | can't | wrong of built | answers used (mean) | candidates (median / mean) | ms (mean) |
|---|---|---|---|---|---|---|---|---|
| F1 1 example | 87.8% | 40.0% | 47.8% | 12.2% | 54.4% | 1 | 730 / 59k | 406 |
| F1 4 | 77.2% | 54.4% | 22.8% | 22.8% | 29.5% | 4 | 9.9k / 103k | 686 |
| F1 16 | 75.0% | 61.1% | 13.9% | 25.0% | 18.5% | 16 | 11k / 114k | 1,702 |
| F1 64 | 73.3% | 67.8% | 5.6% | 26.7% | 7.6% | 64 | 12.7k / 123k | 5,567 |
| F2 4 + properties | 77.8% | 54.4% | 23.3% | 22.2% | 30.0% | 4 (+104 inputs without outputs) | 9.9k / 103k | 3,145 |
| F2 16 | 75.6% | 61.7% | 13.9% | 24.4% | 18.4% | 16 | 10.7k / 113k | 4,188 |
| F2 32 | 74.4% | 65.0% | 9.4% | 25.6% | 12.7% | 32 | 11.2k / 117k | 5,291 |
| F3 4 passes in a row | 78.9% | 55.6% | 23.3% | 21.1% | 29.6% | 5.6 queries | 8.4k / 100k | 425 |
| F3 16 | 75.6% | 60.6% | 15.0% | 24.4% | 19.9% | 15.8 | 10.9k / 117k | 507 |
| F3 64 | 73.9% | 66.7% | 7.2% | 26.1% | 9.8% | 55.7 | 12.8k / 133k | 652 |

Wrong of built at the top setting, by size:
- small: F1/64 1.7%, F3/64 6.9%
- mid: 9.3% for both
- big: F1/64 16.1%, F3/64 15.6%

The full per-size tables (all settings) are in `results/final_run_log.txt`.

**(a) Can a split be checked locally and exactly?**
- **F1:** yes, on the finite example table: the check ran 31,885 times with 0 failures. But it is exact only about the listed inputs, and only 60% of child wishes can be said as plain examples.
- **F2:**
  - The examples part is the same as F1.
  - The symbolic part goes down through a fixed table of rules. Over 5,335 (inner node, true property) pairs: 24.9% are settled by the idea itself (e.g. llen is always an integer >= 0), 33.1% are passed to a child, and 42.0% have NO local rule, so only testing can check them.
  - When a property is passed down, the original child really had it 93.9% of the time. Otherwise the rule asks for more than needed.
  - "Does not use parameter q" passes down exactly at every node, by syntax.
- **F3:** never exact. A child "oracle" can be built per query using the same inverses as F1, but it is checked only on the inputs you query. Following the old program's own sub-parts would make it a transpiler.

**(b) Lost rate.** See the table. At the same number of answers, F1 is about equal to F3, and F2 is about equal to F1. Wrong results almost always differ only on rare inputs.

**(c) Answers needed.**
- None of the formats got under 5% wrong overall, even at the most answers tried (64 examples, or about 56 queries).
- Small programs: F1 needs 64 examples to get under 5%; F3 does not get there even with 64 passes in a row.
- Big programs: 16% wrong even at 64.

**(d) Cost.** Search work is about the same for all three. F3 is cheaper per build (its example sets stay small) but needs several rebuilds: 1-30 rounds.

### Real examples (from the final run)
- Hidden `eq(n, n)`. F1/64 and F3/64 both built `true`. They differ only at n = NaN.
- Hidden `lt(y, 0.5)`. F3/64 built `lt(y, 1)`, 88 queries. They differ only for y in [0.5, 1); the first fresh input that showed it was y = 0.5.
- Hidden `if(le(10, x), [x], [])`. F1/64 built `filter([x], el => lt(10, x))`, which is wrong at exactly x = 10.
- Hidden `fold(l, false, (a, x) => eq(0.5, x))`, which really means "last element is 0.5". F1/64 built `false`.
- Hidden `map(lcat(l, l), x => div(x, x))` (dev run, seed 1). F1 with 2 examples built `map(lcat(l,l), el => 1)`, wrong when there is a NaN or 0 in the list (0/0 = NaN).
- Right builds: `lcat([], map(l, x => {a: 3, b: x}))` became `map(l, el => {a: 3, b: el})`. `[n, n]` became `lcat([n], [n])`.

### Pass lines (`PASS_LINES.md`, written before the final runs, not changed)
1. PASS: A vs B 0 mismatches on 400,000 cases; JSON round trip 0 fails; 6 of 6 controls caught.
   - Honest note: the Object.is control crashed on the first final run. Its text regex was broken; I replaced it with a tree-based print and re-ran. It then caught 18 mismatches.
2. PASS: 0 kernel-check failures; the bad-rule control gives 2,483; every rule-bearing idea used at least 128 times.
3. PASS: 0 built programs fail their own wish (checked with both evaluators).
4. PASS: right + wrong + can't add up to all programs in every row.
5. FAIL (barely): F2 was worse than F1 only at N=4 (30.0% vs 29.5%), because F2 built one more program and that one was wrong. Head to head on the same program, F2 fixed 2 cases and broke 0.
6. FAIL: F3/64 9.8% wrong of built, the line was 2%.
7. FAIL: F1/64 7.6% wrong of built, the line was 5%.
8. PASS: 11 minutes wall time on 14 processes.

### TESTED vs PROPOSAL
- **TESTED:** the core set and both evaluators; the split rules and their kernel check; the property-transfer table; all format numbers above (CPU, these seeds).
- **PROPOSAL:**
  - Which format to use. My reading: none of the three fixes the rare-input problem alone. The likely fix is to add edge values (NaN, -0, Infinity, boundaries next to the constants in the program) to the inputs chosen, in F1 or F3. That is untested.
  - F2 with richer properties.
  - Learned splitting on this core set.

### Honest limits
- The hidden programs are random, not real code. Even with a "no dead parts" filter they are often redundant (for example `if(false, r, r)`).
- The builder is a plain enumerator: up to size 8, lambda bodies up to 3 parts, no `let`. Many "can't" results are its limit, not the format's.
- "Right" means the same on 2,000 fresh inputs. That is a test, not a proof; the same rare-input problem could hide a few more wrong ones.
- F2 properties come from testing the hidden program 300 times (the real READ step would have to find them). Its property set is small.
- F3 only queries random inputs; it does not pick inputs that tell candidates apart.
- Evaluator A uses JS's own number operators (+, %, Math.floor), so it is independent of B only for strings, lists, records, slicing and index rules.
- Builder literals = the generator's literals (0, 1, 2, 3, -1, 10, 0.5 and "", "a", " ", "-"), which is a small advantage for the builder.

### Files (all in `toyworld/core1/`)
- `core.ts`: types, values, the 31 ideas, both evaluators, generators, format comment.
- `crosscheck.ts`: A vs B, plus controls.
- `split.ts`: split rules, kernel check, rule test (`BADRULE=1` turns on the control).
- `proptransfer.ts`: F2 property table test.
- `enumerate.ts`: the builder.
- `formats.ts`: the F1/F2/F3 experiment.
- `summarize.ts`, `run.sh`.
- `PASS_LINES.md`.
- Results in `results/`:
  - checks and controls: `final_crosscheck.txt`, `final_split.txt`, `final_split_badrule.txt`, `final_proptransfer.txt`
  - format run: `final_run_log.txt` (summary), `final_*.jsonl` (each program and each build, with the first differing input)
  - dev runs: `dev_*`

I did not write a REPORT.md, so this message is the report.

### Re-run (from `toyworld/core1`)
- `node crosscheck.ts 20000 20 1`
- `node split.ts 3000 5`
- `BADRULE=1 node split.ts 3000 5`
- `node proptransfer.ts 2000 9`
- `CAP=400000 SMAX=8 sh run.sh final 60 2 14` (about 11 minutes on 14 processes)
- dev run: `sh run.sh dev 5 1 14`

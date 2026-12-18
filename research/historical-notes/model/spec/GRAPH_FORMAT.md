# GRAPH_FORMAT: concept graphs and the spec logic (model/spec). FINAL v1, sample at model/spec/sample_graphs.json
Code: spec.ts (values, terms, evaluator `check`), mine.ts (statements from data), graphs.ts + build_sets.ts (graphs), lean.ts (proofs). Run with node 24, NODE_PATH=tsmeasure/tools/node_modules.

## 1. Files
`out/<set>_<split>.json` = `{"format":"conceptgraph/1","set":"real|long30|long100|toy","split":"train|heldout","graphs":[Graph,...]}`.
Sets: `eff` = effect programs (outside1 genEff: steps that call read/write/now/send; root cut = `{"steps":[{"c":..}...],"result":{"c":..}}`; hidden input "world"; tables carry the call trace), `real` = the 180 real functions (one graph per function, with the closure of the functions it calls), `long30`/`long100` = long2 repos of 30/100 calling functions
(one graph = one repo), `toy` = data1 programs (one graph = one program, sizes 3-40: train = sizes 3-25, heldout = sizes 26-40, other seeds).
Heldout graphs never share a function text / repo seed / program with train.

## 2. Graph
```
Graph   = {"id", "source", "root": conceptId, "concepts": {conceptId: Concept}, "meta": {...}}
Concept = {"id", "level" (0 = function / top, +1 per cut), "scope": [[name, Type]...] (typed inputs incl. lambda/let variables),
           "out": Type, "spec": [Statement...], "table": Statement(kind table),
           "cut": null | {"op": idea, "expr": SkeletonExpr}, "uses": [conceptId of called functions], "parent": conceptId|null, "size": node count, "note"?}
```
- Type = `"num"|"bool"|"str"|{"list":Type}|{"rec":[[field,Type]...]}` (num = IEEE double, str = UTF-16 text, rec = record/map).
- Concept ids: `f<k>` = function concept; `f3.2.1` = the child at position 1 of the child at position 2 of f3 (positions = core1 child positions).
- CUT (the "made of" edge): `expr` is the core1 expression of the concept with every non-trivial direct child replaced by `{"c": childConceptId}`
  (literals and variables stay inline). A call to a function is `["call", {"fn": "f<k>"}, args...]`; `uses` lists those functions.
  `op` is the idea (one known operation of the abstract machine): lit var let add sub mul div mod neg floor lt le eq not and or if cat slen slice sindex sat list llen lget lcat map filter fold rec get call.
  Sharpest level = a concept whose cut has only inline children (`made_of` with 0 parts): realised by ONE operation.
  Re-realising: substitute `{"c":id}` by the child's own expression (recursively), `{"fn":"f<k>"}` by the callee: you get the program (see `expand` in graphs.ts).
- A concept with `cut: null` is OPEN (the builder could not realise it; spec + table remain). Only some `real` functions (5 of 180).
- Every concept can be read at any zoom: the BLURRY view = `spec` without table; SHARP = `spec` + `table` + `cut`.

Labels written by lean.ts (only set real): a statement with `"label":"proven"` carries `"lean":{"file","theorem"}`. A table has `proven_cases` = how many of its FIRST cases Lean proved one by one (the aimed cases come first); `table.label` is `proven` only if all cases are proven (not the case when the table is longer than the Lean limit).
Tables are AIMED: the first cases are the function's own constants (found by probing), their neighbours (c, c+-1, c+-0.5, next float up/down), NaN/+-Inf/+-0/+-1, crossed over the parameters; then diverse outputs.

## 3. Statements (the spec logic). All are JSON; `id` is unique in the graph.
Common fields: `id`, `kind`, `text` (plain words, for humans), `label`, `cls` ("iface" = about inputs and output only; "table").
`label` = `"tested"` (held on all samples: edge values + random, 3 independent sample sets) | `"proven"` (Lean kernel checked, `lean` gives the theorem) | `"by-construction+tested"` (cut statements).
- `forall`: `{"kind":"forall","vars":null|[Type...],"when":Term|null,"holds":Term}`. For all inputs (of the concept's scope, plus extra free variables if `vars` is longer than the scope)
  with `when`, `holds` is true. `["in",k]` = input k, `["res"]` = the result, `["app","self",args...]` = the concept applied to other arguments, `["app","f3",args...]` = another concept.
- `fails`: `{"kind":"fails","when":Term|null}`: the result is a Failure exactly when `when` (null = never fails).
- `effect`: `{"kind":"effect","when":Term|null,"holds":Term}` over the event trace (terms `["count","store.write"]`, `["tmember",k]`, `["tbefore",a,b]`).
- `table`: `{"kind":"table","cases":[{"in":[values],"out":value,"trace"?:[events]}...]}` exact cases (the sharpest statement). Includes edge values and the function's own constants (found by probing).
- `compose`: `{"kind":"compose","form":"made_of"|"op","op":idea,"parts":[child concept ids],"expr":SkeletonExpr}`: "this = op(parts)" (same as `cut`). Sequence form "A then B" is `made_of` with the child of an `eq`/`call` chain.
Terms (arrays, head first): numbers `add sub mul div mod neg abs floor sign min max`; sequences/text `len rev sortn sum cat take drop nth get`;
tests `eq` (exact: Object.is on numbers, deep) `numeq` `ne lt le gt ge and or not implies if member subseq perm samelen prefix sorted typeis isnan isfinite isint inrange oneof`;
`["lit", value]`. Exact list of heads: `TERM_HEADS` in spec.ts.
Relations of the spec logic and their term: =  `eq`; <= `le`; member / subsequence / permutation (same items) / same length / prefix: `member subseq perm samelen prefix`;
sign/range: `sign`, `inrange`; type of result: `typeis` (sorts: num bool str seq rec null absent fail fn).

## 4. Values (wire JSON)
number: JSON number; NaN / Infinity / -Infinity / -0: `{"$num":"NaN"|"Infinity"|"-Infinity"|"-0"}`; bool; text: JSON string (lone surrogates as `\ud800`); Seq: array;
Rec/Map: `{"$rec":{field:value}}`; Null `{"$null":1}`; Absent `{"$absent":1}`; Failure `{"$fail":"reason"}`; Fn `{"$fn":"name"}`; event `{"k":name,"a":[args],"r":answer}`.

## 5. How to check a statement (the checker)
`check(statement, {bb, inputs, fns})` in spec.ts: `bb` = black box `{sig, ret, call(args)->{v, trace}}`; returns `holds | refuted (with a counter-example) | vacuous (fewer than 3 applicable inputs)`.
`samples(sig, seed, n, consts)` makes edge-heavy inputs. `mine(bb)` (mine.ts) proposes statements from data: enumerate candidates, keep those that hold on three independent sample sets.
Lean: lean.ts proves a subset (numbers: nonneg, equal-to, swap/commute, idempotent, tables); everything else stays `tested`.

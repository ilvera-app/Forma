# data1 file format (JSONL, one JSON object per line, UTF-8)

Output of `sh run.sh final` is in `out_final/`: `train_0..15` (sizes 3-25) and `test_0..15` (held out, other seeds, sizes 26-40). Per shard X:
- `X.rec.jsonl`   node records (the training pairs)
- `X.prog.jsonl` the programs (needed only for re-checking; one line per program)
- `X.stats.json` generator counts; `X.verify.json` result of verify.ts; `X.fail.jsonl` records the generator refused (must be empty)
Summaries: `train.summary.json`, `test.summary.json`, `ambig.json` (`amb_sample.ambig.json`), `control.txt`.

## Values, types, ideas
Exactly the core1 JSON format (toyworld/core1/REPORT.md): type = "num" | "bool" | "str" | {"list": T} | {"rec": [[field, T], ...]};
value = JSON number | {"$num": "NaN"|"Infinity"|"-Infinity"|"-0"} | true/false | string (UTF-16, lone surrogates as \ud800) | [value...] | {"$rec": {field: value}}.

## Record (`*.rec.jsonl`)
```
{"id":"train_3-17",          program id (see .prog.jsonl)
 "pa":[1,3,2],               path of the node in the program: child positions from the root (same numbering as core1 childPositions)
 "sz":5, "ps":16,            size of this node's sub-tree, size of the whole program (core1 size())
 "sc":[["x","num"],["e0","num"]],   SCOPE = typed inputs of the wish (parameters + variables of enclosing lambdas / lets, in order)
 "rt":"num",                 type of the output
 "ex":[[[in1,in2,...], out], ...],  THE WISH (F1): up to 16 examples; inputs in scope order. Distinct inputs, edge-heavy (see below).
 "idea":"add",               THE LABEL: the core idea at this node
 "ar":...,                   idea argument (only when the idea has one): lit -> the literal, var -> name, get -> field, list -> element type,
                             let -> name, map/filter -> lambda variable, fold -> [acc, x], rec -> field names
 "ch":[ child wishes ]}      one entry per child position (list/rec: one per item)
```
Child wish entry: `{"c": position, "k": "exact"|"symbolic"|"forward", "fb": 1?, "nv": [name, type]?, "es": [...]?}`
- `k` = how the wish passes through that child with core1 split rules:
  - `exact`: child wish is a table of entries (F1 can say it); `symbolic`: some entries are conditions (only F2 could say it; written as `{"$pred": "text"}`);
  - `forward`: NO child wish; the child must come from already built pieces and the node is only checked forward (add/sub/mul/div that cannot be inverted at some example, mod, sindex, fold, slice string side, map/filter list side, let bound value). `fb`:1 marks "the inverse was tried and failed at an example" (NaN, Infinity, 0 ...), the others are forward by rule.
- `es` (same inputs as the parent): list with one entry per example, in `ex` order.
- `es` with `nv` (map/filter body, let body): the child sees a new variable `nv` = [name, type]; `es` = list of `[q, valueOfNewVariable, entry]`, q = index of the parent example. For map/filter one row per list element, in order.
- entry = a value (exactly this output) | `{"$any":1}` (don't care) | `{"$rec":{field: entry,...}}` (record with some fields don't care) | `{"$pred":"text"}`.
The child wish is derived with the OTHER children as they are in the program (core1 rule: e.g. add: child wish = parent - other child). Children are not independent: replay always uses the original siblings.

## Program (`*.prog.jsonl`)
`{"id","size","params":[[name,type]...],"ret":type,"body":expr,"inputs":[[arg1,arg2..]...]}`; expr = core1 JSON expression; bound variables are renamed canonically (e0, a0, t0 by nesting level); `inputs` = the 16 inputs the wishes are cut from.

## How the data is made
1. core1 `genProg` (random well-typed program; target size n) -> keep when the real size is within a tolerance of the drawn size (train +-1, test +-3).
2. Edge-heavy input set of 16: mandatory NaN, +-Infinity, -0, 0, +-1, 0.5, empty string / list, unicode (e, emoji, lone surrogate); the program's constants and their neighbours (c, c+-1, c+-0.5, next float up/down); 3 fully random.
3. DEAD-PART FILTER with repair: if some part can be replaced by a constant (candidates: small pool, values the part really took, ...) without changing any output on the 16 inputs, that part is re-drawn (same type) and the test repeated (max 24 rounds, else the program is dropped). Kept programs have 0 dead parts.
4. For every node: wish = its true table on up to 16 distinct environments (inside lambdas: the elements seen), label = idea + child wishes from core1 `rule()`.
5. Every record is checked before it is written (replay of the written line + evaluator B). `verify.ts` checks again from the files.

## Re-run
`sh run.sh final` (about 10 minutes wall on 16 cores, CPU < 60 min). Single shard: `node gen.ts out/x 42 5000 3 25`; check: `node verify.ts out/x 10`; controls: `node control.ts out/x`; ambiguity: `node ambig.ts out/x 3000 1 5`; stats: `node stats.ts name dir '<regex>' [leakAgainstPrefix]`.
Needs node 24 (runs .ts directly) and toyworld/core1 (imported, not edited).

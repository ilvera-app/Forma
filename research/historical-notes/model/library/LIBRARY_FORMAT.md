# LIBRARY_FORMAT: the concept library (M6), for the thinker. Code: lib.ts, frags.ts, libmatch.ts, verify.ts, discover.ts, laws.ts, use.ts. Run with node 24, NODE_PATH=tsmeasure/tools/node_modules.

## 1. What a library concept is
A library concept is a small program shape that keeps appearing, learned from TRAIN concept graphs (model/spec/out), with its laws.
- It has INPUTS ("holes"): typed. In a graph, a hole is a free variable or a whole sub-concept that is plugged in.
- It has PARAMETERS ("params"): typed constants (a number, a text) that differ between uses (like the 3 in `x + 3`).
- It has a TEMPLATE `tpl`: a core1 expression (see model/spec/GRAPH_FORMAT.md section 2: ops lit var let add ... fold rec get) whose inputs are `["var","#h0"]`, `["var","#h1"]`... and whose parameters are `["var","#p0"]`...
  Order of numbering = order of first appearance in the template. `out` = result type.
- MEANING, not text: two pieces of a graph are the same library concept when they give the same results on the same inputs (same statements, same aimed table), whatever their syntax. `forms` lists the different syntactic forms that were merged. Inputs of the same type may be renamed (a permutation); the concept is polymorphic over element types of lists (one concept, several type instances).
- A library concept always has at least 2 operations. A single operation is a known idea of the abstract machine, not a learned concept.

## 2. Files (out/)
- `library_final.json` = `{"format":"library/1","mode":"final","stats":{...},"concepts":[Concept...]}` fitted on ALL train graphs (never on held-out).
  (`library_dev.json`, `library_dev2.json` = fits used for development on train only.)
- `laws_final.json` = `{"format":"laws/1","stats":{...},"laws":[Law...],"perConcept":[{id, plain, spec, table, laws, provenLaws, testedLaws}]}`.
- `use_final.json` = re-description of the held-out graphs (coverage, compression).

Concept = `{"id":"L007","plain":"map(a0, e0 => sat(k0, e0))","tpl":expr,"nH":1,"nP":1,"holes":[{"type":T}],"params":[{"type":T,"seen":[values seen in train]}],"out":T,"ops":2,"size":nodes,"typeInstances":n,
"support":{"units":..,"occurrences":..,"sets":{"toy":..}},"gain":..,"forms":[{"n":count,"plain":"..","tpl":expr,"inst":{"holes":[T],"params":[T],"key":".."}}]}`
Types T as in GRAPH_FORMAT (`"num"|"bool"|"str"|{"list":T}|{"rec":[[f,T]]}`).

## 3. Laws
Law = `{"id":"LAW0007","kind":"mined-equal|same-meaning|then|inverse|assoc|commute","text":"plain words","lhs":expr,"rhs":expr,"holes":[T],"params":[T],"label":"proven|tested","lean":{"file","theorem","model"}?,"concepts":[ids],"evidence":{...}}`.
Meaning: for ALL values of the holes and params (of those types) `lhs` and `rhs` give the same result (exact, NaN and -0 included; `lhs`/`rhs` use `#h0..` and `#p0..` as inputs of the law).
- `then`: B(A(..)) = C(..)  ("A then B is C").  `inverse`: B(A(x)) = x.  `assoc`/`commute`: grouping / order of inputs does not matter.
  `same-meaning`: another written form of a concept = its stored form.  `mined-equal`: "result = term" mined from data.
- `label` `proven`: Lean accepted a theorem (R1Lib tactic library of work/rules1, IEEE double model; only standard axioms, no sorry). `tested`: held on 3 independent sample sets (edge-aimed: constants, neighbours, NaN, +-Inf, -0, equal inputs) and on a bigger independent oracle; NOT proven. Never treat `tested` as proven.
- `perConcept[i].spec` = statements mined from data in the spec logic of GRAPH_FORMAT section 3 (inputs = holes then params, `["in",k]`), label `tested`. `table` = aimed table.

## 4. How the thinker uses it
1. LOOK UP: for a piece of graph (a node with <= 5 operations below it, free variables and cut-off children as inputs, literals as parameters) compute its meaning key (`fingerprint` in lib.ts) and call `Library.match` (libmatch.ts): it returns the library concept, with the input order mapping (`mapping` in verify.ts). A literal may also be passed as an input (`litAsHole` in frags.ts).
2. RE-DESCRIBE: replace the piece by one node "call L007(inputs..., params...)". Size drops by `savings` nodes (see discover.ts, `savings`).
3. CHECK before trusting: `v1` (fresh inputs), `v23` (the node's own aimed table and statements) in verify.ts. A match is only used when all pass.
4. LAWS: use `then` / `inverse` / `same-meaning` laws as rewrites; a proven law is a free step for the checker (no new proof for each use, the law holds for ALL parameters).
5. SUGGEST: the library list is the vocabulary for the CUT head (cut a concept into library concepts) and for REUSE (match a spec to a library concept).

## 5. Rules
- A library concept or law is only a proposal until its checks pass. `proven` = Lean. `tested` = checker only.
- Library fit uses TRAIN graphs only. Held-out graphs are used once, at the end (use.ts final).
- Polymorphism: matching tries all type arrangements of the library concept (type check with core1 `typeOf`), so a concept found on lists of numbers also matches lists of records.

# KE1 EXPORT FORMAT (for nc1: library concepts as free moves)

Files (all written by `kexport.py`, in `ke1/export_r1/` and `ke1/export_r2/`):
- `library.json`  format `ke1-export/1`: the concepts, their tables, facts, laws.
- `roundtrip.json`: proof that every rewritten training item expands back to the original item (0 mismatches).
- `../out/lib_rN.json`: the raw library (`ke1-lib/1`), the file the other scripts read.

## A concept (one entry of `concepts`)
```
{ "id": "K012", "token": "K:12",              // token name; its id in the extended vocabulary = 524 + index
  "name": "...", "plain_formula": "...",       // words made from the parts, and the readable formula (from lib.ts fmt)
  "in":  ["L<num>", "num"], "out": "L<num>",    // typed holes (W2 type keys) and result type; holes are filled by any piece of that type
  "tokens":      ["lcat", [["lcat",["?","?"]], "?"]],   // pattern in W2 tokens; may use other K tokens; "?" = hole, holes numbered left to right in preorder
  "tokens_base": [...],                         // same with every K token expanded (only W2 base tokens)
  "core1": {"tpl": <core1 expr with ["var","#h0"]..>, "in":[core1 types], "out": core1 type} | null,   // null when the concept uses tokens outside core1 (prims, objects, unions)
  "usage": {"programs": n, "uses": n},          // in the mining corpus
  "behaviour_checked": true|false,              // true = the node core1 evaluator ran the checks (not identity, not constant, no unused input, no removable node)
  "facts": [plain words], "table": {...},       // mined from data (tested, not proven)
  "laws": [{"id","kind","text","label": "proven"|"tested"}], "proven_laws": n }
```
## How nc1 uses it (proposal, nothing in nc1 was edited)
1. As a FREE MOVE in the execution-guided builder: a concept is one extra "op" with typed inputs. To build it, choose pieces for the holes (their values are already known to the builder), then the concept node's value = evaluate `core1.tpl` with `#h0..` bound to the hole values (core1 evaluator `evalA`, same as the checker). Cost of one move = 1 node, but it adds `c` base nodes of program (`c` = number of base nodes in `tokens_base` minus holes).
2. As a sub-program for the net: the extended token list (524 base + K tokens) with `tokens` gives the expansion; `kvocab.KVocab` (python) implements `kids`, `result_ok`, `mask`, `expand`; `L.build` after `kvocab.install(kv)` expands K tokens before making the checker expression.
3. Laws with label `proven` can be used as rewrites without a new proof; `tested` laws are hints only.
4. Always re-check: a program built with K tokens is checked as its expansion by the real checker (the same one as before). A concept is never trusted by itself.

## Python
```
import kenv, kvocab; from common import load_vocab
base = load_vocab(); kv = kvocab.KVocab(base, kvocab.load_lib('ke1/out/lib_r1.json')); kvocab.install(kv)
tree = ('K:3', [('N:1', []), ('IN0', [])]); base_tree = kv.expand(tree)     # tokens -> W2 tokens
```
Net with the concept tokens: `ke1/runs/treat_r1.pt` (load with `tnet2.load(path, kv)`).

# Night 2026-12-06: wild ideas (all proposals). No breakthrough.

| test | result | verdict |
|---|---|---|
| A: remember a function by what it does; find its twin in another library (top 5, 1,075 functions) | outputs 84%, new "distinctions only" 72%, source words 22%, shuffled 3% | behaviour >> text; new twist FAIL |
| A: near-laws point at bugs | 6.6% = dumb rule 6.6% (random 3.2%) | not worth it |
| B: almost-true rules repaired by the real fix | 13/245 (needed 15%) | FAIL |
| B: write a fix as "when X answer Y" | 10/44 (needed 30%) | FAIL |
| C: force one yes/no until the test passes | 2/46, none a real fix | FAIL |
| C: split untyped functions by input shape | 0/92 | FAIL, do not build |
| J1: learn bug fixes against test judge | edit space reaches 8%; full model 0/15 in top 30 | FAIL; practice never tested |

Limits (A twins): simple word-overlap text baseline (not a neural one), one-string-input functions only, groups and probe inputs hand-chosen. Behaviour search is already known.
Untested next idea (A): use behaviour twins (same behaviour, different text) as free training pairs for a small code-to-meaning encoder, no LLM teacher.
Reports: night1/a|b|c/REPORT.md, j1/REPORT.md. j1/envs and npmcache were deleted by J1 cleanup (rebuild before any rerun).

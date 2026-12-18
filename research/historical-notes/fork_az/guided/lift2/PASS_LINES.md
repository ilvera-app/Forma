# LIFT2 pass lines (written 2026-12-10 ~10:50, BEFORE any LIFT2 result)
Base: LIFT1 copy (lift.js, ireval.js, norm.js, project.js ...). Data: pred1/data.pkl (10,109 JS functions, 480 stored inputs), LIFT1 fresh 200 inputs and real-code fresh refs (lift1/out/real_*.jsonl, read only). Adversarial inputs = CLEAN3 gen3.py strings() (+ lit_strings of the unit source where used). Real code only under node --permission (no writes, no children, cleared env, network blocked).

## A. Regex reasoning
A1 engine soundness: my regex engine (JS regex -> ordered automaton, leftmost-first "whole match" semantics) must agree with the real JS RegExp (index and end of the leftmost match, every start position) on every test string, for every store regex it says it supports. Test strings per regex: adversarial set sample + strings made from the regex itself + random strings over its own characters. Pass: 0 disagreements in the final run. Coverage (share of the distinct store regexes it supports) is reported, no line. Disagreements found and fixed during building are counted and reported.
A2 proof soundness: every "unchanged" that the system DERIVES with a regex proof is re-checked by running old and new IR on 680 + adversarial strings + strings from the regex difference search. Pass: 0 contradicted proofs.
A3 project test: case-switcher-js plus >= 3 more real packages with >= 10 lifted-exact functions that share a helper that uses a regex. Mutate the helper (LIFT1 mutation kinds + regex mutations). Per mutation, derived set (changed with a witness / unchanged proved / unknown) vs running all 680 inputs.
  "agree" = no unknown AND every function that running finds changed is derived changed AND every derived change has a witness input on which old and new IR differ (re-run, not trusted).
  Pass: >= 83% of mutations agree, pooled over packages (the 10/12 style). Per package reported. Strict equality with the 680-run set also reported. Count of real changes found by derivation that the 680-input run misses (witness re-run; for the original side the real code is also run on the witness).
## B. Coverage
B1: lifted AND exact (480 stored + 200 fresh vs real code, same rule as LIFT1) on all 10,109 >= 80% (LIFT1 69.3%). Also usable 1,802 reported. Lifted-but-wrong counts reported (must be reported, no line).
## C. Understand by rebuilding (the key test)
Sample: lifted-exact functions, stratified by IR size (nodes of the function body), fixed seed, chosen BEFORE runs. Functions the rebuild engine cannot handle stay in the sample and count as FAIL.
Hidden: the body. Given: inputs/outputs on the 480 stored inputs (contract) and, in the "traces" arm, the values of intermediate results in execution order on those inputs (like logging old code in a migration). Constants are NOT given as such: they must come from a pool (constants of OTHER packages + strings read out of traces/outputs).
Solver: search over IR ops (op list learned from the lifted corpus), one traced value at a time (traces arm) or the whole output (end-only arm), same time budget per function.
Check: every rebuilt program is run on 480 stored + 200 fresh + adversarial; fresh and adversarial outputs compared with the REAL code. Only full agreement counts.
C1: traces arm rebuilds >= 70% of the sample exactly.
C2: traces arm time vs size: linear (or power with exponent <= 1.3) fits better than exponential (AIC), over sizes up to >= 50 nodes.
C3: at sizes >= 15 nodes, the traces arm solves >= 3x as many as end-only.
C4 (count only): how often the rebuilt program is DIFFERENT from the original and SHORTER (IR nodes) and still passes the full check.
Hand-written parts are named and counted. Every missed line is FAIL. No rounding.

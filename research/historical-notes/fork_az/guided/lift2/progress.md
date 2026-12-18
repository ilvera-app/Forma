# LIFT2 progress
## checkpoint 1 (2026-12-10 10:55, 30 min in)
- PASS_LINES.md written first (10:50).
- B (coverage): lifter extended (lift.js, ireval.js): cells (setv) for module variables, vars assigned in closures, and a "cell mode" retry where every assigned variable is a cell (fixes assignment-inside-expression); `this` functions (real functions); classes (fields, getters/setters, static, extends incl. Error, super(...)); `new` of user classes/functions; module-level setup statements (loops, ifs, try) run once in order. 7 hand tests pass. Full re-run on all 10,109 running.
- A (regex): rx.js = JS regex -> ordered automaton (leftmost-first whole-match semantics), product search for a difference with witness strings. Engine check vs real RegExp (A1): 3,297 of 3,669 distinct store regexes supported (89.9%); 3,596,943 checks (sticky match end at every start position), 0 disagreements. 1 disagreement found and fixed while building ((?!^) lookahead with ^). Unsupported: u flag 222, complex lookaround 64, backrefs 53, big counts 23.
- project2.js (project test with regex proof + regex witnesses, proof re-check) and rebuild.js/step6.py (part C) written, not yet run.
## checkpoint 2 (2026-12-10 ~11:05 by `date`)
- B first full run: all 10,109: 8,033 exact = 79.5% (usable 86.5%); but lifted-and-wrong on stored rose 77 -> 188. Causes found: hoisted function declarations could not see later let/const (frame missing) -> pre-declared frames; `var f = function f(){}` lowering bug; LIFT1 bug: object-rest op missing in the evaluator; a nested function's own assignments wrongly blocked the outer expression (1,125 'assign-in-expr'). All fixed; second full run going.
- C: rebuild.js works on a synthetic test (traces arm rebuilds 9/9 parts; the rebuilt program used t[0] instead of charAt(0) and dropped the empty-string branch because training inputs have no empty string: the fresh/adversarial check is what catches such cases).
## checkpoint 3 (2026-12-10 12:09 by `date`)
- B DONE: all 10,109: 9,020 lifted AND exact = 89.2% (LIFT1 69.3%); usable 1,802: 1,721 = 95.5%. Lifted-but-wrong on stored: 192 (1.9%). Not lifted 851 (require 137, async 112, this outside class 97, finally 60, ...). B1 PASS.
- A3 project test (project4.js, string-input mode, regex proof + regex witnesses + 250 adversarial strings): 6 packages (case-switcher-js, @lacspace/case, @malwayson/humanize-number, @polarise/pathwash, str-case-converter, @wessberg/color), 156 mutations: agree 54 (34.6%), strict 52 (33.3%) -> FAIL (line 83%). 0 contradicted proofs (A2 PASS). Derivation found 111 real changes (unit x mutation) that the 680-input run missed; original side confirmed on real code 111/111. change-case-legacy dropped (runs too slow, >10 min, killed). Main reason for failing: "unknown" = cannot PROVE unchanged when a helper change does not reach any caller output (needs reasoning across caller code), not regex itself.
- C: run v2 (rebuild2.js: callbacks/lambdas and objects supported) on a 245-function sample (35 per size bin), budget 4 s per arm. Running.
## checkpoint 4 (12:53 by `date`)
- C: rebuild2.js = lambdas (callbacks traced per call), plain objects, solve-for-constant (x*k, x+k, prefix/suffix strings), globals (Math etc.) as constants, faster candidate order. Scope of the rebuild engine on 2,500 random exact functions: 982 (39.3%); main out-of-scope reasons: module object/class refs 907, loops 189, calls of non-global functions 155.
- run v3 = in-scope only sample (30 per size bin) for the time curve; run v4 = full sample (out of scope counts FAIL, as the pass line says) queued after v3.
## checkpoint 5 FINAL (13:23)
- C v4 (official, full sample 210, out of scope = FAIL): traces 25 (11.9%), every-2nd 17 (8.1%), end-only 13 (6.2%). C1 FAIL.
- C v3 (in-scope only, 193, for the curve): traces 51 (26.4%), every-2nd 39, end-only 32. Size>=15: 7 vs 4 (1.75x) -> C3 FAIL. Time vs size (solved): linear best AIC, exponential worst (C2 line met, few big points).
- C4: v3 20 of 51 rebuilds different AND shorter; v4 7 of 25.
- Engine bug: 8 of 193 (v3) crash 'Cannot convert a Symbol value to a string' (counted FAIL).

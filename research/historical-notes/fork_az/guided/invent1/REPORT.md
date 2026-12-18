# INVENT1 report (2026-12-09). Plain words. Pass lines were written first: PASS_LINES.md.
Question: can the system INVENT a missing interpreter fix by search with an exact judge, with no human-written fix code?
Short answer: partly yes for small gaps, no for the big one. FAIL on the coverage line (+0.65, needed +3). Wrapped up early at the owner's request: the unaudited control finished 4 of 5 folds, wrong-promotion check over all functions NOT RUN.

## What was built (fork_az/guided/invent1/; GROW1 files copied, nothing else touched)
- interp4.js: interpreter with a small data rule language. Semantics at 8 hook points are JSON programs: instanceof, super to Error (superB), super to host class (superH), property deny (member), private fields (priv), tagged template (tag), Function constructor (fnctor), exception after unknown (thrown). Primitives: proto, get, own, chainHas (prototype walk), eq/and/or/not, kind, str, def (property with flags), set, copy, call, new, rnew (Reflect.construct), mkStrings (template strings with raw), parseFn.
- gen.py: grammars of candidate programs. search.py: enumerate by size + CEGIS (small evidence set, verify on others, add counterexample functions, add audit failures), beam search for the superB repair, fault localisation by hook trace (which hook fired in a failing function), audit = 99% on both halves of 480 inputs + the 200 fresh inputs (real outputs recorded earlier) + a held-out-library part of train. Runs only under node --permission.
- Search evidence = train side only. Held-out = no-twin functions of the whole-library folds, same 5 folds as GROW1.

## Gaps tried (chosen by me: the semantic gaps among the top ones by blocked count)
instanceof (246), .constructor (66), Function (15), tagged template (8), private (5). NOT tried: step cap (54), untagged (54), path (38), mod:crypto (host modules, no rule), for-of (25: checked one example, the real cause is an upstream unknown such as Intl.Segmenter, not the loop rule).
Order in final runs: constructor, tag, private, Function, instanceof last (an earlier fold-0 run with instanceof first, 105 min, was also rejected; log kept: out/log_main_f0_v1_instanceof_first.json).

## Main arm, held-out no-twin, per fold (coverage % at start -> end; exact end)
| fold | start cov | end cov | what was accepted |
|---|---|---|---|
| 0 | 94.43 | 94.78 | tag, private, Function, constructor (deny objects, allow rest); instanceof REJECTED |
| 1 | 93.71 | 95.84 | tag, private, instanceof (+superB: set no enumerable field); constructor and Function REJECTED |
| 2 | 84.78 | 85.14 | tag, private; others rejected |
| 3 | 93.90 | 93.90 | tag, private (no held-out gain); Function none found; instanceof REJECTED |
| 4 | 95.26 | 95.69 | tag, private, constructor; Function none found; instanceof REJECTED |
Mean over folds: 92.42 -> 93.07 (+0.65). Exact 92.51 -> 92.98 (+0.47). Fidelity of understood positions 99.25 -> 99.19. (GROW1 own start number was 92.26; my fold mean start is 92.42, same data, different averaging.)
Rounds (mean cov): 92.42, 92.46, 92.59, 92.67, 92.70, 93.07 (round 5 = instanceof).

## Rules the search found (all JSON, no hand fix code)
- constructor: member = if kind(o)=="obj" deny else allow (fold 0,4). GROW1 hand unlock got 93.9% fidelity; searched condition passed the audit. Rejected in folds 1-3 (search returned allow-all, audit 91-92%, only one try).
- tag: call tag with (cooked strings with raw property, not frozen) + values, this undefined. Accepted 5 of 5 folds.
- private: key = name, non-enumerable. Accepted 5 of 5 folds.
- Function: parseFn("", last arg). Accepted fold 0 only. Evidence only had no-parameter uses, so it will not generalise to parameters.
- instanceof: chainHas(a, b.prototype) (prototype-chain walk) found in all folds by CEGIS; the one-step version `proto(a)==b.prototype` is a near miss that CEGIS separated. Audit passed only in fold 1. In other folds the rule is right but 97-98% of positions match because other gaps (util.inherits/stream super class, Date subclass, private methods) silently make functions wrong. Repairs searched: superB (no enumerable message field, the Error.message fix GROW1 did by hand: found by beam search, with a weak tie-break), superH (Reflect.construct of the host base class: found), thrown (abort after unknown: found, fixed memorystream). Still 97.3% on fold 0.

## Pass lines
| line | result | verdict |
|---|---|---|
| I1: >=3 of top 6 gaps closed by searched rules, audit pass, 0 hand fix code | Of the 5 attempted: tag, private (5/5 folds), constructor (2/5), instanceof (1/5), Function (1/5). Gaps closed in at least one fold: 5 of 5 tried; closed in most folds: 2 (tag, private). Hand fix code: 0 lines per fix. The language, primitives, grammars and hook points are hand-written | PASS on the letter (>=3 of 6 closed in some fold, 4 closed in fold 0); weak: instanceof, the big one, closed in 1 fold of 5 |
| I2: coverage held-out no-twin >= +3 points, wrong promotions <= 1% | main +0.65. Unaudited control (4 folds finished, fold 4 missing): +4.9 on folds 0-3, fidelity 99.25 -> 98.97. Wrong-promotion check over all functions NOT RUN | FAIL for the audited system. The +3 appears only without the audit, and then wrongness is not measured |
| I3: >= 1 oracle-free grown behaviour | tag, private, instanceof chain walk, superB, superH, constructor rule use only primitives, no real host module or global called by the rule (host builtins such as Object.getPrototypeOf and Reflect.construct are the primitives, counted as aid) | PASS |

## Controls
| control | result |
|---|---|
| random rule order, same grammar (fold 0 only) | tag, private, Function found as easily (grammars are tiny: 10-20 candidates, so search there is almost nothing). Random private rule was enumerable (flags 1) and still passed the audit. instanceof: wrong rule chainHas(b,a), rejected. constructor: allow-all rejected. Coverage 94.86, same as main fold 0 |
| no CEGIS (fold 0 only) | picked instanceof = (a === b) plus thrown = always unknown, and it PASSED the audit (understands fewer positions, 100% of those match). Held-out cov 95.38, but the rule is semantically wrong. So the audit alone does not catch wrong rules, CEGIS did (main chose the prototype walk) |
| no audit (folds 0-3 done, fold 4 not finished) | accepts everything: gains +4.9 points but includes allow-all constructor (91-92% fidelity) and instanceof without repair. Wrong promotion rate not measured |
| hand menu (GROW1) | not re-run; GROW1 numbers: 92.26 -> 93.63, instanceof and constructor rejected by its audit |
| wrong promotion over all functions (wrongcheck.py) | NOT RUN (script written) |

## Search size and aid accounting
- Candidates evaluated: instanceof ~1,500 for the primary rule (859 candidate programs, CEGIS, 3-4 iterations), 2,000-4,000 more for the repairs and audits per fold; constructor ~350-800; tag 32; private 14-16; Function 12-60. One evaluation = candidate over a few functions x 21-69 inputs.
- Hand-written aid: rule evaluator 24 lines + about 50 lines of hook insertions in interp4.js (77 changed lines vs interp3.js); grammars 99 lines (gen.py); search and audit code about 260 lines. New human fix code per fix: 0. But the fix classes (which hooks exist) are chosen by me, and the thrown/superH hooks were added after I saw the failures, so humans still choose WHERE a rule may exist; the search chooses WHAT it is.
- Searched rules: 8 distinct, all oracle-free in the sense above; 0 call a real host module.
- Share: about 8 grown behaviours vs about 118 seed behaviours + 8 hooks.

## Honest analysis
- Why it worked: small, well-typed grammars plus an exact judge. CEGIS did separate right from wrong rules (chain walk vs one-step; kind-based member rules).
- Why the big gap stays closed: the 99% audit checks positions the interpreter claims to understand. The instanceof functions are also broken by other silent gaps. So a right rule gets 97-98% and is rejected, while a wrong rule that abstains (no-CEGIS control) passes. Fix would be a different audit (judge the rule on positions where only that hook decided the result) plus more hooks (util.inherits, stream, Date base, private methods). Not done.
- The search is unstable: the constructor rule was found in 2 of 5 folds, Function none found in folds 3-4 (3 random evidence functions had no understood position), audit sample of 80 functions changes the verdict.
- Examples of failing positions after the repairs (fold 0): memorystream (util.inherits + stream, fixed by thrown rule but then unknown), neramjs min (real output null, interpreter builds an object), links-notation (private methods).
- Caveats: protocol was changed mid-way (instanceof last, one attempt for folds 1-4; fold 0 had the same). One run per fold. Counts are one seed. Fresh inputs are the 200 recorded earlier, not newly generated. No wrong-promotion check over all functions. Held-out regression of previously understood functions not measured.

## Files
out/log_main_f0..4.json, out/log_noaudit_f0..4.json (f4 unfinished), out/log_nocegis_f0.json, out/log_random_f0.json, out/log_main_f0_v1_instanceof_first.json; code: interp4.js, gen.py, search.py, inv.py, run_main.py, summarize.py, wrongcheck.py (not run).

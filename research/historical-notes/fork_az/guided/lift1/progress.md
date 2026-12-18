# LIFT1 progress
## checkpoint 1 (2026-12-10, ~1 h in)
Built (all in fork_az/guided/lift1/):
- lift.js: JS AST (acorn, parse only) -> functional IR (let/if/lam/call, loops as state-passing loop nodes with fuel, for-of/in, try, switch as regions; named builtin ops; same-file helpers kept as module items; multi-module unit files (v2)).
- ireval.js: our IR evaluator (IR is data; JS builtins are the named ops; property deny-list; Function/eval blocked). Runs only under node --permission.
- run_ir.js / real.js / common.py / step1.py: lift + run on 480 stored + 200 fresh; real code on the 200 fresh (sandbox, cleared env).
- norm.js / norm_run.js / step2.py: alpha-renaming, types, safe rewrites (let/beta/join inlining, constant folding with the engine, typeof by type), pattern rules, cost.
- ruler.js / ruler.py: Ruler-style rule learner (size rounds, behaviour fingerprints, check on exhaustive strings <=3 over 9 symbols + 2,000 random + 480 stored, derivable rules skipped, next size built from canonical terms only).
First numbers (lifter v1, 480 stored only, fresh pending): usable 1,802: 1,283 exact on 480 (71.2%); all 10,109: 2,376 exact of those with fresh ref so far. Biggest failure: multi-module files ("shape" 1,375) -> lifter v2 handles them; also named function expressions, `arguments`, assignment in loop tests, and a join bug (assignment inside an if-test) fixed. Re-running.
Rule learner test to size 4: 172 checked rules; 44 fingerprint groupings were refuted by the check (so the check matters).
## checkpoint 2 (~2 h in)
STEP 1 DONE (lifter v2): usable 1,802: 1,482 lifted AND exact on 480 stored + 200 fresh = 82.2% (PASS L1, line 50%; synthesis 2.7%). All 10,109: 7,009 = 69.3%. Lifted but wrong on stored: 9 usable / 77 all. Exact on 480 but stop on 1 fresh: 6 (IR step budget on huge numbers, e.g. isPrime of a 20-digit number). Trivial check: 1,477 of the 1,482 usable exact have 6+ distinct outputs.
Not lifted (all): user classes/new 902, module setup with assignments 848, assignment inside complex expression 326, module assigns 133, module statements of other kinds 122, closure assigns outer var 106, require 100, this 89.
STEP 2 first run: found a bug in MY normaliser (module items used only by module statements were dropped after helper inlining): 595 of 7,009 programs (8.5%) broke. The end-to-end check caught it. Fixed; rerunning. Semantics of rewrites still to be confirmed by the rerun.
Project test (step 5) written: project.js / step5.py; packages case-switcher-js (helper getWords) and string-conv (ensureString).
## checkpoint 3 (~3 h in)
STEP 2 base (safe rewrites, no learned rules), after the module bug fix: 0 of 7,009 programs differ from the real outputs after rewriting (680 inputs each). Cheaper static cost & verified: 4,675 (66.7%) - MOSTLY lifter overhead cleanup (let/join/beta). With a semantic rewrite (constant folding, dead branch, typeof by type): 1,590 (22.7%). Fewer executed IR steps: 4,016 (57.3%); with semantic rewrite 1,862 (26.6%), median 0.82x steps (our evaluator's steps, not real JS time).
Rule learner: first run lost (output only at the end + the sandbox freezes Date.now so the time budget never fired). Fixed (stream rounds, real clock). Rounds 1-5 (deterministic): 9/29/212/825/3,796 terms enumerated vs 9/29/279/2,135/18,033 without pruning; rules 0/0/42/130/601 (total 773); fingerprint groupings refuted by the check: 4/40/603.
STEP 5 project test (helper mutated, derive which functions change; compare with running 680 inputs): string-conv (16 fns, ensureString): 3 of 3 mutations derived exactly (string-input mode). case-switcher-js (12 fns, getWords): 1 of 9 exact; 8 regex mutations left "unknown" (no regex reasoning); BUT 3 changes found by derivation (witness input "<=A-Z=A-Za-zA-Z" after A-Z -> A-Y) that running all 680 inputs missed.
## checkpoint 4 (~3 h in)
Normaliser fixes: rule index (speed), ORDERED rewriting (commutation rules like y===x -> x===y flipped up to 23,834 times; now a rule only fires if the result is smaller in (size, cost, text)).
Rule learner final: rounds 1-6 complete, 7 partial (30 min budget): rules 0/0/42/172/773/4,348/8,323 (cumulative); enumerated with pruning 9/29/212/825/3,796/18,533/36,929(partial) vs without 9/29/279/2,135/18,033/154,125/1,363,023; refuted groupings 4/40/603/18,162/37,511.
Step 2 with round-5 rules (773): 0 broken in all modes; learned rules alone make 609 fns (8.7%) cheaper (median -2%), never costlier; most hits are L19 ('' + x -> x, cleaning my template-literal lowering); 11 (all) / 20 (str) distinct learned rules ever fire on real code.
Step 3 (CONF2, 607 classes incl. all 207 false-twin classes, 2,810 lifted units): derivation pairs 886 (identical lifted IR) / 1,105 (rules) / 1,530 (rules + string input) - 0 differ on the 2,345 pool, 0 false-twin merges; only 3.4/4.2/5.8% of 26,357 sampled twin pairs proven.
Witness search (constants from both IRs, confirmed on real code): known false-twin pairs 127/600 confirmed (21%); control pairs 7/336 real differences, 6 of them missed by the 2,345 pool; 16 IR witnesses NOT confirmed on real code (CONF units were not exactness-checked).
Running: step 4 per-round growth on 7,009 fns; final step 2 with 8,323 rules.
## checkpoint 5 (final)
Re-check of all 8,323 learned rules on wider domain (adds Greek sigma, ligatures, titlecase, 4,000 random wide strings): 515 wrong -> rules_clean.json (7,808). Wrong rules caused 15 wrong merges (round 7, str mode); with clean rules 0.
Step 2 with clean rules: identical to r5 (26.9% / 33.3% semantic-cheaper, 0 broken).
Step 4 CONF merges per round (str): 1504,1504,1504,1507,1520,1530,1531,1531; all mode flat at 1105. Main set: 0 merges every round.
Main-set witnesses: 231/346 sampled-twin pairs proven different, confirmed on real code.

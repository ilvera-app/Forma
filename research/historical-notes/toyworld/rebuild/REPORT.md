# READ + REBUILD: toy test report (2026-11-22)
(Written by a helper agent; saved by the main session because the helper could not write files.)

## Summary
1. 150 old toy repos, each with a library, helpers and 5-30 public functions: 2,607 public functions.
2. READ: the builder got only public names + 256 output numbers each. No old code, helpers or library.
3. While building, the old code folder was moved out of the project folder (builder could not read it).
4. REBUILD: the trained splitter (imported, files unchanged) built all 2,607 public functions. 0 wrong, 0 "can't".
5. Two separate checkers + the builder's own check: 0 wrong.
6. New code uses no old names. Bits of old code appear only as often as small chance matches.
7. New structure differs: 14 of 2,607 public functions written the same as old. New programs smaller (11.5 parts vs 14.3).
8. Whole-repo planning shares pieces: 460 pieces used by 2+ public functions; 4,336 pieces vs 4,977 alone; 18,408 checks vs 42,847.
9. Edit: in all 150 repos one public wish changed and rebuilt correctly; every other line byte-identical (0 of 7,161 changed); 762 checks vs 16,640 to rebuild everything.
10. About 5 minutes CPU. All 8 pass lines PASS.

## What was built (toyworld/rebuild/)
- Language: engine.ts/splitter language (x, y in 0..15, constants 0..3, add, if, wrap at 256). No mul, no lt.
- Old repos (gen_old.ts): lib 3-6 functions (parameters only); helpers 3-10 (x, y, params, lib, earlier helpers); api 5-30 public functions. Calls inlined for meaning: 10-30 parts (median 13). Every public wish needs more than 5 parts; no constant if conditions; no two public functions with the same behaviour in one repo.
- READ: wish_<tag>.json = only {public name, 256 numbers}; edit_<tag>.json = one changed public wish per repo. Old code in data/old/, moved away by run.sh while the builder runs.
- REBUILD (builder.py): trained splitter + its split rules, level by level, all open wishes of a level at once. A wish finishes only by exact check (a basic piece or an already-built piece matches every cell it cares about). k=1 first, then 2, 4, 8 for still-open wishes.
  Whole-repo planning: all public wishes share one table; same sub-wish built once; any built piece anywhere in the repo may finish an open wish. "Alone" = same code, one public wish at a time.
- New repo text: basic pieces inline (builder's own 66 pieces up to 4 parts, not old code); every other piece a one-decision helper named by a hash of what it does (n_xxxxxxxx); then the public functions.
- EDIT: rest kept; only the changed wish planned (may reuse built pieces); unneeded pieces removed; also compared with re-planning everything.
- verify.ts (independent of the builder): reads old code, parses new repos as text. Checker A runs code directly; checker B inlines and runs core.ts behavior2. Plus structure checks. look.ts prints examples and old-code matches.

## Results, final run (150 repos, seed 777) [TESTED]
| Item | Result |
|---|---|
| READ: wish = old behaviour | 0 mismatches (2,607 functions + 150 edits, both checkers) |
| (a) wrong programs | 0 (A), 0 (B), 0 disagreements, 0 builder's own |
| (f) visible "can't" | 0 whole-repo; 4 when built alone |
| Solved by | k=1: 2,594; k=2: 9; k=4: 1; k=8: 3 |
| (b) old names in new code | 0 |
| (b) old lib/helper code (>=5 parts) found in new code | 101 of 2,865 (3.5%); unrelated repo control: 46 hits |
| (c) new public function written the same as old | 14 of 2,607 (0.5%) |
| (c) old subtrees (>=5 parts) found in new code | 165 of 5,990 (2.8%) |
| (c) size per public function | old 14.3, new 11.5 parts |
| (c) functions per repo | old 28.5, new 46.6 (one decision each) |
| (d) checks | whole 18,408 vs alone 42,847 (0.43); median per repo 0.88; whole <= alone in 149/150 |
| (d) without costliest repo (66) | 18,209 vs 37,813 |
| (d) helper pieces | 4,336 vs 4,977 (0.87); 460 shared by 2+ |
| (e) edits | 150/150 correct, 0 "can't" |
| (e) other lines changed | 0 of 7,161 |
| (e) other public functions | all exact; 0 dangling references |
| (e) edit size | +234 / -273 lines; 762 checks vs 16,640 full re-plan (4.6%) |
- Whole planning finished 4 wishes that failed alone (repos 66, 73, 84, 101) by reusing pieces built for other public functions.
- One repo where whole planning cost more: repo 19, 1,113 vs 428 checks (reuse sent its hard wish down a longer path).

## Pass lines (PASS_LINES.md, written before the final run)
1. READ 0 mismatches: PASS. 2. 0 wrong (both checkers + builder): PASS. 3. "can't" <= 2%: PASS (0%).
4. 0 old names; built with old code moved out; old code found <= 5%: PASS (0; 3.5%).
5. same as old <= 5%; old subtrees <= 10%: PASS (0.5%, 2.8%).
6. whole < alone; whole <= alone in >= 90% of repos; pieces <= 0.95 x alone: PASS (149/150; 0.87).
7. every edit correct; 0 other lines changed; 0 dangling; edit checks <= 10% of full re-plan: PASS (4.6%). 8. CPU < 60 min: PASS.

## Real examples
1. Repo 5 api.f1. Old: `api.f1() = (if (y + y) then helpers.step(3) else lib.clampish(x))`, `helpers.step(a) = lib.bump(2, x, 1)`, `lib.bump(a,b,c) = (if b then c else (a + b))`, `lib.clampish(a) = (if a then a else a)` (14 parts inlined). New: `api.f1 = n_3df23a43`, `n_3df23a43 = (if (if y 0 1) x (if x 1 2))` (7 parts). Hand check x=0,y=0 -> 0 both; x=2,y=5 -> 1 both.
2. Dead branch gone (dev repo 0 api.f0): old `(x + 3) + helpers.norm()` with norm = `if (y+3) then 2x else 2` (y+3 never 0). New `(add (add x x) (add x 3))` = 3x+3.
3. Edit (repo 5): api.f1 -> `helpers.gate() + (helpers.step(x) + x)`; 1 old piece removed, 2 added, api.f1 line changed; no other line changed.
- Hard case (dev repo 10 api.f12): wish 10x + y + 2 needs a long chain with add only; k=1 "can't", k=8 found after 3,235 checks.

## Honest limits
- The edit result follows from the design (pieces named by what they do, old decisions frozen). Test shows it holds and is cheap. Full re-plan also changed 0 other lines (model deterministic per wish).
- "No old code" = the builder never saw it. 101 matches are tiny sums; unavoidable with this small vocabulary (unrelated control: 46). Higher own-repo count is a guess: same wish -> same small piece.
- Sharing comes only from equal sub-wishes and reuse; the model does not choose splits to share (no taste for sharing). Pieces saving modest (13%); most check saving from a few hard wishes.
- New structure = one decision per function (many tiny functions): different, not better. Taste not trained.
- Toy is small: 256-number wishes, no state, no outside world, add/if only, at most 30 parts. Deep linear wishes are the weak spot.
- Old repos are random, not real code. Checks counted the splitter-test way.

## TESTED vs PROPOSAL
- TESTED: Results and examples (150 repos seed 777; dev 20 repos seed 1).
- PROPOSAL: proposer preferring splits whose children already exist (taste for sharing); joining one-decision helpers into larger functions (taste); real code, where READ must extract exact intent from real behaviour.

## Files and re-run
gen_old.ts, builder.py, verify.ts, look.ts, run.sh, PASS_LINES.md, data/old/, data/wish_final.json, data/edit_final.json, data/new_final/repo_<id>(_edit).txt, data/results_final.json, data/final_run_log.txt, *_dev*.
Final: `sh toyworld/rebuild/run.sh final 150 777`; dev: `sh toyworld/rebuild/run.sh dev 20 1`; examples: `node toyworld/rebuild/look.ts final 5 api.f1`; matches: `node toyworld/rebuild/look.ts final overlap`.

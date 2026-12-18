time: 2026-11-22T21:56:27.573Z
source: agent-ad17d49541818d444.jsonl
(helper output, saved verbatim; not owner text)

I tested READ + REBUILD on 150 toy repos (2,607 public functions), and it passed all 8 pass lines. I did not try to save this as REPORT.md, because my agent rules forbid writing report files. The full report text is below for you to save as `toyworld/rebuild/REPORT.md`.

---

# READ + REBUILD: toy test report (2026-11-22)

## Summary (10 lines)
1. I made 150 old toy repos. Each has a library, helper functions and 5-30 public functions: 2,607 public functions in all.
2. READ: the builder got only the public names plus 256 output numbers for each. It did not get the old code, helpers or library.
3. While building, the old code folder was moved out of the project folder, so the builder could not read it.
4. REBUILD: the trained splitter (imported, its files not changed) built all 2,607 public functions. 0 wrong, 0 "can't".
5. Two separate checkers both agree, and so does the builder's own check: 0 wrong.
6. The new code uses no old names. Bits of old code turn up in the new code only as often as small matches happen by chance.
7. The new structure is different: 14 of 2,607 public functions are written the same as the old ones. The new programs are smaller (11.5 parts vs 14.3).
8. Planning the whole repo at once shares pieces: 460 pieces are used by 2 or more public functions. It writes 4,336 pieces vs 4,977 when building each function alone, and needs 18,408 checks vs 42,847.
9. Edit: in all 150 repos, one public wish was changed and rebuilt correctly. Every other function's line stayed byte-identical (0 of 7,161 changed). The edit took 762 checks vs 16,640 to rebuild everything.
10. Whole run: about 5 minutes of CPU. All 8 pass lines PASS.

## What was built (all files in toyworld/rebuild/)
- **Language:** the engine.ts / splitter language: x, y in 0..15, constants 0..3, add, if, numbers wrap at 256. No mul, no lt.
- **Old repos (`gen_old.ts`):**
  - **lib:** 3-6 functions with parameters only.
  - **helpers:** 3-10 functions using x, y, parameters, lib and earlier helpers.
  - **api:** 5-30 public functions calling helpers and lib.
  - Calls are inlined to get the meaning: old public functions are 10-30 parts after inlining (median 13).
  - Each public wish must need more than 5 parts: every program up to 5 parts was listed, and any wish one of them already does was rejected.
  - No constant `if` conditions, and no two public functions with the same behaviour in one repo.
- **READ:** `wish_<tag>.json` holds only `{public name, 256 numbers}`. `edit_<tag>.json` holds one changed public wish per repo. The old code goes to `data/old/`, and `run.sh` moves that folder away while the builder runs.
- **REBUILD (`builder.py`):**
  - It uses the trained splitter model and its split rules. It goes level by level, with all open wishes of a level handled at once.
  - A wish is finished only by an exact check: a basic piece, or a piece already built, matches every cell the wish cares about.
  - It tries k=1 first; wishes still open get k=2, then 4, then 8.
  - **Whole-repo planning:** all public wishes of a repo share one table. The same sub-wish is built once, and an open wish may be finished by any piece already built anywhere in the repo.
  - **Alone:** the same code, but with one public wish at a time.
- **New repo text:**
  - Basic pieces are written inline. These are the builder's own 66 pieces of up to 4 parts, not from the old code.
  - Every other piece is a helper with one decision, named by a hash of what it does (`n_xxxxxxxx`).
  - Then come the public functions.
- **EDIT:**
  - The rest of the repo is kept.
  - Only the changed wish is planned, and it may reuse built pieces.
  - Pieces nobody needs any more are removed.
  - For comparison, the whole edited repo is also planned again from scratch.
- **`verify.ts` (independent of the builder):**
  - It reads the old code and parses the new repos as text.
  - **Checker A** runs the code directly: old with real calls and parameters, new with helper calls.
  - **Checker B** inlines everything and runs core.ts `behavior2`.
  - It also does the structure checks.
- **`look.ts`** prints real examples and lists old-code pieces found in the new code.

## Results, final run (150 repos, seed 777) [TESTED]

| Item | Result |
|---|---|
| READ: wish = old behaviour | 0 mismatches (2,607 functions + 150 edits, both checkers) |
| (a) wrong programs | 0 (checker A), 0 (checker B), 0 disagreements, 0 in builder's own check |
| (f) visible "can't" | 0 whole-repo; 4 when built alone |
| Solved by | k=1: 2,594; k=2: 9; k=4: 1; k=8: 3 |
| (b) old names in new code | 0 |
| (b) old lib/helper code (≥5 parts, as used) found in new code | 101 of 2,865 (3.5%); same check against an unrelated repo: 46 hits |
| (c) new public function written the same as the old | 14 of 2,607 (0.5%) |
| (c) old subtrees (≥5 parts) found in new code | 165 of 5,990 (2.8%) |
| (c) size per public function | old 14.3 parts, new 11.5 |
| (c) functions per repo | old 28.5 (11.1 lib + helpers), new 46.6 (one decision each) |
| (d) checks | whole 18,408 vs alone 42,847 (0.43); median per repo 0.88; whole ≤ alone in 149 of 150 repos |
| (d) checks without the costliest repo (66) | whole 18,209 vs alone 37,813 |
| (d) helper pieces | whole 4,336 vs alone 4,977 (0.87); 460 pieces shared by 2+ public functions |
| (e) edits | 150 of 150 correct, 0 "can't" |
| (e) other lines changed | 0 of 7,161 |
| (e) other public functions | all still exact; 0 dangling references |
| (e) edit size | 234 lines added, 273 removed; 762 checks vs 16,640 for a full re-plan (4.6%) |

- **Whole planning finished 4 wishes that failed alone:** repos 66, 73, 84 and 101. It finished them by reusing pieces built for other public functions.
- **The 1 repo where whole planning cost more:** repo 19, 1,113 checks vs 428. Reuse sent its one hard wish down a longer path.

## Pass lines (from PASS_LINES.md, written before the final run)
1. READ 0 mismatches: **PASS** (0).
2. (a) 0 wrong, both checkers plus the builder's own check: **PASS**.
3. (f) "can't" ≤ 2%: **PASS** (0%).
4. (b) 0 old names; builder ran with the old code moved out; old code found ≤ 5%: **PASS** (0 names; "data/old exists now: no"; 3.5%).
5. (c) the same as old ≤ 5%; old subtrees ≤ 10%: **PASS** (0.5%, 2.8%).
6. (d) whole < alone; whole ≤ alone in ≥ 90% of repos; pieces ≤ 0.95 × alone: **PASS** (18,408 < 42,847; 149/150 = 99%; 0.87).
7. (e) every edit correct; 0 other lines changed; 0 dangling; edit checks ≤ 10% of a full re-plan: **PASS** (150/150; 0; 0; 4.6%).
8. CPU under 60 minutes: **PASS** (about 5 minutes).

## 3 real examples (final run)

**1. Four old functions become one new piece (repo 5, api.f1).**
- Old:
  - `api.f1() = (if (y + y) then helpers.step(3) else lib.clampish(x))`
  - `helpers.step(a) = lib.bump(2, x, 1)`
  - `lib.bump(a,b,c) = (if b then c else (a + b))`
  - `lib.clampish(a) = (if a then a else a)`
  - Inlined, that is 14 parts.
- New: `export api.f1 = n_3df23a43` and `n_3df23a43 = (if (if y 0 1) x (if x 1 2))`. That is 7 parts in a new structure.
- Hand check:
  - x=0, y=0: old takes the else branch, `clampish(0)` = 0. New: `(if y 0 1)` = 1, so it gives x = 0. Same.
  - x=2, y=5: old gives `step` = 1. New gives `(if x 1 2)` = 1. Same.

**2. A dead branch is gone (dev run, repo 0, api.f0).**
- Old: `(x + 3) + helpers.norm()`, where `norm` = `lib.clampish(x+x, y+3)` = `if (y+3) then 2x else 2`.
- `y+3` is never 0, so the else branch never runs.
- New: `n_c978d770 = (add (add x x) (add x 3))`, which is 3x + 3. Same 256 outputs, simpler code.

**3. The edit (repo 5).**
- api.f1 changed to `helpers.gate() + (helpers.step(x) + x)`.
- Diff of the new repo: 1 old piece removed, 2 new pieces added (`n_a75ee9df = (add (add x x) 1)`, `n_f1b1a0d0 = (if (if x 0 1) 2 n_a75ee9df)`), and the `api.f1` line changed.
- No other line changed.

**A hard case (dev run, repo 10, api.f12).**
- The wish is 10x + y + 2. With only add, it needs a long chain of 2x steps.
- k=1 gave "can't". k=8 found it after 3,235 checks. That one wish is most of that repo's checks.

## Honest limits
- **The edit result follows from the design.** Pieces are named by what they do and old decisions are frozen, so other lines cannot change. The test shows this holds (0 of 7,161) and that it is cheap (4.6% of the checks). Re-planning everything from scratch also changed 0 other lines here, because the model always makes the same choice for the same wish.
- **"No old code" means the builder never saw it** (folder moved away, only numbers passed). The 101 matches are tiny sums like `(add (add x x) (add x x))`. Such small matches are unavoidable with a vocabulary this small; an unrelated repo gets 46 hits. The own repo has more hits, likely because the same wish leads to the same small piece. This is a guess, not proven.
- **Sharing comes only from equal sub-wishes and reusing built pieces.** The model does not choose splits so that pieces can be shared, so there is no taste for sharing yet. The pieces saving is modest (13%). Most of the check saving comes from a few hard wishes (without the costliest repo: 0.48).
- **The new structure is one decision per function.** That is many tiny functions (46.6 per repo vs 28.5 old). It is a different structure, but not a "better" one. Taste is not trained.
- **The toy is small:** 256-number wishes, no state, no outside world, an add/if language without mul, public functions of at most 30 parts. Deep linear wishes are the weak spot (the hard case above).
- **The old repos are random,** not real code. Many old pieces partly collapse (for example `if a then a else a`).
- **The checks count is my own counting:** 1 per wish looked at, plus 1 per split tried, as in the splitter test. Matching against already-built pieces counts as part of that one look.

## TESTED vs PROPOSAL
- **TESTED:** everything in Results and Examples (toy language, 150 repos, seed 777; dev run of 20 repos, seed 1).
- **PROPOSAL:**
  - a proposer that prefers splits whose children are already built (taste for sharing);
  - joining one-decision helpers into larger functions (taste);
  - real code, where READ must pull the exact intent out of real behaviour.

## Files (C:\Users\ilver\Desktop\AI\toyworld\rebuild\)
- `gen_old.ts` (old repos + wishes + edits)
- `builder.py` (rebuild from wishes only)
- `verify.ts` (two checkers + structure + edit)
- `look.ts` (examples, old-code matches)
- `run.sh` (whole pipeline, hides the old code while building)
- `PASS_LINES.md`
- `data/old/` (old code: `old_final.json`, `oldsrc_final.txt`)
- `data/wish_final.json`, `data/edit_final.json`
- `data/new_final/repo_<id>.txt` and `repo_<id>_edit.txt`
- `data/results_final.json`
- `data/final_run_log.txt`
- dev versions of the same files: `*_dev*`

## How to re-run (Git Bash, about 5 minutes)
- Final: `sh toyworld/rebuild/run.sh final 150 777`
- Dev: `sh toyworld/rebuild/run.sh dev 20 1`
- Examples: `node toyworld/rebuild/look.ts final 5 api.f1`
- Old-code matches: `node toyworld/rebuild/look.ts final overlap`

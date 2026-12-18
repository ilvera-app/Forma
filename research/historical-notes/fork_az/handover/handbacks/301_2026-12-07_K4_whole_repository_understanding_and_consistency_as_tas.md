time: 2026-12-07T22:53:27.882Z
source: agent-ad5b60b77a4424375.jsonl
(helper output, saved verbatim; not owner text)

# K4: whole-repository understanding, and consistency as taste (2026-12-07)
The Write tool refused REPORT.md ("subagents return findings as text"), so the full report is in this hand-back. Files are in C:\Users\ilver\Desktop\AI\fork_az\guided\k4\. Plain words. Pass lines were written first in PASS_LINES.md and not moved. All numbers come from my scripts. I read 30 examples.

## Verdict in one line
Part 1 works: one script builds a repo model for all 454 repos with 0 parse failures. Part 2 FAILS. "Consistency with its own repo" does not predict the better side. Refactor pairs: 30%, wrong way round. Bug fixes: 32%, wrong way round. Three other ways of building the repo model give 36% to 56%. No line passed.

## 1. Audit: what the main line already knows about a repo
- **e2e/mind.py:** one concept graph per library, 20 libraries, 181 function nodes (key `file::name`). Each node holds migration state: lifted, recorded calls, intent facts, typed form, proof level, clippy, gate verdict. There is also one library node (crate, build, report). tp2 adds call edges inside a library as attention bias.
- **in1:** 139 intent facts over 20 libraries.
- **lc1:** 408 requests, written by one AI and not by real users. End-to-end function match is 0.85-0.88 and checked-statement F1 is 0.79-0.84. Most of the gain comes from the graph, not the language model.
- **tp2:** the transplant gives +0.037 AUC, but a scrambled copy gets the same, so no knowledge was gained.
- **ft1:** 3 of 27 functions rebuilt (11%).
- **Coverage:** 20 small libraries and 181 functions, hand-picked and frozen. Nothing for the 454 repos.
- **Missing for "it knows where everything is, the naming, the architecture":**
  1. No naming conventions (casing, verbs, prefixes).
  2. No layout (which folder holds what, entry points, tests).
  3. No style or idiom counts.
  4. The graph only covers pure functions that run. Classes, `this` and other packages are out (ft1 gap list).
  5. No "where would this change go / what would you call it" test.
  6. Never run on a repo with history.
- K4 Part 1 fills 1-3 and part of 4, for parsing only. It does not fill 5 and 6.

## 2. Part 1: the repo model (built, parse-only)
**Files:** repomodel.js (parser, about 100 pattern events, n-gram model), profile_repo.js (the repo model), profiles/<repo>.json (454 files), profiles_summary.json.
**Safety:** files are read with read-only `git cat-file` and parsed with the TypeScript parser. Nothing from the repos is run.

**What one profile holds:**
- files and test files
- package.json entry points
- folder layout and file-name casing
- test layout and framework
- top-level symbols (kind, line) and exports
- module import graph (relative imports resolved to files)
- call graph (name based)
- naming (casing and length by kind, common parameter and variable names, verbs, prefixes, suffixes)
- error style
- house rules (majority choice and its share per pattern group)
- function shape (median and p90 of size, nesting, params, width)
- the full style profile (exact counts)

**Numbers over the 454 repos at HEAD:**
- 0 parse failures.
- Median repo: 4 source files, 27 functions, 9 top-level symbols, 129 distinct style patterns (p90 504, max 2,509).
- 332 repos have tests. Frameworks: describe/it style 318, assert 74, tape 63, node:test 52, vitest 42.
- Style is very uniform inside a repo. Median share of the main choice: semicolons 100%, quotes 98%, `===` 100%, const/let/var 89%.
- Across repos: single quotes 357 vs double 81. Semicolons yes 313 vs no 132. Indent 2 spaces 199, tab 97, 4 spaces 53.
- Call edges resolved inside the repo: 11,789. Not in the repo (builtins, other packages): 55,470.

**Known holes:**
- Exports are undercounted for `module.exports = <expression>`. I re-ran the profiles to also record export forms; only 11 repos show no export at all.
- The call graph merges equal names.
- Class members are not nodes.
- The repos are tiny (median 4 files), so "architecture" here is shallow.
- The profile itself was only read by hand on two repos (bytes, ansi-colors).

**Sanity check that it is a real house style:** the own-repo model gives fewer bits than a random other repo's model for 90.6% of 1,463 functions. Against the all-repos model it wins only 46.8%. The median repo has 7.8k training tokens; the global model has 3.6M.

## 3. Part 2: consistency as taste (pass lines were written first)
**Score:** bits per token of an order-3 language model trained on the OTHER code of the same repo at the parent commit. The function is cut out of its own file. The same model scores both sides.
**Dimension scores:** idiom, format, errors, naming, structure.
**Controls:**
- all-repos model (own repo removed)
- model of a random other repo
- swapped sides
- "shorter"
- coin

CIs are repo-bootstrap, 95%. Files: run_pairs.js, analyze.py, analysis.txt.

### (a) 454 verified refactor pairs (147 repos)
Line: after is more consistent in >= 62%, CI low >= 55, and >= +4 points over the global model.

| model | after more consistent | note |
|---|---|---|
| MAIN (parent commit, as written first) | 30.3% [24.8, 36.7], n=433 | FAIL, wrong way round |
| all-repos model | 47.1% [39.3, 55.5] | repo minus global = -16.8 points |
| random other repo | 44.4% | control, coin-like |
| swapped sides | 69.7% | just 100 - x |
| shorter = after | 55.5% [44.9, 64.7], n=348 | known 57-58% |

**Why the main number is upside down:** the repo model learned the OLD code. The old function was already written in that style, and any edit adds tokens that look new.

**Sensitivity runs.** I ran these after seeing the main result, so they are not pre-registered. All of them remove near-copies of the function from the training files.

| variant | after more consistent |
|---|---|
| V1: repo model at the CHILD commit (other files already changed) | 54.3% [45.3, 62.6] |
| V2: parent commit plus copy filter | 36.9% [30.0, 43.8] |
| V3: repo at its LATEST commit (where it ended up) | 55.7% [49.7, 62.1] |

- No variant reaches 62% or CI low 55.
- V3 is the same as "shorter" (55.5%). It is +8.6 over the all-repos model, but the absolute line fails.
- Removing the 21 pairs that only change semicolons, quotes or commas changes nothing (30.8%).
- **Verdict: FAIL.** The drop rule applies (V1 and V3 are at 54-56%): house style adds nothing over "shorter" here.

### (b) real bug pairs: 1,012 verified (186 repos). Eval half (md5 mod 3 = 0): 320 pairs, 58 repos

| | fix more consistent |
|---|---|
| MAIN, all 1,012 | 32.2% [28.3, 36.2] |
| MAIN, eval half | 37.3% [31.7, 43.0] |
| V1 / V2 / V3 (all) | 46.4% / 37.7% / 47.1% |
| all-repos model | 56.2% [52.2, 60.0] |
| "longer = fix" (858 decisive pairs) | 76.0% [70.9, 80.6] (night5 had 82% on its 146 usable pairs) |

- **FAIL.** The fix is not more consistent.
- Where the fix is not longer (256 pairs), the repo score is 31.7% (main) or 55-56% (V1, V3, CI lower 45-46). No signal beyond length.
- Idiom gives 63% for the fix in V3, but only where the fix is longer (70%). Where it is not longer it is 39%. That is the effect of fixes adding normal-looking code, not taste.
- The "structure" score gives 74% for fixes that are not longer and 15% for longer ones. It measures size.

### (c) does consistency rise over a repo's life?
**Test:** 5 snapshots per repo (20% to 100% of commits). Each file is scored by a model of the other files with equal training size.
- First run (>= 6 files): 19 repos, bits fall in 26%.
- Looser run (>= 4 files): 36 repos. Bits RISE over time in 26 of 36 (72%). Sign test p = 0.006 for rising. Share that fall: 27.8% [13.9, 41.7].
- **Controls:** shuffled-time control 50%. The random-other-repo model stays flat (mean slope 0.001).
- No convergence is seen. Code gets less like the rest of its repo as the repo grows. I do not know why. Maybe more kinds of files, or newer syntax creeping in. I did not test this.
- Only 36 of 454 repos qualified (>= 40 JS/TS commits and enough files).
- **FAIL.**

### (d) which dimensions carry signal
Refactor pairs, "after more consistent" (main / V1 child / V3 latest). Line: >= 58%, CI low > 50, and +2 over global.
- idiom: 44.4 / 59.9 [51.8, 67.7] / 55.6
- format: 38.2 / 54.1 / 49.7
- naming: 50.0 / 56.5 / 57.8 (n about 120, CI about 43-71)
- structure: 50.5 / 52.4 / 48.3
- errors: only 2 decisive refactor pairs, and 42 of 1,012 bug pairs. Not testable. The functions are tiny.

Nothing passes cleanly. The one weak lead is idiom under V1 (59.9%). That variant can leak (other files change in the same commit). The same score for bug fixes is a length effect. I call it "no signal" until a held-out later-commit test says otherwise.

### Hand check: 30 random refactor pairs, main model
- **Direction right: 6.** Examples: qs avoids `.push`, which is unusual for that repo, and the model calls the before side more typical. filesize rewrites a ternary as if/else.
- **Direction wrong: 9.**
  - 6 of the 30 are "drop the semicolons everywhere" commits (markdown-table, stringify-entities, unist-util-is, parse-entities). The repo moves to the NEW style, and the old-state model calls that inconsistent.
  - A rename of an anonymous function to a named one "to be consistent" (marked).
  - Use of a helper the repo already has (dompurify `objectHasOwnProperty`).
  - A new constant replacing `''` (inline-style-parser).
- **Cannot say: 15.** These are type-only edits, perf tricks and small renames.

The model is not right even where a human can judge. Many refactors are repo-wide moves to a new style, so "after" is consistent with the future, not the past. V3 (the latest repo) is therefore the fairest test, and it is near a coin.

## 4. How the repo model would drive "where does a change go / what to name it" (DESIGN ONLY, untested)
- **Where.** Score each file by:
  - (a) the share of the function's callees and callers already living there (call graph);
  - (b) the same verb or word prefix among its existing functions;
  - (c) the entry/export rule from package.json main and the layout (public goes to the entry file or a re-export, a helper goes next to its single caller);
  - (d) for tests, the test layout (a mirrored `test/` folder, or `*.test.js` beside the source).

  Pick the top file, and ask the owner when the top two are close.
- **Name.**
  - Casing shape from the repo's counts for that kind (fn, param, var, const).
  - First word from the repo's verb list.
  - Reuse repo words (parameter names like `options`, `value`).
  - Never reuse an existing top-level name (dupNames count).
  - Length from the repo's length buckets.
- **Cheap first test (not run).** Hold out one function per repo and hide its file and name. Predict the file from its callees plus verb, and the name from its body. Success means the file beats "same file as most callees" in top-1, and the name's shape and verb match. The pass line is set before running.
- **Lesson from this test.** Do not rank by "surprise vs the old code": it punishes every change. A surprise score must use the repo as it ends up (latest), and only to flag outliers, not to choose a side.

## 5. Plain summary
- **Built:** a repo model that parses any JS/TS repo, with 454 profiles. This is real and reusable.
- **Not found:** any sign that "consistency with the repo" is taste. Two refactor tests and one bug test, with four ways to build the model: nothing reaches the line. The controls and size effects explain what is left.
- **Weak spot:** the repos are tiny (median 4 files, 7.8k training tokens), so a per-repo language model is thin. A test on big repos could differ. Not tested.
- **Caveats:**
  - V1-V3 were chosen after seeing the main run.
  - Function fragments are parsed with wrappers. I recorded the parse errors per side but did not filter by them.
  - The global vocabulary is chosen from all repos, including the one under test (a tiny leak).
  - Machine load starved my Idle jobs, so they ran about 1.5 hours.

## Next ideas (3)
1. Judge by the repo's FUTURE. Label each refactor by whether the repo's next 20 commits kept the style or undid it (survival), on big repos. Taste is what lasts, not what is typical.
2. Use the repo model for placement and naming (section 4), with a pass line written before running. It needs no taste ground truth, and the 454 profiles are ready.
3. Treat style commits as their own class: the repo-wide moves (semicolons, var to const, quotes). Predict them from the linter and prettier config in package.json, so the "after" side is checkable without any model.

## What would make me drop this line
- "Consistency = taste" is already dropped: the (a) and (b) drop rules are met.
- Keep the repo model (Part 1) and the placement/naming use.
- Drop the whole K4 line if idea 2 also fails to beat "same file as most callees".

## Files (all in C:\Users\ilver\Desktop\AI\fork_az\guided\k4\)
PASS_LINES.md, repomodel.js, profile_repo.js, run_pairs.js, run_variants.js, run_variants3.js, time_trend.js, time_trend2.js, mk_tasks.py, analyze.py, analyze2.py, analyze_time.py, handcheck.py, tasks.jsonl, pairs_scores.jsonl, variants_scores.jsonl, variants3_scores.jsonl, time_scores.jsonl, time_scores2.jsonl, analysis.txt, analysis2.txt, analysis_time1.txt, analysis_time2.txt, profiles/, profiles_summary.json.

**Machine:** Idle priority and at most 2 processes of mine. No repo code was run. Nothing was changed in e2e/, pv4/, night*/ or the Lean kernel. Disk C had 96 GB free at start. My jobs have all finished; none are left running.

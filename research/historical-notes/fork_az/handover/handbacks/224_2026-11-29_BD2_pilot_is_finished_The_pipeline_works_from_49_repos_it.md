time: 2026-11-29T10:20:12.209Z
source: agent-a5c21457e5987a705.jsonl
(helper output, saved verbatim; not owner text)

BD2 pilot is finished. The pipeline works: from 49 repos it found 388 test-verified bugs, and 256 of those are "clean". That is 16 times our old set of 16. A hand check of 20 rows shows the clean filter is needed: the plain verified count includes new features too.

**What was done**
- **Repos:** 50 small npm libs cloned into bd2\repos over public https: the 19 from e2e (leb128 has no repo; cron-parser took its place) plus 31 similar ones. 49 had bug-fix candidates.
- **Candidates:** 1648 commits. Each has a fix word in its message (fix, bug, issue #, regression), changes source code, and adds or changes a test.
- **Sample:** at most 30 per repo, spread evenly over history. 669 were tried.
- **The check:**
  1. At the fix commit, the changed tests must pass.
  2. Then every non-test change goes back to the parent version (so: parent plus only the new tests), and the tests must fail.
  3. If a build step fails at the parent, the commit is not counted.
- **Recorded per bug:** the changed functions before and after (TypeScript parser), the failing test output, the diff, and a kind label from a simple diff rule.

**Counts**
| level | count | meaning |
|---|---|---|
| verified | 388 | passes at fix, fails at parent |
| strict | 338 | parent failure is not an import error, and the fix changes a function that already existed |
| clean | 256 | strict, and the commit title says fix, bug, regression or issue # (not "feat") |

Of the 669 tried, 235 failed at the fix commit itself. The main reasons: old tools that never get installed (make, grunt, babel, evalmd, nodeunit), test runners that fail without full coverage, and Node 24 import errors. 40 were tried where the tests also passed at the parent, so they were dropped.

**Hand check of 20 random rows**
- 13 are real bugs and 7 are new features with tests (for example "Add support for multiple aliases" and "feat: add trim option").
- Inside "strict", 10 of 16 are real bugs. So strict alone lets features in.
- The title rule kept 12 of the 13 real bugs and dropped all 7 features. That is why "clean" is the number to use.
- Kind label was right on about 10 of the 13 real bugs.

**Kinds (clean)**
| kind | count |
|---|---|
| other | 67 |
| regex | 63 |
| missing check | 57 |
| wrong condition | 35 |
| wrong API | 32 |
| ordering | 2 |

No off-by-one was found by the rule.

**Yield and time per repo**
- **Best (clean / tried):** url-parse 27/30, picomatch 19/28, dayjs 18/30, shell-quote 17/24, semver 13/30, yargs-parser 12/30, js-yaml 11/30.
- **Zero:** cron-parser (a date test fails even at the fix commits), minimatch (tap setup), he, fast-deep-equal, word-wrap.
- **Time:** about 117 machine-minutes in total, about 10.5 s per tried commit, mostly one process at a time. Most repos took 0.2 to 7 minutes. validator hit the 15-minute cap.
- **Install fix:** skipping lint and release tools during npm install cut install time from 108 s to about 20 s.

**Projection (a proposal, not measured).** This scales our 50 hand-picked repos. Random npm repos will give less.
- **1000 repos:** about 12,000 clean bugs if every candidate is tried (about 5,200 at our 30-per-repo cap). About 4 machine-days at our speed.
- **10000 repos:** about 120,000 clean bugs, about 41 machine-days.

**Things to know**
- **PC sleep:** the PC slept or paused for about 10.5 hours during the validator run. I threw that timing away and reran validator, so the times above do not include it.
- **Pause:** I paused when you asked, and resumed with one process at a time, Idle priority, OMP_NUM_THREADS=2.
- **Changes during the run:** I fixed the verifier mid-run (missing test runner, build steps, tap and coverage flags). Repos that ran before those fixes kept the older code, except validator and json5, which I reran. Rerunning the zero-yield repos would likely raise the counts; that is untested.
- **Disk and cleanup:** bd2 uses 268 MB, and C: has about 309 GB free. All my processes and temporary install folders are closed and removed. The git worktrees stay (small) so a repo can be rerun.

**Next steps (proposals, untested)**
- Install old tools when a commit needs them (make, grunt, babel, nodeunit).
- Fix the minimatch tap setup and the cron-parser date test.
- Try every candidate instead of 30 per repo.
- Pick repos automatically from the npm registry.

Files are in C:\Users\ilver\Desktop\AI\bd2:
- out\bugs.jsonl
- out\summary.md
- out\RESUME.md
- out\candidates.jsonl
- out\per_repo\
- mine.py
- verify.py
- run_all.py
- summarize.py
- show.py
- funcs.js

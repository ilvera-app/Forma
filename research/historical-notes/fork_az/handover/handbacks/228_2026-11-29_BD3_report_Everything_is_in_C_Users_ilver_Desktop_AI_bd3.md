time: 2026-11-29T18:01:03.740Z
source: agent-af678fbf6360670b0.jsonl
(helper output, saved verbatim; not owner text)

BD3 report. Everything is in C:\Users\ilver\Desktop\AI\bd3\. bd2 was not changed.

**Where it stands:** The full run is still going: 2 workers at Idle priority, about 27 repos an hour, so about 36 more hours. I am handing back after the 30-repo yield test and the first ~100 repos, as agreed. The workers are separate processes and should keep going after I stop. I can't promise they survive a reboot or a closed session. Check with: `Get-CimInstance Win32_Process -Filter "Name='python.exe'" | ? CommandLine -match run_bd3`

**1. Repo list**
- Picked automatically from the npm search API using about 230 topic keywords. 57k packages found.
- Filters, in order:
  - ≥20k downloads a week, and a GitHub repo.
  - Not one of the 50 bd2 libs, the 20 e2e libs, or the bd2 repo URLs.
  - A real test script, not a monorepo subfolder, package under 3 MB.
  - On GitHub (checked through gh, read-only): not a fork, JS or TS, repo under 60 MB, at least 30 commits.
  - The test script names a test runner.
- 2317 passed. I kept the 1100 most downloaded (the smallest has 6.5M downloads a week).
- Files:
  - `out/repos_selected.jsonl`: the 1100, each with a `why` field.
  - `out/repos_yield30.jsonl`: 30 random ones for the yield test.
  - `out/repos_main.jsonl`: the other 1070.

**2. Yield: same 30 repos, before and after**

| | before (bd2 method) | after (v1) |
|---|---|---|
| tried | 289 | 322 |
| strict | 83 | 146 |
| clean | 64 | 119 |
| machine time | 2.2 h | 1.9 h |

That is about 1.9x the clean rows, in less time. Biggest gains:
- magic-string 2 → 18: vitest needs vite. bd2 used `--legacy-peer-deps`, which skips it. v1 tries a normal install first and falls back to legacy mode.
- http2-wrapper 0 → 11: new per-test mode, explained below.
- big-integer 6 → 16: karma/browser setup. v1 runs jasmine directly.
- mdast-util-directive 0 → 6: a broken build step (tsc) no longer fails the run. The tests decide.
- Smaller fixes:
  - TZ=UTC.
  - Stopped forcing colors off. bd2 set NO_COLOR, which broke color libraries' own tests.
  - Makefile test steps read without `make`.
  - grunt/gulp/unknown scripts fall back to the runner listed in devDependencies.
  - babel register added for mocha.
  - Lint steps skipped.
  - `test/*.js` globs expanded (Windows cmd does not expand them).
  - Missing old runners (vows, jasmine-node, lab) installed.
  - mocha `.ts` tests get ts-node or tsx. This last fix was added mid-run and checked on a tiny example only, not yet on a real repo.

**Per-test mode (new):**
- If a test file does not fully pass at the fix commit, v1 compares single tests. Reporters are switched to TAP or verbose output.
- A row counts only if all three hold:
  - At least one test passes at the fix and fails at the parent in two separate parent runs (guards against flaky tests).
  - No test that fails at the fix passes at the parent.
  - It still meets the bd2 strict rule.
- Rows have `granularity` (file or test), `flipped_tests` and `fix_failing_tests`.
- I read 4 per-test rows by hand: all are real fixes.

**3. Main run**
- Resumable: one state file per worker in `out/main/`. The 30 yield-test results are merged in.
- Limits: 30 candidates per repo, 15 min soft stop and 18 min hard kill per repo, `--ignore-scripts`, 120 s test timeout, disk checks.
- Cleanup: each repo's node_modules and worktree are deleted after it. Clones over 20 MB are deleted.
- Main allowed 2 workers. Worker 2 pauses itself while total CPU is over 70%, and that has happened a few times.
- CPU is usually 15–60%. I saw one short spike to about 90%; I could not see what caused it.
- bd3 uses 0.8 GB. C: has about 306 GB free.

**Results so far (133 repos: 103 main + 30 yield):**
- 1359 candidates tried, 617 verified, 530 strict, 396 clean.
- Of the 396 clean: 350 are file-level and 46 per-test.
- Split by repo: train 348, dev 17, test 31.
- 16 repos had no candidates.
- That is about 3.0 clean per repo. If that holds (a guess, not measured), all 1100 repos give about 3300 clean.

**Output files:**
- `out/bugs.jsonl` (bd2 format plus `small`, `clean`, `split`) and `out/summary.md`. Rerun `python -I summarize.py main` to refresh them.
- `out/progress.md` has one line per 100 repos. First line, at 101 repos: 331 clean.

**4. Hand check of 20 random clean rows**
- Done at 133 repos, not 300, because I am handing back now. Rows are in `out/handcheck_133.txt`.
- I judged them by commit subject and the start of each diff only. I did not rerun them.
- 18 are clearly real bug fixes. 2 are borderline: a logform "coverage" commit that also fixes a missing space, and a base rename fix. No features.
- The check at 300 repos is still to do: `python -I show.py 20 300`

**Problems and caveats:**
- v1 code changed a few times during the runs. The 5 yield-test repos it affected were redone. The vows/jasmine-node/lab and TS fixes only apply to main repos that started after them.
- Some losses stay:
  - native modules like canvas need a C++ build, which `--ignore-scripts` skips;
  - browser-only tests (phantomjs, karma);
  - network or timing tests;
  - heavy repos that hit the 15–18 min limit (webpack-dev-middleware, chokidar, undici, send).
- Clean rows can repeat a repo a lot (micromatch shows up 3 times in 20).

**To resume, check, or stop:** see `out/RESUME.md`. In short: rerun the same two Start-Process commands (`run_bd3.py main out\repos_main.jsonl v1 1000000 0 0/2` and `... 1/2`). Finished repos are skipped. Stop with `taskkill /F /T /PID <pid>` for each worker.

Main files, all in `C:\Users\ilver\Desktop\AI\bd3\`:
- `select_repos.py`
- `run_bd3.py`
- `verify.py`
- `summarize.py`
- `show.py`
- `out\RESUME.md`
- `out\summary.md`
- `out\progress.md`
- `out\bugs.jsonl`
- `out\yield_v0\summary.md`
- `out\yield_v1\summary.md`

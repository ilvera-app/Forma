time: 2026-11-28T20:44:31.707Z
source: agent-a5c21457e5987a705.jsonl
(helper output, saved verbatim; not owner text)

BD2 is paused because the owner needed the PC. I started no new process after your message. My only leftover was a log-watch task, and I stopped it. The resume note is at C:\Users\ilver\Desktop\AI\bd2\out\RESUME.md.

**Where it stands:** 3 of 50 repos have been run so far. 7 commits passed the check (fails before the fix, passes after). That is too few to project from, and summary.md and the 20-row hand check are not done yet.

**Done:**
- **Repos:** 50 libraries cloned into bd2\repos over public https. Some clone addresses needed fixing:
  - Four repos had moved or renamed: HumanizeDuration.js, filesize.js, validator.js, bytes.js.
  - "tj/commander" turned out to be a Ruby project, so I switched to tj/commander.js.
  - leb128 has no repo, so cron-parser took its place.
  - Repos use 0.22 GB of disk. C: had about 308 GB free when I last checked.
- **Bug-fix candidates:** 1648 commits across 47 repos (in out\candidates.jsonl). Each one has a fix-type word in the message, changes source code, and adds or changes a test. The biggest are validator (339), dayjs (215), qs (205) and js-yaml (100). kind-of has 0. I did not count the three repos that were cloned last.
- **The check itself:** at the fix commit, the changed tests must pass. Then every non-test change goes back to the parent version (that is: parent plus only the new tests), and the tests must fail.
  - For each verified bug it saves: the changed functions before and after, the failing test output, and a bug kind label from a simple diff rule.
  - A separate "strict" flag marks the cleanest cases: the parent failure is not an import error, and the fix changes a function that already existed.
  - npm install runs with --ignore-scripts, tests have a 120 s timeout, everything runs at Idle priority, at most 2 at a time.

**Results (tested):**
- **querystringify:** all 6 candidates verified, all strict. I read the test output for all 6 and they are real bugs. One example: "Don't throw on invalid input", where the parent crashes with "URI malformed".
- **tinyduration:** 1 of 1 verified, strict. I have not looked at this one by hand.
- **markdown-table:** stopped part-way. Its one verified commit, "Rewrite algorithm", is probably not a clean bug.
- **Timing:** npm install is the main cost, about 100 to 110 s per repo. The tests themselves take about 1 to 5 s.
- **Untested:** after the run started I changed the verifier to skip lint and release tools during npm install, to make installs faster. That change has not been run yet.

**Left to do:**
1. Clean up the stopped markdown-table run (steps are in RESUME.md). Remove its node_modules link with `cmd /c rmdir` before deleting anything, so the delete cannot go through the link.
2. Test the faster-install change on one small repo.
3. Run the 47 repos not finished yet: `python -I run_all.py 30 15` (at most 30 candidates and 15 minutes per repo). Planned run time is about 3 to 4 hours; that is a guess, not measured.
4. Run `python -I summarize.py` to make out\bugs.jsonl and out\summary.md (repos, counts, kinds, yield and time per repo, and the 1000 / 10000 repo projection), then hand-check 20 rows.

Files are in C:\Users\ilver\Desktop\AI\bd2:
- mine.py
- verify.py
- run_all.py
- summarize.py
- funcs.js
- out\candidates.jsonl
- out\RESUME.md
- out\per_repo\

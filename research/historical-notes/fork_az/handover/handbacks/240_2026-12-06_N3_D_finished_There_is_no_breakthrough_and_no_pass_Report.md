time: 2026-12-06T04:23:53.025Z
source: agent-a5ab43be6dc35e653.jsonl
(helper output, saved verbatim; not owner text)

N3-D finished. There is no breakthrough, and no pass. Report: C:\Users\ilver\Desktop\AI\night3\d\REPORT.md. The ideas are in IDEAS.md in the same folder and the pass lines in PASS_LINES.md.

- **Ideas:** I wrote 10 new ones, all proposals. A short web check found every family known in part. The two I ranked cheapest were:
  - **Test-free judge:** can behaviour alone, with no test, tell the fixed version from the parent?
  - **Crowd pull:** does a real fix move a function toward what its twins in other libraries already do?
  The rest need repo installs (the old environments were deleted) or overlap with the twin factory (N3-A) or the dead mined-edit language.
- **Tests 1 and 2 (the two ranked top): STOPPED by my first kill line, so they were not run.** Both use the same data: 2,970 real parent/fix function pairs from 263 repos, run sandboxed on about 1,900 fixed probe calls (node `--permission`, no writes or child processes, cleared environment, network blocked).
  - A pair only counts if neither version needs an outside name, both give at least 2 different outputs, and the two differ on at least one probe.
  - Only 57 pairs from 33 repos qualified. After fixing the function loader it was 62. The line was 150, so this fails.
  - Cause: 1,503 pairs need helpers or constants from outside the function. About 810 failed to load as functions at first, and about 620 still do after the quick loader fix. That is the same wall N3-C hit.
  - I saw the 57-pair accuracy before deciding to stop (model 55%, "longer function = fixed" 82%). It is noise on 57 pairs and not a result.
  - The 82% is worth keeping: any test-free judge has to beat "the fixed version is longer".
- **Test 3 (replacement, data only): same-repo precedent. FAIL by my own control line.**
  - It uses 4,206 fix edits with a non-trivial edit shape, from 244 repos.
  - The same edit shape appears in another commit of the same repo 16.2% of the time, against 0.4% in a random other repo of equal size. That met the pass line (at least 2x and at least 15%).
  - The shuffled-shape control should have fallen to about 0.6%. It only fell to 5.8%, so the real signal is about 2.8x, not 36x.
  - Commit order is unknown, so a "precedent" may be from the future. This is also the mined edit language, whose reach was 8%. No claim.
- **Next step:** any "run the old function" idea first needs a function-plus-helpers extractor for the bug pairs. N2-A already did this for the pool. That is a build, not a test.
- **Changes:** everything is in night3/d. I ran no unsandboxed third-party code, spent no money, touched no Ilvera OS, and left no stray processes.

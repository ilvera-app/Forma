time: 2026-12-05T23:48:47.256Z
source: agent-aeb076844c0895408.jsonl
(helper output, saved verbatim; not owner text)

Night1/b (self-growth ideas) is done. No breakthrough: both real tests failed their pass lines. All ideas are proposals.

**Ideas** (details in `C:\Users\ilver\Desktop\AI\night1\b\IDEAS.md`; the web check was quick)
| idea | exists already? |
|---|---|
| 1. "Almost always true" rules in running code; the exceptions become self-made bug tasks | mostly yes (Engler "deviant behaviour", DIDUCE, mined metamorphic relations) |
| 2. Write changes as behaviour ("when the input is X, answer Y") instead of code | partly (Nopol, SemFix, Angelix, runtime enforcement) |
| 3. Regrow a repo one test at a time, giving free lessons | pieces exist; I did not find the combination |
| 4. Stock market of tiny concept agents | yes (Baum's Hayek machine) |
| 5. The right value is already computed in the failing run; just rewire it | close (value replacement, angelic debugging) |
| 6. Several rebuilds disagree and the old program settles it | yes (differential testing) |
| 7. Poke every point of a running program and learn the effects | largely yes (mutation-based fault finding) |
| 8. Breaker vs fixer self-play | yes (Self-Play SWE-RL 2025, Anchored Self-Play 2026) |

**Test A (idea 1), real bd3 bugs, old code vs fixed code**
- 381 picked, 363 run, 245 testable (117 had nothing loadable, 1 error; the other 18 were not run because of slowness).
- The real fix repaired an almost-rule in 13/245 = 5.3% (needed 15%): FAIL.
- The reverse control hit 6 bugs, so the ratio is 2.2x (needed 3x): FAIL.
- Without the crash rule it was 11/245 = 4.5% (needed 10%): FAIL.
- There is a small signal: 10 bugs only forward vs 3 only backward, p=0.046.
- My hand look at the 13: 6 clearly the real bug, 3 likely, 4 unclear or no.
- Only 28 of 330 almost-rules found in old code were repaired by the real fix, so as a task maker it is very noisy.

**Test B (idea 2), same runs**
- Fuzz inputs saw any behaviour change in only 60/245 bugs (24%).
- Of 44 judgeable bugs, 10 (22.7%) fit one "when" plus one "then" (needed 30%): FAIL. The random control was 0.5%.
- Over all testable bugs that is 4.1%. J1's code-edit language reached 8%, on a different bug set and measure, so this is no better.
- The 10 are weaker than the number looks: several just memorise one input, and most answers are a new fixed value that still has to be invented.

**What it teaches**
- Cheap self-made inputs mostly do not reach the changed behaviour.
- Running code tells you whether behaviour changed, not which behaviour is right, so self-made tasks need another source for the wish.

**Limits**
- I wrote the rule lists by hand, so this tests the base idea, not a machine inventing them.
- The changed files were given to the test.
- Fuzzing was simple (300 inputs; no async, classes or TypeScript).
- The repos' failing tests were not used as judge.

**Next, untested:** idea 3 is my best guess, because its wishes come from real tests. A cheap first check is whether its steps are about the size of real commits.

**Housekeeping**
- Untrusted repo code ran under Node permission mode (writes limited to the work folder, no child processes). Network was only blocked inside my script, which is weaker than a firewall. Runtime dependencies were npm-installed with scripts off.
- I deleted my work and envs folders; `night1\b` is now 43 MB. My last process check showed none of mine still running.
- During the run I saw another python process (not mine, left alone) deleting `j1\envs` and `j1\npmcache`.
- I did not add a line to `worldmodel\OVERNIGHT_LOG.md`.

Report: `C:\Users\ilver\Desktop\AI\night1\b\REPORT.md` (pass lines in `PASS_LINES.md`; code in `laws.mjs`, `runA.py`, `score.py`; per-bug data in `out\`).

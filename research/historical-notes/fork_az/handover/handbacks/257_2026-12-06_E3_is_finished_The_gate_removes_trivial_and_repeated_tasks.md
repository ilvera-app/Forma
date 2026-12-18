time: 2026-12-06T21:10:49.160Z
source: agent-a6b8f111520db0902.jsonl
(helper output, saved verbatim; not owner text)

E3 is finished. The gate removes trivial and repeated tasks, but the gate-on stream does not pass all my pass lines: L1 and L3 fail, only L2 passes. Everything is in `C:\Users\ilver\Desktop\AI\fork_az\e3\`. The files are REPORT.md, PASS_LINES.md, arena.py, runall.sh, analyze.py, analysis.txt, and out/ (72 small run files). The folder is 6.6 MB, and I did not touch e2e, pv4, the Lean kernel or Ilvera OS.

**Setup**
- 20 rounds, 3 seeds, 300 proposals per round, at most 60 admitted.
- Boolean world with B=1500 evals, number world with B=1000. B was set once on a separate calibration set, before the main runs, so plain enumeration solves about 31% of it.
- The solver is bottom-up enumeration with a library of learned sub-functions.
- I ran gate on, gate off, random grammar, and random grammar plus gate. Each used two proposer rewards and two solver versions.
- A line counts as passed only if it passes in all 3 seeds.

**Pass lines**

| Line | Gate on | Gate off |
|---|---|---|
| L1 diversity does not shrink | FAIL (bool 2/3 seeds, number 0/3) | FAIL (0/3 in both worlds) |
| L2 trivial under 5% | PASS (0% in both worlds) | FAIL (bool 19%, number 22%, 37% worst round) |
| L3 held-out rises 5 points or more | FAIL | FAIL |

- **L1, gate on:** the repeat rate is fine (novel fraction 0.95–0.98). What fails is size entropy and cells filled per round. The stream is narrow, about 8 cells per round against about 20 with the gate off. In the number world it also shrinks (cells 9.7 → 7.2).
- **L1, gate off:** it fails because repeats grow (novel fraction 0.67 → 0.50 in bool, 0.53 → 0.40 in number). Its higher entropy and cell counts are partly junk: 36–44% of its tasks are too easy and about 40% are too hard.
- **L3:** held-out solve rate does not rise reliably, with the gate on or off.
  - Solver v1 (the library as pre-declared) fell, for example bool 0.293 → 0.163.
  - Solver v2 gave +4 points in bool, in 1 of 3 seeds, and fell in the number world.

**Does the gate matter?** By the rule I wrote, yes, because gate off fails in all seeds. The effect is on trivial tasks and repeats, not on held-out solve rate. The gate also made the result independent of the proposer reward: with the "solve rate" reward, gate-off gets worse (35% trivial in bool, 50% in number) and gate-on stays the same. Gate on also lifts task difficulty over time, with mean true minimum size rising 5.5 → 6.5 in bool and 5.3 → 7.5 in number.

**Other findings**
- **Thinning stream:** admitted tasks per round fall under the gate, from about 59 to 16 in bool and from 32 to 7 in number. The pool of new tasks in the allowed difficulty band runs out. This was not in my pass lines.
- **Proposer adds little:** the adapting proposer (mutation plus size bandit) gave almost nothing over a random proposer when both use the gate. The gate does the work.

**Solver versus plain enumeration at equal node budget on the held-out set (3-seed mean)**
- **v1:** the library loses to plain enumeration everywhere (bool at B 0.163 vs 0.293).
- **v2:** it beats plain only in bool at B (0.333 vs 0.293, all 3 seeds). It loses at 2B and in the number world.
- **Random library:** a random library of the same size does as well as the learned one (bool v2 0.340 vs 0.333). The learned library is not shown to be useful.

**Deviations and limits (labelled in the report)**
- Solver v2 (library item costs 2, only items of real size 4 or more, 2 new per round, cap 20) was my change after seeing v1 numbers, so it is exploratory. I report both versions. No pass line was changed.
- Held-out tasks, proposals and library all come from the same random-program grammar, so this tests stream shape, not transfer.
- I checked per-round counts but did not read individual tasks by eye.

**Proposal, untested:** keep the exact gate, and add a way to refill the difficulty band, such as larger worlds or bigger proposer steps. Do not count on the library as the improving solver until it beats a random library (E5).

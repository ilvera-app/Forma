time: 2026-12-08T22:04:01.583Z
source: agent-ad98257256492ea1d.jsonl
(helper output, saved verbatim; not owner text)

TRIAD1 is done, and the main result is negative. The three-player loop runs fully on its own, but the learned teacher did not beat the plain fixed random source. Only the judge-anchor pass line (J2) is met. The full report with per-round tables is in `C:\Users\ilver\Desktop\AI\fork_az\guided\triad1\REPORT.md`, and I appended a milestone line to section 6 of `fork_az/MASTER.md`.

**What ran.** The closed exact boolean world (6 inputs, truth tables), 11 runs, rounds of about 3 minutes each:
- main run, 2 seeds, 32 rounds
- fixed-source control F, 2 seeds
- hand size-ramp curriculum
- frozen teacher
- frozen judge
- no-anchor judge
- no diversity archive
- a faster-teacher variant, MQ, 2 seeds, which I added after the main teacher turned out to barely move

Every solved program was re-checked by a second evaluator, and there were 0 bad in every run. The fixed test is 192 random circuits of size 9 to 20. I wrote the pass lines before any result (`PASS_LINES.md`). I stayed within 3 processes at BelowNormal and did not touch the protected folders.

**Results against the pass lines:**
- **T1, learned teacher beats fixed source by 15% at round 24 on size 15 and up:** FAIL. Tasks solved of 96 at round 24: main 88 and 89, faster teacher 88 and 92, fixed source 92 and 89, hand ramp 92. Pooled over two seeds, main minus fixed is -4 [-11, +3]. Early on the learned teacher is clearly worse (round 8: 50 vs 66).
- **T2, frontier grows 1 level per 3 rounds:** NOT MEASURABLE. Every arm hits the test top (size 20) by round 8 to 12.
  - Extra tests of 168 harder circuits (size 21 to 34) and low-budget runs also show the arms tied. Seed noise there is large (87 vs 108 for the two main seeds).
  - Gain from rounds 24 to 32 is about 1 task of 96 per 4 rounds and not shown to be above zero.
  - No growth law is claimed.
- **J1, judge ECE of 0.05 or less:** FAIL. Anchored judge ECE is 0.09 to 0.15.
- **J2, anchor-free judge degrades:** PASS, and this is the one clear win. The no-anchor ECE is 0.74 against 0.09 anchored, and the frozen judge is 0.69.
- **J3, focus judge accuracy:** FAIL as written. Pairwise accuracy on fresh exact pairs is about 0.91, but it is not clearly better than a size-only rule right after the hidden brief changes. The axis library grew from 3 to 6 axes in both main seeds.
- **A1 to A3, teacher, judge and archive each add something:** all FAIL. Every ablation difference is within ±4 tasks of 96, inside the paired intervals.
- **A4, teacher collapse:** the main teacher passes only because it barely moves. The 13x faster teacher collapsed onto one task family (probability 0.82 on one family and 0.84 on one size bin), though it did not collapse to impossible or trivial tasks.

**Other findings:**
- **Program-correctness head:** it accepts wrong programs about 25% of the time at p of 0.5 or more (21 of 86 and 27 of 85 verdicts in the main runs). At p of 0.9 or more it accepts nothing. The exact check is what keeps delivered programs correct.
- **Compute:** the main run used about 1.35 times the nodes of the fixed source (220M vs 162M at round 24) and still did not win.
- **Wiring:** the focus judge and the program-correctness head are measured on their own but not wired into the solver's training, so "judge ranks" is shown standalone only.
- **Failure modes:** the main teacher barely moves, and I only tried two learning rates. The test is saturated at 93 to 97% solved, so a teacher gain of 15% could not have shown. A harder test of truly minimal-size-hard functions is not built.

Seeds: the main run and the fixed source (F1 only 24 rounds) have 2 seeds each, the faster-teacher variant has 2, and each other ablation has 1. Differences of 1 to 4 tasks are noise.

Files are in `C:\Users\ilver\Desktop\AI\fork_az\guided\triad1\`:
- `REPORT.md`
- `triad.py`
- `analyze.py` and `analysis_out.txt`
- `posthoc.py`, `posthoc2.py`, `posthoc.json`, `posthoc2.json`
- `PASS_LINES.md`
- `progress_*.md`, `rounds_*.jsonl` and `sol_*.jsonl`

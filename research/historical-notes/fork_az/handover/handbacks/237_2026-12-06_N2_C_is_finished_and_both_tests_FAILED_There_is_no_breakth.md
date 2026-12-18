time: 2026-12-06T03:11:09.629Z
source: agent-a7142d8fb86214136.jsonl
(helper output, saved verbatim; not owner text)

N2-C is finished, and both tests FAILED. There is no breakthrough. The full report is C:\Users\ilver\Desktop\AI\night2\c\REPORT.md. The pass lines are PASS_LINES.md and PASS_LINES_2.md in the same folder, written before I counted.

**Data.** The old caches keep only verdicts. Saved solver questions existed for 3 functions of one library, so I rebuilt them. I ran a copy of the pv4 prover and e2e glue in night2/c/work, with the same proof rules, shorter time limits and no replay tests. It covers 89 typed functions, 16 libraries and 3,016 solver questions. Of the 89 functions, 57 came out PROVEN again; the rest hit my shorter limits or were unsupported, so I claim no verdicts from this rerun. Nothing in e2e/, pv4/ or the Lean kernel was changed. The only node call was tables.mjs under `--permission` with read access only. My processes are stopped.

**Test 1, proof soil: FAIL.** Names were removed, and the prover's own input-type assumptions, runtime-model questions and trivial questions were excluded.
- Real questions repeating in another library: 8 of 2,437 (0.3%), carrying 0.0% of solver time. The pass line was at least 15% repeating and at least 10% of time.
- The smallest-proving-part ("core") version repeats 37%, but 0.0% of time. The shuffled control reaches 21%, which fails the control line.
- The repeating shapes are all loop-counter and zero-check plumbing the prover writes itself, so the hand look found nothing about what a library does.
- Counter self-check: renaming and reordering a question gave the same shape 600 of 600 times. My first counter scored only 594 of 600, so I rebuilt it so it can only over-merge (repeat numbers are upper bounds). The first counter also found 0 repeats.
- Of the 3,016 questions, 2,607 were "is this branch possible". Only 52 were end goals (17 goal + 35 endq). Almost every equivalence is closed by rewriting before the solver sees it.

**New proof-side ideas:** I listed 6 ideas with prior art in REPORT.md and tested only the first one:
- fog proof (blurry to sharp)
- meaning = the set of laws z3 proves about a function (not tested)
- thinking by proving impossibility (not tested)
- proof shadow (not tested)
- asking the real library about the solver's fake meanings (not tested)
- killer-input soil (not tested)

**Test 2, fog proof: FAIL.** Every end goal and loop question (174 questions in 15 functions) was tried with number, text and bit operations turned into unknown boxes.
- The fog proofs are sound: 0 of 174 were fog-proven but exact-refuted.
- Fog closes 64 of the 81 questions the exact solver proves (79%), in 8.6 s against 1,217 s.
- It closes 0 of the 35 questions the exact solver could not answer in 30 s. The pass line needed at least 20% and at least 3.
- On questions needing 0.2 s or more, the speed-up is 1.04x against the 2x needed. A cut I made after the fact, to the 20 slow questions the exact solver proves, gives 1.96x; that is not a pass.
- The "broken fog" control (sharing lost) proves 45 against 64 for fog, which is above the allowed 32. The control line is not met.
- The fog cores that repeat across libraries are the same loop-counter plumbing as in test 1.

**Limits.** This covers 16 small libraries and one prover. A store built over thousands of projects was not tested. The result kills "cache exact solver questions", not "learn from proofs". I would try asking the real library about the solver's fake meanings next, but that is untested.

Files are in night2/c/:
- REPORT.md
- soil.json
- soil_examples.txt
- logs/ (run and fog logs)
- q/ (3,016 questions, 194 MB)
- fogq/
- work/ (scripts, including analyze2.py as the final counter, fog.py and fogunit.py)

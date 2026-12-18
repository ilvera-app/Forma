# SP1: Dr. Zero style self-evolving training (2026-11-24 night)
(Written by a helper agent; saved by the main session. Main session re-read the final summary lines: start 51.3, control 53.7, GRPO 47.7, HRPO 48.8.)

## Summary
1. RESULT NEGATIVE: the solver did not get better; GRPO and HRPO both ended BELOW the start (51.3%) and below the replay-only control (53.7%).
2. The proposer learned to make TINY AMBIGUOUS tasks (mean size 7.8 -> 4.8): "edge" tasks were mostly cases where the few visible rows fit several programs (which field, which separator), not hard programs.
3. Training on those pushed the solver toward small guesses and hurt size 8-12 (47 -> 40.5-45.5).
4. With size quotas + 12 visible rows the harm stops, but there is no gain in 14 rounds.
5. HRPO (structure groups) was less harmful than GRPO (50.2 vs 47.7 at round 3).
6. Lesson: the edge reward must separate HARD from AMBIGUOUS (e.g. reward only when the solver's wrong answers are refuted by the visible rows, or ask a disambiguating question first), and tasks must be genuinely new (not the solver's own samples: 8-22% were train programs).
Full tables and files: model/sp1/ (PASS_LINES.md, out/<variant>/summary.jsonl, examples_r*.txt).

time: 2026-11-23T20:52:21.578Z
source: agent-ab6475848fa93710d.jsonl
(helper output, saved verbatim; not owner text)

Final report (supersedes my earlier interim handback, which said the rows64/256 results were missing; they have since finished).

Only ONE experiment was run. I did not loop for 2.5 hours; there were no other experiments.

LOG.md content (toyworld/innov/LOG.md, one line):
rows | CHALLENGE: more top-level example rows (base 16 vs 64 vs 256) | conf.rows flag in bench/run.ts | built 3-11/12-25/26-40/41-60: base 6/4/4/0, rows64 6/4/2/0, rows256 6/4/3/0 | WRONG 0 all | checks 24956 / 20271 / 9981 (same cpu-s ~520; wall 260s base alone vs 565s two in parallel) | DROP | more rows do not help big programs (26-40 not up, 41-60 stays 0); only slows checks/cpu-s 48->39->19. Note picker network sees only 16 rows.

Notes:
- Base (16 rows) was run once at 2 procs, 20 s cap: 6/4/4/0, WRONG 0. Its 41-60 = 0/10 is lower than earlier numbers, so treat it as this setup's base only.
- Caveat: the picker net (enc.ts) sees only 16 rows (first 12 + last 4); extra rows only change bank, rule derivation and checks.
- A SendMessage with this line was sent to main.
- Setup: toyworld/innov/bench is a copy of speed1 with imports and paths fixed to run inside innov/. New flag in bench/run.ts: config key `rows` (default 16). Configs added: bench/configs/rows16.json, rows64.json, rows256.json. Results are in bench/results/. That folder still holds old speed1 result files because the safety check blocked my rm -rf.

Top 3 experiments worth a full test: none from this run. The rows experiment is a DROP, and I had no time for others. Untried ideas from the brief that I would start with: random restarts with tiny budgets, beam of 3 sketches, and a dumb frequency table in place of the picker.

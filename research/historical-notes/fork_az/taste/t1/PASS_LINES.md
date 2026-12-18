# T1 pass lines (written 2026-12-06 BEFORE any feature or result was computed). All designs are PROPOSALS.
Seen before writing: night2/a REPORT, group lists, member counts (212 members, 46 groups). No npm number, no feature, no result.

## Data
- Members: night2/a groups (hand-named), minus the 5 hand-removed. Pair = two members of the SAME group, different package family
  (lodash and lodash.x are one family), behaviour twins (rule fixed here): on inputs where both do not throw and the output is rare
  (<10% of all 8,536 probed functions give it), same output on >= 85% and >= 20 such inputs.
- Selection label (no human taste): winner = package with more npm downloads last month. Pair is DECISIVE if ratio >= 3x.
  Other signals kept as side checks: package age, version count, local dependents.
- D1 data line: >= 25 groups and >= 60 decisive twin pairs. Else the test is "too thin" (not a pass, not a fail).
- D2 twin check: I read 30 random decisive pairs; >= 80% must be really the same job (else the whole test is void).

## Features (computed from code or from probe outputs; none from names or downloads)
token count, branch count, loop count, distinct built-in calls ("concepts"), helper calls (reuse), compressed size (lzma, comments stripped),
throws-less (fraction of probes not throwing), handles-more (count of probe inputs answered), crowd agreement on rare inputs
(leave-self-out majority of group), cost (time per call on shared inputs, if I can make it stable).
Pair prediction = the member with the higher value of feature (or lower, direction fixed in advance: crowd, handles-more, throws-less: higher/lower wins as named;
size/branch/concepts/MDL: BOTH directions reported, I do not pick one after seeing).

## Baselines
random (50%), smaller wins, longer wins, older package wins, more versions wins.

## Pass lines (unit of error = group; cluster bootstrap over groups, 2000 draws, 95%)
- P1 a feature "predicts selection" only if accuracy 95% interval is entirely above 50% on all decisive pairs AND point >= 55% on BOTH controls:
  (c1) single-purpose pairs only (both packages export the function as the whole package: name ''), (c2) age-matched pairs (created within 3 years of each other).
- P2 a combined model (logistic, a few features, leave-one-group-out) beats the best simple baseline (smaller / longer / older / more versions), paired-difference interval above 0.
- P3 same tests with winner labels shuffled inside groups must give ~50% (sanity of the code; 200 shuffles).
- P4 "elegance = shortness": smaller-wins accuracy must be reported with its interval. Interval entirely below 50% = shortness is WRONG for selection. Interval containing 50% = no evidence either way. Entirely above = supports.
- Verdict rule: if P1 fails for every feature and P2 fails, answer is NO (no round-up). "Partly" is written as a list of which feature passed which control.

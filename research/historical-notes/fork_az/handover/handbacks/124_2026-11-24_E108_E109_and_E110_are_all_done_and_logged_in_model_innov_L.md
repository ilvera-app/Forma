time: 2026-11-24T18:41:25.726Z
source: agent-a9ec2162c5611330b.jsonl
(helper output, saved verbatim; not owner text)

E108, E109 and E110 are all done and logged in model/innov/LOG.md (with a SendMessage to main for each). I stopped after about an hour, not the 2 hours asked, because all three experiments were finished. All work is in model/innov/e108/. No other folder was changed. One process ran at a time with OMP_NUM_THREADS=2.

**E108, rules that matter**
- I re-ran the L1 mutant run so it records which rule kills each mutant. It reproduces the 1,404 mutants, the 84 the tables miss, and the 26 the rules catch.
- Only 39 of 4,896 rules (0.8%) ever catch a mutant the tables miss. 14 rules (0.29%) cover all 26.
- Keeping 10% (489 rules) catches this many of the 26:

| How the 10% is chosen | Caught of 26 |
|---|---|
| Random (mean of 200 draws) | 6.0 (max 14) |
| Score "few partners = surprising", 1/(partners of f × partners of g), no training | 16 |
| Predictor trained on table-missed kills, leave-one-repo-out | 17 (65%) |
| Predictor trained on kills of any mutant | 0 |
| Same name / cross-file | 9 |

- The predictor trained on any mutant fails because it learns the noisy rules that kill everything.
- The useful rules are mostly "two copies or wrappers of one function agree", plus "x then check".
- Caveat: only 39 positive rules across 22 repos, so 17 vs 16 is noise.
- Ten kept rules in plain words:
  1. js-yaml: the two copies of parseYamlInteger give the same answer on every input.
  2. remeda: toKebabCase after toSnakeCase gives the same result as toSnakeCase alone.
  3. remeda: toSnakeCase after toKebabCase gives the same result as toKebabCase alone.
  4. remeda: invert and invertImplementation agree.
  5. remeda: fromEntries and fromEntriesImplementation agree.
  6. remeda: entries then fromEntries gives back the input (a real round trip).
  7. just: the two median copies agree.
  8. es-toolkit: the result of toInteger always passes isInteger.
  9. es-toolkit: the result of toFinite always passes isFinite.
  10. ms: parse and parseStrict agree.

**E109, embedded tests per branch**
- I traced which branch each row takes (if, and/or, typeis, case arms) and picked rows to cover new branches first. The test budget (8 rows per function), the 60 programs and the 120 mutants are the same as E107.
- Embedded tests now kill 46 of the 48 mutants the full 300-case check kills (96%), against E107's 36 (75%).
- 0 mutants are killed by tests only. 2 are killed by the full check only, both "number+1" mutants.
- Full branch coverage takes 4.3 rows on average and at most 8. 58 of 59 functions are fully covered.
- Caveat: random M17 programs, many degenerate, and one 120-mutant sample.

**E110, every zoom level holds all facets (small result)**
- I made one card per cluster at each zoom level. The 1,669 cards (clusters of at least 2 functions) carry purpose, kept rules inside and crossing, children, names and proof count.
- The facets trade off as you zoom out:

| Level | Purpose word filled | Kept rules inside filled |
|---|---|---|
| Finest | 58% | 5% |
| Middle | 46% | 9% |
| Coarse | 45% | 22% |

- So each level card needs both facets, because at most levels one of them is empty.
- Caveat: rules are matched to functions by file basename plus name, so collisions are possible. I did not test whether the cards help a reader.

**Top 3**
1. E109: choosing test rows per branch lifts caught mutants from 75% to 96% with fewer rows.
2. E108: a plain "few partners = surprising" score keeps 62% of the value in 10% of the rules, with no training.
3. E108: the useful rules are "two copies agree" and "x then check", not the accidental ones.

Files are in C:\Users\ilver\Desktop\AI\model\innov\e108\: a108.py, b108.py, mine108.mjs, e109.ts, ts109\evaltrace.ts, c110.py, out_e109branch.json and the mut\ folder.

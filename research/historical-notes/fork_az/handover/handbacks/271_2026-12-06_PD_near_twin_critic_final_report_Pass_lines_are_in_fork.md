time: 2026-12-06T23:10:34.813Z
source: agent-a7a76a9c6a74915ba.jsonl
(helper output, saved verbatim; not owner text)

# PD (near-twin critic) final report. Pass lines are in fork_az/pd/PASS_LINES.md (written before any result).

The file fork_az/pd/REPORT.md is NOT written. The Write tool refused it ("subagents should return findings as text"), and I did not work around that. This message is the full report.

## One line
The tool works and the difference is exact and readable. The TASTE claim FAILS: the difference-set signal does not beat "the fix is longer" (about 82%), and it scores below it.

## Table
| Line | Needed | Got | Result |
|---|---|---|---|
| P1-a exact difference (boolean) | 0 wrong in 2,000 pairs | 0 wrong, checked by an independent 64-row re-evaluation | PASS |
| P1-b words for the difference exist | >= 90% | 100% of 27,894 pairs have a program of size <= 10 | PASS |
| P1-e hand check, 20 pairs | 20 of 20 | 20 of 20 (14 checked by eye on all 64 rows, 6 only by the program check) | PASS |
| P1-c, P1-d (boolean taste) | report only | see Part 1 | no claim |
| P2-b split "same" pairs with an edge battery | >= 50% split, control lower | 22.7% (54 of 238); control 0.8%. Pair-aimed 2nd stage added 2 more, total 23.5% | FAIL (control behaves) |
| P2-c hand check, 20 split pairs | >= 16 real | 20 of 20 real special-case differences (4 are not twins at all) | PASS |
| K1 usable bug pairs >= 150 and repos >= 30 | both | 145 pairs, 67 repos | FAIL (by 5 pairs) |
| J1 one signal >= 65%, lower CI > 55%, beats control | yes | best is S2 at 56.5% on test (CI 35-76), inside the control range 30-70 | FAIL |
| J2 beats "longer" by 3 points | yes | every signal is worse (-17 to -54 points) | FAIL |
| J3 length + signals beats length by 3 points | yes | length alone 80.0%, length + signals 70.0%, CI of the difference -19..-2 | FAIL |
| J4 hand check, 20 bug pairs | report | 13 clear fixes, 4 unclear, 3 not a fix of this function | reported |

## Part 1: exact boolean world (all 331,590 functions up to size 10)
- Two kinds of near-twin: (A) the cheaper function with the fewest different rows (Hamming distance); (B) the cheaper function whose difference is itself a tiny program (size <= 5), e.g. "differ exactly when a & f". The difference is read from the exact table, so the words are exact.
- No function of size <= 8 has any cheaper function within 2 rows (0 of 20,525 at size 8). At size 9, 3.6% do. At size 10, 10.4% do. The row-shuffled control gives 0.3% and 0%.
- So small shortest programs are isolated. All 27,894 close pairs have distance exactly 2 (never 1): two neighbouring rows, "one condition with one variable free".
- Type B: 83-100% of functions of size 6-10 have a cheaper twin whose difference has size <= 5.
- Checked example: P = c & f & (b | ~(a & d)) has size 10 and Q = c & f has size 3. They differ exactly when a & ~b & c & d & f (e free). P is a simple function with one exception.
- No taste claim in this world: nothing outside says which twin is better. "Many cheaper near-twins = needless special cases" is only a proposal.

## Part 2: real text functions (3,343 pool functions)
- Close pairs (other family, other source, differ on 1-5 of the 450 old probes): 46,734 pairs, 13,658 of them differ on 1 probe. 119 were re-run. They differ on 5.7 of my 254 edge inputs on average, but on only 0.5 of 254 random plain words. So the difference sits in the edge cases.
- Edge battery (fixed in advance): no-break and odd spaces, bad percent codes, entities, unicode (dotted I, sharp s, Arabic digits), number-like text, empty and spaces.
- It splits only 22.7% of the "same output" pairs (162 clusters, 238 pairs). There were 0 unstable results over two runs.
- The second stage built inputs from strings and regex characters in the two sources. It split 2 more of 120 run (control 0). 64 pairs did not run in stage 2.
- This disagrees with the t3 feeling that "same" clusters are mostly not really same, at least for text inputs: about 3 in 4 look truly the same on strings. Their difference may sit in other argument types, options or timing. I did not test that.
- First splitting input, by kind: unicode 20, empty or space 11, odd spaces 7, other 7, percent 6, entity 2.
- Hand check (hand2.txt): 20 of 20 are real special-case differences. Examples:
  - bad percent code "%E0%A4%A": one decodes with a broken character, the other keeps it as is;
  - "&#65;" decoded by one and not the other;
  - dotted I and sharp s in slugify;
  - Arabic digits dropped by one dot-case function;
  - whitespace-only input trimmed by one and not the other;
  - "a\rb" split by one.
- 4 of the 20 are not twins in job (e.g. clean-stack vs slash). They only looked equal on the old probes.

## Part 3: bug fix pairs
Pairs came from night4 (1,012 verified), run on the old 1,262 probes plus my new 746 edge inputs.
- 794 pairs had a clean run on both probe sets. 145 are usable (K1 fails by 5), from 67 repos. 251 are identical on all probes and 398 are not informative. The new battery added only 16 pairs the old probes could not split.
- Split by repo (md5 mod 3): 85 train pairs, 60 test pairs in 25 repos. Error bars are wide.
- Baseline "fix is longer": 81.4% on test (CI 69-92), 82.1% on all pairs.
- Difference-set signals on test (pairs answered):

| Signal | Test accuracy | Answered |
|---|---|---|
| S1 more different outputs on D | 50% | 32 |
| S2 throws on fewer D inputs | 56.5% | 23 |
| S3 fewer undefined or empty outputs | 31% | 13 |
| S4 returns the input unchanged less often | 38% | 21 |
| E2 longer outputs (extra, not pre-registered) | 50% | 52 |

  All are inside the shuffled-sign control range.
- S5 ("bigger D") is void by construction: D is the same set for both versions, so it has no direction.
- On the 30 pairs where the fix is NOT longer, S1 is right on 50% of 18, S2 on 42% of 12, S4 on 29% of 7. No help there.
- Model note: my first model run gave 58% for "length only". I had fitted it with an intercept that swamped the small feature. I fixed that (no intercept, high C) and re-ran. The 80% above is the fixed number, and J3 failed before and after.
- Hand check (hand3.txt, 20 random usable pairs, in plain words):
  - 13 clear bug fixes: ms parse of negative decimals, validator merge guard, querystringify null values, querystring plus sign, picomatch prototype-name crash, d3 week number, decamelize "FOO1", cli-truncate, shell-quote comments, es-to-primitive hint, slugify non-string error, -0 kept (2 pairs);
  - 4 unclear: picomatch fastpaths, markdown-table rewrite, statuses, ignore;
  - 3 are not a fix of this function: negotiator, 2 pairs that only add a parameter, and a logform rewrite that now throws on one argument.
  So the "fix" label is noisy, as night5 also found.
- What the difference set DOES give is a plain description of what the fix changed. It does not tell you which side is the fix.

## Limits
- Pool part: text inputs only, one battery fixed in advance. Other argument types were not tested.
- Part 3: only 60 test pairs. A signal 10 points better than "longer" could not be seen. But the signals sit below it, not near it.
- The boolean part has no outside truth, so there is no taste test there.

## 3 best next ideas
1. Make the plain-words description ("differs exactly when ...") the product. Use it as the next question for the intent question-asker. It already works in both worlds.
2. Ask the near-twin gap as the question. Test whether it cuts t3's 2.6 average questions on the hard (twin) targets.
3. Get a bigger bug set (500 usable pairs or more) with a cleaner "fix" label, then retest S1-S4 and a "cheaper near-twin gap" signal. Nothing can be shown either way with 60 test pairs.

## Drop this line if
With 500 or more clean bug pairs, no difference-set signal beats or even adds to "fix is longer". Then the near-twin critic is a good explainer, not a judge.

## Files and machine
- All files are in C:\Users\ilver\Desktop\AI\fork_az\pd\.
  - Boolean part: bool_twin.py, bool_an.py, bool_hand20.txt, bool_results.txt
  - Edge inputs: mk_edge.py, doms2.json
  - Bug pairs: run_pd.py, p3.py, p3.log, hand3.txt
  - Pool part: pool_sel.py, pool_run.py, run_pool.js, pool_an.py, hand2.txt, pool_aim.py, aim_an.py, toks.py, pool_results.txt
  - Raw probe outputs are gzipped: probe_pd.jsonl.gz, pool_out.jsonl.gz
- The folder is 28 MB and disk C has about 110 GB free.
- All third-party code ran under node --permission with no writes or child processes, cleared environment, network blocked. All jobs ran at Idle priority, one process at a time.
- All my processes have ended. The work, night*, e2e, pv4 folders and the Lean kernel were not changed.

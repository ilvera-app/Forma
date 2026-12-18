# X1 report: where could a teacher help? (analysis, 2026-12-07)

## Verdict in one line
X1 FAILS both parts. Drop this line as written. (Pass lines are in g1/PASS_LINES.md, unchanged.)

## Pass lines and result
- (a) needs >= 20% of unsolved b-240 targets "glue missing, shared by >= 5 targets". Result: 23 of 169 = 13.6%, and the most shared glue is 4 targets. FAIL.
- (b) needs >= 25% of separable bug pairs reached by <= 2 catalogue edits. Result: 20 of 212 = 9.4%. Control (shuffled pairing) must be ~0: it gave 3 of 58 = 5.2% (not zero). FAIL.
- Rule: DROP if both fail. Both fail. No rounding.

## (a) The 169 unsolved targets
Set: night2/b, strict (res.jsonl plus res_strict.jsonl rerun). 240 targets, 71 solved by BUILD, 169 not. Classes by fixed rules (a_classes.py):
| class | n | meaning |
|---|---|---|
| A piece works, not picked | 16 | one memory piece already rebuilds it |
| B near piece, glue/edit missing | 23 | piece agrees >= 80% on all and on informative inputs |
| C no near piece in memory | 102 | |
| D hardly expressible here | 28 | throws >= 90%, or <= 2 distinct outputs, or < 10% informative inputs |
- B glue (I labelled all 23 by reading outputs, b_glue_labels.json): 12 other algorithm on edge cases (no glue fits), 4 text replace after the piece (escape set, quote style), 3 text edit before the piece (lowercase, drop emoji, transliterate), 2 character-set change in a yes/no function, 2 catch-error-return-constant. Biggest shared glue: 4.
- A is the useful finding. 15 of 16 fit all 20 examples, with 1 to 344 twin pieces that also fit; only a few twins are right (a_unsolved.json, "exfit"). The 20 random examples cannot tell the twins apart. A teacher or tool can act: give ONE input where the twins disagree (the exact judge or max-disagreement question does this, no human needed).
- C: mostly big parsers/compilers (mdast, htmlparser2, nanomatch) or unrelated; a few (186 pathcase = snake case plus replace, 291/540/657/633 escape family) are close relatives, so the B/C line is fuzzy. D: mostly numeric/date/colour functions given text inputs: our inputs show nothing. Not a teacher job, a better input set.
- Hand check: read all 23 B and 16 A, 20 of C and 20 of D. Rules fit the examples I read; boundary B/C is the soft spot.
- Honest limit: B is a rule with thresholds I fixed (0.8). Outputs were sampled every 7th test input.

## (b) Bug pairs and the mutation catalogue
- Eval half: md5(pkg) mod 2 == 0 = 470 pairs; the E6 breaker separates 212 (denominator).
- Catalogue: pi's 10 kinds (cmp flip, and/or flip, +-*/ swap, off by one, constant change, drop guard, swap branches, negate, drop operand, remove case) plus return-constant, delete statement, ++/-- flip, true/false flip, swap 2 args, regex flag.
- Per parent: 70 sites (spread over kinds), all 1-edit and all non-overlapping 2-edit mutants (up to ~2,500). Stage 1: mutant equal to the real fix on a 2,500-input probe stream (kill set first). Stage 2: survivors (up to 8, simplest first) re-checked with the full E6 breaker (6 s, 50,000 inputs). Reached = a mutant equal to the fix under the full breaker.
- Result: REACHED 20 of 212 = 9.4% (19 by one edit, 1 by two). Of the 188 pairs where the stream has a separating input: 10.6%. 24 pairs have no separating input in the stream: counted as not reached. In 41 pairs the 25 s mutation time cap cut the search: so 9.4% is a lower bound for this site cap, but the cap, not 25%, is the likely limit: the real fixes are mostly big rewrites (pi: only 15% are small single edits).
- Edit kinds that reached: stmt delete 5, drop guard 5, cond drop 3, negate 2, return const 2, others 1 each. All are "remove a check" type.
- Control (parent of one pair + fix of another, fixed permutation): only the first 58 of 212 were run (it is slow; I stopped it and checked those). Control 3 of 58 = 5.2%; real on the same 58 = 8 of 58 = 13.8%. Control is NOT ~0. The 3 control hits are probe blind spots: a mutant "equal" to an unrelated function on the probes. Hand look: 224 (const + comparison edit), 240 (two guard drops), 391 (return false): equal because the probe inputs are too weak, not real repair. So even the 9.4% includes some probe-blind hits; the true repair rate is lower.
- Hand check of 20 reached pairs (printed from x1_real_ver.jsonl): 20 of 20 are small believable edits (e.g. drop `str &&`, drop a validation call, null -> undefined, flip a flag). But many are "the fix removed a check", and equality is only on probes, so I cannot call them proven fixes.

## What a teacher/hint/tool could act on
1. Class A (16 targets, 9.5% of unsolved): one distinguishing input between twin pieces. The exact judge can ask it; no human.
2. Bugs: where a repair does exist it is nearly always one "remove a check" edit (19 of 20). A tool "try deleting each guard / statement, keep the one equal to the target behaviour" could be a cheap try, but it reaches about 1 pair in 10, with control noise 5%.
3. Nothing found that a human teacher is needed for. Glue is not shared enough for a taught glue to pay off.

## Files and safety
All in fork_az/guided/x1: a_classes.py, a_unsolved.json, a_outputs.json, b_glue_labels.json, mutate_x1.js, harness_x1.js, run_x1.py, verify_x1.py, analyze_b.py, x1_real*.jsonl, x1_ctrl*.jsonl (58 pairs), logs. Third-party code only under node --permission (read-only, no child processes, cleared env, network blocked), Idle priority, 1 process. No downloads. e2e/, pv4/, night*/, Lean, Ilvera OS untouched. All my processes stopped.

## Next ideas (proposals, untested)
1. Make class-A twin disambiguation the first teaching tool: measure how many extra judge inputs turn the 16 A targets into solved ones (cheap, exact, no teacher).
2. Test "guard/statement deletion" as one repair tool on planted bugs with a stronger probe set (to kill the 5% blind-spot control).
3. Grow memory and use the examples to pick twins; skip glue.
## Drop this line if
Another run with a stronger probe set still gives < 25% reached and control > 2%, or twin disambiguation fixes fewer than half of class A.

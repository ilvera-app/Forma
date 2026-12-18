time: 2026-11-23T01:01:31.229Z
source: agent-a8719871931260335.jsonl
(helper output, saved verbatim; not owner text)

# taste4 report: refinement rounds aimed at RUN COST and EDIT ROBUSTNESS (toy world, 2026-11-23)

All files are in C:\Users\ilver\Desktop\AI\toyworld\taste4\. No other folder was edited (taste2, splitter_v2 and rebuild are imported). I did not write a report file; this message is the report. Total wall time was about 20 minutes, with at most 4 processes at once.

## 10-line summary
1. Correctness held everywhere. The solve rate was 1000/1000 after every round. Wrong programs: 0 of 30,000, checked by both core.ts evaluators, numpy and my own TS evaluator. My TS recomputation of run cost matched the python numbers in all 30,000 programs.
2. Run cost (a): the pass line "at least 15% below round 0" FAILS for every proposer. The best result is only 0.8% below round 0 (ZC, 8.14 to 8.07).
3. This is not just a weak proposer. Exhaustive search on 60 wishes (all of them proven) shows the best possible is only 1.05% below round 0 (7.935 to 7.851). 35 of those 60 wishes were already at their best cost at round 0. Round-0 programs are already near-cheapest in this toy, so the 15% line was unreachable.
4. The best proposer (ZC) gets 7.874 on that sample, so it takes about 73% of the available gain. The cost is 6.3x the round-0 checks, which fails the 4x line.
5. The cheap run-cost-aware proposer Z is within the check budget (3.97x) but gets only 0.6%. The existing raw-C proposer gets 0.3% at 3.39x. The raw-A proposer gets 0%.
6. Worst-case cost never got worse (0 wishes worse). It improved 0.7% to 1.1%.
7. Edit robustness (b), 30 repos, 50 random edits each (1500 per variant): all variants had 0 wrong, 0 can't, 0 dangling references and 0 other public functions touched. The independent TS check agrees.
8. Lines changed per edit: plain 4.275, REUSE 3.933 (8.0% lower; better in 347 edits, worse in 2), INDEP 4.093 (4.3% lower). Both are "not worse"; neither reaches the ideal 10%.
9. The repo-level rounds accepted 0 changes in all 30 repos, so coupling and private pieces are identical across variants. All the gain comes from the planner preferring splits that existing pieces finish when it plans an edit.
10. No run-cost variant passes all its lines (A2 fails for all). The edit-robustness lines all pass (B2 only at "not worse", not at the ideal).

## Definitions
- **Run cost** of a program on one input is the number of nodes it actually runs. x, y, a constant, add and if each count 1. An `if` runs its condition and only the branch it takes.
- Per wish I report the mean over the 256 inputs and the worst over the 256 inputs.
- **Accept rule (a)**, as in taste2 but with cost as the target. A re-split of a subtree is kept ONLY if all three hold:
  - it rebuilds exactly;
  - its run cost on the cells that subtree serves is strictly lower;
  - no cell exceeds the worst case of the whole program at the start of the round.
  Otherwise the old subtree stays. The proposer may use one level deeper than the old subtree.
- **Round 0** is raw-A with k=1, then widened (same as taste2). Round r re-splits the subtrees at depth r-1.

## Proposers (a), no retraining
| name | what it is |
|---|---|
| A1 | existing raw-A, k=1 |
| C1 | existing raw-C, k=1 |
| Z | NEW cheap cost-aware choice (see below) |
| ZC | the best exact result of Z and C1 |
| ZCA | the best exact result of Z, C1 and A1 |

Z takes the top 4 splits of raw-A plus the top 4 of raw-C. It ranks them by a 1-step run-cost estimate: op + piece cost + the children. A child that a library piece finishes costs that piece. An unfinished child is charged by its size times 3 + 1.5·log2(distinct values), so unfinished work goes into the small zone. If k=1 fails, Z widens to k=2. I tuned nothing beyond one dev run. A learned scorer was not trained.

## Results (a): 1000 final wishes (index % 6 != 0), round 3; dev = the other 200, which agreed
| proposer | mean cost round 0 -> 3 | vs r0 | worst cost vs r0 | checks x r0 | parts r0 -> 3 | accepted R1/R2/R3 |
|---|---|---|---|---|---|---|
| A1 | 8.14 -> 8.14 | 1.000 | 1.000 | 3.58 | 15.70 -> 15.70 | 0/0/0 |
| C1 | 8.14 -> 8.11 | 0.997 | 0.995 | 3.39 | 15.70 -> 15.23 | 133/15/1 |
| Z | 8.14 -> 8.08 | 0.994 | 0.993 | 3.97 | 15.70 -> 15.73 | 274/39/8 |
| ZC | 8.14 -> 8.07 | 0.992 | 0.989 | 6.30 | 15.70 -> 15.46 | 328/50/9 |
| ZCA | 8.14 -> 8.07 | 0.992 | 0.989 | 8.81 | 15.70 -> 15.47 | 328/52/9 |

Round 0 had 16.0 checks per wish. Solved 1000/1000 and wrong 0 in every row and every round (0..5). Rounds 4 and 5 add nothing.

Best possible, on a sample:
- Method: `oracle.py`, branch and bound over all legal splits of the splitter's own space. The space is 66 library leaves, add(piece, rest) and if(piece, then, else), at most 6 split levels, no model. The bound is the round-0 cost, and all 60 searches finished (proven).
- Sample: 60 final wishes with best size at most 13, random with seed 5.
- Result: round 0 = 7.935, best = 7.851 (ratio 0.9895).
- Round 3 on the same sample: C1 7.920, Z 7.880, ZC 7.874.
- A depth-9 check on 25 other wishes gave ratio 0.991, so the depth limit is not hiding a bigger gap.
- Limit: this is best inside the splitter's space. Programs of a different shape might be cheaper; I did not search the whole language.

Example (wish 268, ZC), cost 8.88 to 7.01 and 18 to 13 parts:
- round 0: `x + (if y then (if x then 3+1 else 2) else (if x then 3+1 else 3+2))`
- round 3: `x + (if x then 3+1 else (if y then 2 else 3+2))`
- The repeated test on x is merged, so each input runs fewer nodes.

375 of 1000 wishes got cheaper by round 3.

## Results (b): edit robustness
Setup:
- Repos are the first 30 of rebuild/data/wish_final.json (seed 777).
- Edits are random small changes to the rebuilt program. Each is one of: a subtree replaced by a leaf, a constant changed, then/else swapped, or a constant added.
- The 1500 new wishes are identical for all variants. Each edit is applied alone to the base repo.
- Variants:
  - (i) PLAIN: builder.py as in rebuild.
  - (ii-a) REUSE: after the plain rebuild, rounds re-plan each public function with every piece other public functions use. A new planner preference picks, among the model's top 8 splits, the one whose children existing pieces already finish. A re-plan is kept only if exact and the function has fewer private pieces. Edits are planned with the same sharing preference.
  - (ii-b) INDEP: the same, but only pieces already shared by at least 2 public functions (or shared pieces in the function's own closure) may be reused.

| variant | lines changed per edit | added / removed | other publics touched | wrong | can't | coupling | private pieces per public |
|---|---|---|---|---|---|---|---|
| plain | 4.275 | 1.457 / 1.817 | 0 | 0 | 0 | 0.459 | 1.549 |
| REUSE | 3.933 (ratio 0.920) | 1.173 / 1.761 | 0 | 0 | 0 | 0.459 | 1.549 |
| INDEP | 4.093 (ratio 0.957) | 1.343 / 1.750 | 0 | 0 | 0 | 0.459 | 1.549 |

- "Lines changed" = lines added + lines removed + 1 for the edited public line.
- "Coupling" is the mean number of OTHER public functions that share a piece with a given public function, measured on the base repos.
- Edits are cheaper for REUSE than plain in 347 of 1500 edits, equal in 1151, worse in 2. For INDEP: better in 195, equal in 1280, worse in 25.
- Checks per edit: plain 5.9, REUSE 4.2, INDEP 9.6.
- Independent verify4.ts on all 3 x 1500 edit repo texts: wrong 0 (own evaluator and core.ts behavior2), base repos wrong 0, dangling references 0, other publics touched 0.

Why "other public functions touched" is 0 for every variant: pieces are named by what they do, so an edit never rewrites a shared piece. It adds new pieces and drops pieces nobody uses. That is built into the design, not a result of the rounds. For the same reason, the coupling number is measured only on the base repos. It is a proxy for the blast radius if someone edited a shared piece in place; it is not the cost of an edit under this design.

## Pass / fail (lines in PASS_LINES.md, written before the final runs, unchanged)
Judged per proposer (A2 and A4 are the only lines that differ):
| line | A1 | C1 | Z | ZC | ZCA |
|---|---|---|---|---|---|
| A0 wrong 0, TS cost = python cost | PASS | PASS | PASS | PASS | PASS |
| A1 solve 100% | PASS | PASS | PASS | PASS | PASS |
| A2 mean cost round 3 <= 0.85 x round 0 | FAIL (1.000) | FAIL (0.997) | FAIL (0.994) | FAIL (0.992) | FAIL (0.992) |
| A3 worst case not worse | PASS | PASS | PASS | PASS | PASS |
| A4 checks <= 4x | PASS (3.58) | PASS (3.39) | PASS (3.97) | FAIL (6.30) | FAIL (8.81) |
| A5 monotone | PASS | PASS | PASS | PASS | PASS |

The (b) lines:
| line | result |
|---|---|
| B0 correct after every edit, can't <= plain | PASS |
| B1 other publics touched = 0 | PASS |
| B2 lines per edit not worse than plain | PASS (REUSE -8.0%, INDEP -4.3%; the ideal of at least 10% is NOT reached) |
| B3 INDEP coupling <= 1.25 x plain | PASS, but trivially: the rounds changed no base repo, so coupling is equal |
| B4 variant repos exact before edits | PASS |
| B5 time under 50 minutes | PASS |

## TESTED vs PROPOSAL
- TESTED: everything above, on this toy. All numbers come from one deterministic run.
- TESTED: aiming the rounds at run cost never costs correctness or solve rate. Cost never goes up, and the worst case never gets worse.
- TESTED: run-cost headroom in this toy is about 1%, so "fast code" cannot be shown here with this language and library. The toy mostly has no cheaper equal program.
- PROPOSAL (untested): to test the run-cost target at all, use a language with a real speed difference between programs. Examples are loops, multiplication, or a cheap way to share a repeated sub-computation. In this toy the only speed lever is `if` skipping a branch.
- PROPOSAL (untested): the sharing preference for edits should be taught to the model (taste for sharing). Today it is a hand rule on top of the model's top 8, which the owner may not want.
- PROPOSAL (untested): to give the repo-level rounds something to find, build repos where several public functions have related behaviour.

## Limits
- Toy: 7 legal splits, 256-number wishes, add/if only. The repos are random, and each public function has a distinct behaviour with little natural sharing (coupling about 0.46, about 1.5 private pieces per public).
- The repo-level rounds (ii) accepted nothing in all 30 repos, so (ii) differs from plain only through the edit-time sharing preference. The 8% gain is real and measured, but it is a small gain on a small base number (about 4 lines per edit).
- The oracle shows best-in-the-splitter's-space only (see above), on small wishes (best size at most 13) and on one random sample.
- Edits are random small program mutations, not real intent changes.
- I did not train a tiny scorer.

## Files (C:\Users\ilver\Desktop\AI\toyworld\taste4\)
- PASS_LINES.md
- cost4.py: part (a) rounds and proposers.
- oracle.py: best-possible search.
- analyze.py: the table for (a).
- edits4.py: part (b).
- verify4.ts: independent checks for (a) and (b).
- out/: res_final_*, res_dev_* (results), oracle.json, oracle_depth6.json, oracle_depth9.json, edits.json, b_plain.json, b_reuse.json, b_indep.json, edit_txt/ (the written edit repo texts), log_*.

## Re-run (Python312, node 24; from the taste4 folder)
- Dev (a): `SPLIT=dev TAG=dev python cost4.py`.
- Final (a): `SPLIT=final TAG=final SHARD=i NSH=3 python cost4.py` for i = 0, 1, 2. About 4 minutes each, in parallel.
- Table: `python -I analyze.py final`.
- Verify (a): `node verify4.ts a final`.
- Oracle: `MAXBEST=13 python oracle.py 60 60`. Depth 9: `MAXDEPTH=9 ORF=oracle_depth9.json MAXBEST=13 python oracle.py 25 90`.
- (b): run `python edits4.py plain 30 50` first (it makes edits.json), then the same for `plain`, `reuse` and `indep`. About 1.5 minutes each.
- Verify (b): `node verify4.ts b`.

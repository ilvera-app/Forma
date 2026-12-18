# taste4: refinement rounds aimed at RUN COST and EDIT ROBUSTNESS (toy world, 2026-11-23)
(Written by a helper agent; saved by the main session.)

## Summary
1. Correctness held everywhere: solve 1000/1000 after every round; wrong 0 of 30,000 (both core.ts evaluators, numpy, own TS evaluator). TS run cost = python run cost on all 30,000.
2. Run cost: line "at least 15% below round 0" FAILS for every proposer; best only 0.8% below (ZC, 8.14 -> 8.07).
3. Not a weak proposer: exhaustive search on 60 wishes (all proven) shows the best possible is only 1.05% below round 0 (7.935 -> 7.851); 35 of 60 already at best cost. The toy has almost no speed headroom: the 15% line was unreachable.
4. ZC gets 7.874 on that sample (about 73% of the available gain) at 6.3x round-0 checks (fails the 4x line).
5. Cheap cost-aware proposer Z: within budget (3.97x) but only 0.6%. raw-C 0.3% at 3.39x. raw-A 0%.
6. Worst case never got worse; improved 0.7-1.1%.
7. Edit robustness, 30 repos x 50 edits: 0 wrong, 0 can't, 0 dangling, 0 other public functions touched (all variants; independent TS check agrees).
8. Lines changed per edit: plain 4.275, REUSE 3.933 (-8.0%; better in 347 edits, worse in 2), INDEP 4.093 (-4.3%). Ideal -10% not reached.
9. Repo-level rounds accepted 0 changes; all gain from the planner preferring splits existing pieces finish when planning an edit.
10. No run-cost variant passes all lines; edit-robustness lines pass (B2 only at "not worse").

## Definitions
Run cost = nodes actually run per input (if runs its condition and one branch); mean and worst over 256 inputs. Accept rule: rebuilds exactly, strictly lower cost on the cells the subtree serves, no cell above the program's worst case at round start.

## Results (a) (1000 final wishes, round 3)
| proposer | mean cost r0 -> r3 | vs r0 | worst vs r0 | checks x r0 | accepted R1/R2/R3 |
|---|---|---|---|---|---|
| A1 raw-A | 8.14 -> 8.14 | 1.000 | 1.000 | 3.58 | 0/0/0 |
| C1 raw-C | 8.14 -> 8.11 | 0.997 | 0.995 | 3.39 | 133/15/1 |
| Z cost-aware | 8.14 -> 8.08 | 0.994 | 0.993 | 3.97 | 274/39/8 |
| ZC | 8.14 -> 8.07 | 0.992 | 0.989 | 6.30 | 328/50/9 |
| ZCA | 8.14 -> 8.07 | 0.992 | 0.989 | 8.81 | 328/52/9 |
Best possible (oracle.py, branch and bound in the splitter's space, 60 wishes, best size <= 13): 7.935 -> 7.851 (0.9895); depth-9 check on 25 others 0.991.
Example wish 268 (ZC): `x + (if y then (if x then 3+1 else 2) else (if x then 3+1 else 3+2))` -> `x + (if x then 3+1 else (if y then 2 else 3+2))` (cost 8.88 -> 7.01).

## Results (b)
| variant | lines per edit | added / removed | other publics touched | wrong | can't | checks per edit |
|---|---|---|---|---|---|---|
| plain | 4.275 | 1.457 / 1.817 | 0 | 0 | 0 | 5.9 |
| REUSE | 3.933 (0.920) | 1.173 / 1.761 | 0 | 0 | 0 | 4.2 |
| INDEP | 4.093 (0.957) | 1.343 / 1.750 | 0 | 0 | 0 | 9.6 |
"Other publics touched" is 0 by design (pieces named by what they do; an edit never rewrites a shared piece).

## Pass lines (unchanged)
A0 PASS all; A1 solve PASS all; A2 cost <= 0.85x FAIL all; A3 worst not worse PASS all; A4 checks <= 4x PASS A1/C1/Z, FAIL ZC/ZCA; A5 monotone PASS all.
B0-B5 PASS (B2 only "not worse"; B3 trivially, rounds changed no base repo).

## TESTED vs PROPOSAL
- TESTED: aiming rounds at run cost never costs correctness or solve rate; cost and worst case never go up.
- TESTED: run-cost headroom in this toy is about 1%: "fast code" cannot be shown with this language.
- PROPOSAL: test run cost in a language with real speed differences (loops, multiplication, sharing repeated sub-computations: core1's map/fold). Teach sharing preference to the model instead of a hand rule. Repos with related public behaviours.

## Limits
Toy (7 splits, add/if, random repos with little natural sharing). Oracle = best in the splitter's space only, small wishes, one sample. Edits are random mutations, not real intent changes. No scorer trained.

## Files and re-run (toyworld/taste4/)
PASS_LINES.md, cost4.py, oracle.py, analyze.py, edits4.py, verify4.ts, out/. `SPLIT=final TAG=final SHARD=i NSH=3 python cost4.py` (i=0..2); `python -I analyze.py final`; `node verify4.ts a final`; `MAXBEST=13 python oracle.py 60 60`; `python edits4.py plain 30 50` then reuse, indep; `node verify4.ts b`.

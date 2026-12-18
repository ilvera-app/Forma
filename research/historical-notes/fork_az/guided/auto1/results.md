## Table 1: cumulative families solved at round 12 (per seed), lessons, work spent
| arm | seed 1 | seed 2 | mean | lessons total | work spent (mean) | wrong accepted |
|---|---|---|---|---|---|---|
| human_all | 133 | 132 | 132.5 | 0.0 | 195 | 0 |
| main | 111 | 111 | 111.0 | 14.0 | 437 | 0 |
| nocegis | 111 | 111 | 111.0 | 16.0 | 389 | 0 |
| nofocus | 113 | 109 | 111.0 | 14.0 | 499 | 0 |
| nolib | 33 | 26 | 29.5 | 14.0 | 733 | 0 |
| noteacher | 108 | 108 | 108.0 | 0.0 | 64 | 0 |
| noteacher_open | 68 | 68 | 68.0 | 0.0 | 57 | 0 |
| random | 73 | 43 | 58.0 | 16.0 | 357 | 0 |
| selfinst | 111 | 111 | 111.0 | 14.0 | 438 | 0 |

## P4: main minus control, cumulative solved at round 12 (bootstrap over seeds)
| control | per-seed differences | mean | 95% interval |
|---|---|---|---|
| noteacher | [3, 3] | 3.0 | [3.0, 3.0] |
| noteacher_open | [43, 43] | 43.0 | [43.0, 43.0] |
| random | [38, 68] | 53.0 | [38.0, 68.0] |
| nolib | [78, 85] | 81.5 | [78.0, 85.0] |
| nofocus | [-2, 2] | 0.0 | [-2.0, 2.0] |
| nocegis | [0, 0] | 0.0 | [0.0, 0.0] |
| selfinst | [0, 0] | 0.0 | [0.0, 0.0] |
| human_all | [-22, -21] | -21.5 | [-22.0, -21.0] |

## P2/P3 per seed for main: reuse share, lessons per round, solved per round, fits
seed 1: late solves 74, library-reuse share (rounds 7-12) 0.91; lessons/round [0, 2, 1, 2, 1, 2, 2, 1, 0, 2, 1, 0] (sum r1-6 8, r7-12 6); solved/round [2, 6, 4, 7, 7, 11, 14, 14, 10, 13, 12, 11] (sum r1-6 37, r7-12 74)
   cum solved [2, 8, 12, 19, 26, 37, 51, 65, 75, 88, 100, 111]
   fits AICc: linear 44.3 (np.float64(-18.0), np.float64(10.385)); saturating 52.3 (np.float64(566.75), np.float64(587.66), np.float64(0.02)); exponential 33.0 (np.float64(-82.27), np.float64(75.43), np.float64(0.08))
   library size per round [2, 8, 12, 19, 26, 37, 51, 65, 75, 88, 100, 111]
   work per solved (library vs scratch): lib 0.090 (n=88) scratch 4.02 (n=23)
   library-search work per composite vs library size: slope 0.00093 per item, 95% [0.00086, 0.00101]
   aid mean per round [0.833, 0.781, 0.729, 0.761, 0.725, 0.717, 0.696, 0.693, 0.688, 0.681, 0.68, 0.67]
   aid round 1 {'schema_grammar': 1.0, 'op_sets': 1.0, 'instances': 1.0, 'cex': 0.5, 'ladder_rule': 0.5, 'families': 1.0, 'mean': 0.833}
   aid round 12 {'schema_grammar': 1.0, 'op_sets': 0.769, 'instances': 1.0, 'cex': 0.5, 'ladder_rule': 0.5, 'families': 0.25, 'mean': 0.67}
seed 2: late solves 74, library-reuse share (rounds 7-12) 0.91; lessons/round [0, 2, 1, 2, 1, 2, 2, 1, 0, 2, 1, 0] (sum r1-6 8, r7-12 6); solved/round [2, 6, 4, 7, 7, 11, 14, 14, 13, 13, 11, 9] (sum r1-6 37, r7-12 74)
   cum solved [2, 8, 12, 19, 26, 37, 51, 65, 78, 91, 102, 111]
   fits AICc: linear 45.7 (np.float64(-18.561), np.float64(10.573)); saturating 53.3 (np.float64(576.85), np.float64(598.38), np.float64(0.02)); exponential 37.6 (np.float64(-83.95), np.float64(76.77), np.float64(0.08))
   library size per round [2, 8, 12, 19, 26, 37, 51, 65, 78, 91, 102, 111]
   work per solved (library vs scratch): lib 0.090 (n=88) scratch 4.02 (n=23)
   library-search work per composite vs library size: slope 0.00092 per item, 95% [0.00086, 0.00099]
   aid mean per round [0.833, 0.781, 0.729, 0.761, 0.725, 0.717, 0.696, 0.693, 0.685, 0.681, 0.681, 0.67]
   aid round 1 {'schema_grammar': 1.0, 'op_sets': 1.0, 'instances': 1.0, 'cex': 0.5, 'ladder_rule': 0.5, 'families': 1.0, 'mean': 0.833}
   aid round 12 {'schema_grammar': 1.0, 'op_sets': 0.769, 'instances': 1.0, 'cex': 0.5, 'ladder_rule': 0.5, 'families': 0.25, 'mean': 0.67}

## P5: found vs textbook static cost (main arm, base families with textbook entry)
| family | textbook | found (per seed) | match or beat |
|---|---|---|---|
| absdu | 5 | [5, 5] | yes |
| allmax | 2 | [2, 2] | yes |
| allmin | 2 | [2, 2] | yes |
| allreduce | 2 | [2, 2] | yes |
| bitonic | 1 | [1, 1] | yes |
| carry | 2 | [3, 3] | no |
| clp2 | 4 | [3, 3] | yes |
| eq | 3 | [4, 4] | no |
| flp2 | 4 | [3, 3] | yes |
| invgray | 2 | [2, 2] | yes |
| isneg | 1 | [2, 2] | no |
| ispow2 | 5 | [5, 5] | yes |
| maxu | 1 | [2, 2] | no |
| minu | 1 | [2, 2] | no |
| ntt | 2 | [2, 2] | yes |
| parity | 3 | [3, 3] | yes |
| popc | 2 | [2, 2] | yes |
| prefix | 2 | [2, 2] | yes |
| prefixmin | 2 | [3, 3] | no |
| rev | 3 | [3, 3] | yes |
| reverse | 1 | [1, 1] | yes |
| runmax | 2 | [2, 2] | yes |
| smear | 2 | [2, 2] | yes |
match or beat on 17 of 23 families

## Lessons log (main, seed 1)
round 2: ['SHIFTP', 'ARITH'] (gain 1.0 in int; gain 1.0 in int)
round 3: ['D_FLAT'] (nothing blocked-fixable, nothing pending: open class flat)
round 4: ['ORDER', 'MINMAX'] (gain 1.0 in flat; gain 2.0 in flat)
round 5: ['D_LISTS'] (nothing blocked-fixable, nothing pending: open class list)
round 6: ['L_PXOR', 'L_VADD'] (gain 1.0 in list; gain 1.0 in list)
round 7: ['L_SHIFT', 'L_VMM'] (gain 1.0 in list; gain 2.0 in list)
round 8: ['L_CE'] (gain 1.0 in list)
round 10: ['L_DC', 'L_BFLY'] (gain 1.0 in list; gain 1.0 in list)
round 11: ['L_BREV'] (gain 1.0 in list)
probe work total 178.3 of total spent 453.7
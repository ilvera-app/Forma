# TRIAD1 REPORT (2026-12-08). Short, plain words. Pass lines: PASS_LINES.md (written before any triad number).

## One line
The three-player loop RUNS on its own (teacher proposes, judge filters and is re-checked by exact runs, solver trains on verified solutions) and the solver reaches 93 of 96 on big test circuits (size 15-20). But the LEARNED TEACHER DID NOT BEAT the plain fixed random source (it is 2-4 tasks of 96 worse, interval includes 0), the learned judge adds nothing measurable to solve rate, and my test is too easy to show growth past size 14 (it is full at size 20). The one clear win: the judge needs the exact check (without it, its calibration error is 0.7, not 0.1). No pass line for the teacher or the growth was met. Details below.

## What was built (code: triad.py, all in this folder; zero2/zero3 untouched, engine copied)
- World: boolean functions of 6 inputs (64-bit tables), ops not/and/or/xor. Every claim checked exactly: solved = whole truth table equal; every solved program re-checked by a second python evaluator (judge_bad = 0 in every round of every run).
- SOLVER: ZERO3 guided bottom-up search, mixed expansion (half size order, half net order), small net retrained every round on its own verified solutions (pool replay). Budget 40,000 nodes per task, 150,000 for up to 40 failed tasks per round. No hindsight.
- TEACHER (task generator with 4 learned parts): family (random, xor chain, majority, symmetric, mux, arithmetic, composition, shared sub-parts), size bin (6..38), operator mix (6 profiles), sharing level. It is trained by a PAIRED-style reward: task is frontier if the 40k-node solver FAILS but the 150k-node solver (the 'antagonist') solves it = 1.0; solved with more than 2,500 nodes = 0.6; solved fast = 0.05; unsolved by both = 0. Times a novelty factor from a MAP-Elites archive (cell = essential variables x weight x sensitivity x family; 360 cells). Not hard-codable = at least 4 essential inputs, never equal to a test function or an earlier task. Archive also stores elite tasks and 20% of proposals are small mutations of elites. Learning rule: plain policy gradient on the 4 categorical choices, probability floor 0.02.
- JUDGE (3 learned heads), all calibrated/audited with EXACT outcomes: (a) will the solver solve this task within budget (boosted trees on 42 cheap features of the truth table; isotonic recalibration on a random 40-task audit sample per round that is ALWAYS run; used to skip tasks predicted solved at p>=0.97 or hopeless at p<=0.03 and to choose which tasks to spend search on; only from round 4); (b) is a candidate program (a stored value that matches 10 probe points) correct on the whole domain; (c) which of two programs is better under the CURRENT BRIEF: focus = softmax attention over a growing library of exact axes (size, depth, variables, xor count, not count, dag size...), fitted by pairwise logistic regression on exact brief outcomes. The brief is hidden and CHANGES: rounds 1-8 'small', 9-16 'shallow + few xors', 17-24 'few nots + small dag', 25+ 'small + 2x shallow'. The library starts with 3 axes and grows when a held-out check says an outside axis helps.
- LOOP: rounds of 3 minutes (limit was 25). Per round: teacher proposes 400, judge screens, 160 tasks run (40 are a uniform audit sample), failures get the big budget, solver and heads retrain, then the FIXED test is run. Test = 192 random circuits of nominal size 9..20 (16 per size), generated once, no size cap needed. Test targets are never training tasks.

## Arms (equal tasks per round: 160; compute is NOT exactly equal: see nodes column)
M main (2 seeds, 32 rounds), F fixed random source (ZERO3 F0 source, 2 seeds, F0 32 rounds, F1 24), HC hand curriculum (size ramp, 24), FT frozen teacher (uniform start distribution, 24), FJ frozen judge (all heads frozen after round 3, 24), NA no anchor (judge trains on its own verdicts from round 3, never recalibrated; the audit still runs but only to MEASURE, 24), ND no diversity archive (24), MQ = main with a 13x faster teacher learning rate (2 seeds, 24; added after I found the main teacher barely moves).
Controls on the test (budget 40k): plain size order 52/192 (ge15: 22), hand heuristic 121/192 (ge15: 52).

## Table 1: test solved of 192, per round (all sizes)
| round | F0 | F1 | HC0 | M0 | M1 | MQ0 | MQ1 | FT0 | FJ0 | NA0 | ND0 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 26 | 32 | 27 | 16 | 25 | 16 | 25 | 16 | 16 | 16 | 16 |
| 2 | 56 | 56 | 74 | 37 | 80 | 36 | 69 | 35 | 37 | 37 | 44 |
| 3 | 73 | 70 | 94 | 51 | 51 | 68 | 97 | 74 | 51 | 51 | 77 |
| 4 | 121 | 81 | 111 | 78 | 107 | 86 | 101 | 114 | 78 | 83 | 86 |
| 5 | 134 | 105 | 134 | 105 | 101 | 93 | 107 | 108 | 86 | 87 | 106 |
| 6 | 139 | 114 | 139 | 97 | 107 | 128 | 125 | 111 | 98 | 116 | 136 |
| 7 | 127 | 132 | 147 | 114 | 125 | 129 | 136 | 142 | 133 | 106 | 135 |
| 8 | 142 | 136 | 161 | 116 | 141 | 123 | 148 | 136 | 123 | 127 | 133 |
| 9 | 145 | 142 | 167 | 127 | 140 | 146 | 145 | 147 | 140 | 144 | 142 |
| 10 | 152 | 148 | 172 | 139 | 142 | 150 | 161 | 160 | 154 | 150 | 152 |
| 11 | 164 | 158 | 168 | 141 | 152 | 149 | 163 | 160 | 155 | 165 | 163 |
| 12 | 167 | 170 | 171 | 150 | 163 | 164 | 169 | 169 | 165 | 164 | 167 |
| 13 | 171 | 164 | 175 | 156 | 165 | 165 | 168 | 178 | 169 | 170 | 169 |
| 14 | 164 | 169 | 182 | 165 | 169 | 163 | 166 | 181 | 179 | 177 | 171 |
| 15 | 169 | 171 | 178 | 165 | 171 | 168 | 173 | 177 | 177 | 174 | 174 |
| 16 | 175 | 175 | 179 | 168 | 176 | 168 | 179 | 175 | 180 | 174 | 176 |
| 17 | 180 | 174 | 180 | 177 | 177 | 169 | 178 | 181 | 180 | 175 | 176 |
| 18 | 180 | 176 | 176 | 173 | 179 | 172 | 181 | 179 | 178 | 182 | 183 |
| 19 | 182 | 175 | 182 | 178 | 176 | 174 | 180 | 180 | 181 | 181 | 180 |
| 20 | 183 | 175 | 183 | 179 | 178 | 177 | 183 | 186 | 183 | 184 | 180 |
| 21 | 182 | 178 | 183 | 178 | 176 | 177 | 185 | 184 | 181 | 182 | 186 |
| 22 | 188 | 179 | 181 | 181 | 180 | 179 | 184 | 185 | 184 | 186 | 187 |
| 23 | 182 | 182 | 184 | 184 | 180 | 181 | 184 | 187 | 183 | 184 | 182 |
| 24 | 184 | 183 | 187 | 182 | 183 | 182 | 187 | 186 | 185 | 184 | 183 |
| 25 | 185 | - | - | 180 | 183 | - | - | - | - | - | - |
| 26 | 183 | - | - | 184 | 185 | - | - | - | - | - | - |
| 27 | 181 | - | - | 187 | 184 | - | - | - | - | - | - |
| 28 | 183 | - | - | 184 | 186 | - | - | - | - | - | - |
| 29 | 184 | - | - | 184 | 182 | - | - | - | - | - | - |
| 30 | 185 | - | - | 187 | 187 | - | - | - | - | - | - |
| 31 | 184 | - | - | 184 | 184 | - | - | - | - | - | - |
| 32 | 187 | - | - | 183 | 184 | - | - | - | - | - | - |

## Table 2: test solved of the 96 tasks with size >= 15, per round
| round | F0 | F1 | HC0 | M0 | M1 | MQ0 | MQ1 | FT0 | FJ0 | NA0 | ND0 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 10 | 14 | 10 | 3 | 10 | 3 | 10 | 3 | 3 | 3 | 3 |
| 2 | 23 | 22 | 26 | 14 | 36 | 11 | 31 | 13 | 14 | 14 | 16 |
| 3 | 32 | 28 | 40 | 17 | 22 | 28 | 43 | 29 | 17 | 17 | 32 |
| 4 | 54 | 32 | 50 | 31 | 49 | 39 | 42 | 48 | 31 | 33 | 38 |
| 5 | 58 | 47 | 58 | 41 | 46 | 38 | 48 | 47 | 39 | 41 | 44 |
| 6 | 64 | 51 | 65 | 42 | 46 | 58 | 54 | 46 | 48 | 50 | 60 |
| 7 | 60 | 54 | 69 | 50 | 56 | 56 | 58 | 65 | 59 | 51 | 58 |
| 8 | 66 | 62 | 74 | 50 | 63 | 58 | 68 | 60 | 56 | 57 | 63 |
| 9 | 67 | 64 | 79 | 56 | 65 | 67 | 64 | 65 | 61 | 66 | 63 |
| 10 | 70 | 65 | 83 | 61 | 66 | 69 | 75 | 74 | 75 | 69 | 66 |
| 11 | 79 | 71 | 79 | 62 | 68 | 68 | 74 | 77 | 70 | 76 | 73 |
| 12 | 79 | 80 | 83 | 70 | 74 | 79 | 79 | 81 | 80 | 78 | 76 |
| 13 | 85 | 77 | 84 | 73 | 77 | 77 | 77 | 85 | 81 | 80 | 77 |
| 14 | 78 | 80 | 89 | 79 | 79 | 76 | 74 | 89 | 86 | 86 | 79 |
| 15 | 81 | 81 | 87 | 77 | 81 | 77 | 78 | 86 | 86 | 83 | 83 |
| 16 | 82 | 85 | 86 | 78 | 87 | 78 | 85 | 84 | 88 | 80 | 85 |
| 17 | 86 | 85 | 87 | 83 | 85 | 79 | 84 | 88 | 86 | 83 | 86 |
| 18 | 86 | 87 | 83 | 80 | 85 | 80 | 86 | 85 | 86 | 90 | 89 |
| 19 | 88 | 83 | 87 | 84 | 84 | 83 | 85 | 86 | 87 | 88 | 85 |
| 20 | 89 | 84 | 89 | 85 | 85 | 84 | 87 | 91 | 88 | 89 | 87 |
| 21 | 86 | 84 | 91 | 84 | 84 | 86 | 91 | 90 | 86 | 88 | 91 |
| 22 | 92 | 87 | 88 | 89 | 87 | 88 | 88 | 90 | 89 | 91 | 92 |
| 23 | 89 | 87 | 91 | 90 | 86 | 88 | 89 | 91 | 88 | 89 | 88 |
| 24 | 92 | 89 | 92 | 88 | 89 | 88 | 92 | 91 | 89 | 89 | 88 |
| 25 | 91 | - | - | 85 | 90 | - | - | - | - | - | - |
| 26 | 91 | - | - | 90 | 91 | - | - | - | - | - | - |
| 27 | 89 | - | - | 92 | 90 | - | - | - | - | - | - |
| 28 | 92 | - | - | 90 | 92 | - | - | - | - | - | - |
| 29 | 89 | - | - | 90 | 89 | - | - | - | - | - | - |
| 30 | 90 | - | - | 92 | 92 | - | - | - | - | - | - |
| 31 | 90 | - | - | 89 | 89 | - | - | - | - | - | - |
| 32 | 93 | - | - | 89 | 90 | - | - | - | - | - | - |

## Table 3: frontier (largest size with >= 8 of 16 solved; test top is 20)
All arms reach frontier 20 (the top) and stay there from round 8-12 (HC 8, F0 9, FJ 9, MQ 10, FT 10, NA 10, ND 10, M0 11, M1 11, F1 12). The frontier cannot grow past 20 here: NOT MEASURABLE.

## Table 4: extra, harder tests on the FINAL nets (posthoc.py, posthoc2.py; M and F0 at round 32, others round 24)
| arm | final round | HARD test 168 tasks (size 21-34) 40k nodes | HARD 4k nodes | main test 192 at 10k | main test 192 at 2k |
|---|---|---|---|---|---|
| F0 | 32 | 144 | 86 | 164 | 109 |
| F1 | 24 | 143 | 75 | 163 | 99 |
| HC0 | 24 | 139 | 77 | 164 | 98 |
| M0 | 32 | 141 | 84 | 163 | 108 |
| M1 | 32 | 144 | 81 | 167 | 87 |
| MQ0 | 24 | 139 | 79 | 160 | 101 |
| MQ1 | 24 | 139 | 83 | 168 | 96 |
| FT0 | 24 | 147 | 84 | 170 | 101 |
| FJ0 | 24 | 145 | 81 | 163 | 102 |
| NA0 | 24 | 138 | 76 | 158 | 94 |
| ND0 | 24 | 141 | 78 | 162 | 101 |
Hard test = 168 random circuits of nominal size 21..34 (never trained on). Seed noise is large (M0 vs M1 at 4k: 84 vs 81 hard but 108 vs 87 on the 2k main test).

## Table 5: main run M0 per round (teacher classes, judge, archive)
| round | tasks run | solved small | frontier | trivial | mid | impossible | unknown | skip easy | eceA small | eceA big | judgeB ece | B false-acc@.5 | C acc | C lib size | cells total | nodes M |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 160 | 27 | 5 | 3 | 24 | 35 | 93 | 0 | - | - | - | -/- | - | 3 | 73 | 11.2 |
| 2 | 160 | 21 | 6 | 3 | 18 | 34 | 99 | 0 | 0.097 | 0.725 | 0.016 | 0/0 | 1.000 | 3 | 99 | 11.5 |
| 3 | 160 | 30 | 2 | 4 | 26 | 38 | 90 | 0 | 0.073 | 0.800 | 0.019 | 3/3 | 1.000 | 3 | 121 | 11.5 |
| 4 | 160 | 32 | 10 | 8 | 24 | 30 | 88 | 0 | 0.091 | 0.263 | 0.009 | 1/1 | 1.000 | 3 | 133 | 10.8 |
| 5 | 160 | 36 | 9 | 7 | 29 | 31 | 84 | 0 | 0.101 | 0.100 | 0.016 | 0/0 | 1.000 | 3 | 143 | 10.9 |
| 6 | 160 | 51 | 8 | 11 | 40 | 32 | 69 | 0 | 0.148 | 0.050 | 0.009 | 0/0 | 1.000 | 3 | 150 | 10.5 |
| 7 | 160 | 53 | 7 | 12 | 41 | 33 | 67 | 0 | 0.095 | 0.115 | 0.009 | 1/4 | 1.000 | 3 | 153 | 10.4 |
| 8 | 160 | 63 | 16 | 6 | 57 | 24 | 57 | 0 | 0.105 | 0.396 | 0.016 | 7/20 | 1.000 | 3 | 157 | 9.7 |
| 9 | 160 | 50 | 10 | 6 | 44 | 30 | 70 | 0 | 0.089 | 0.064 | 0.006 | 3/10 | 0.883 | 3 | 160 | 10.3 |
| 10 | 160 | 60 | 15 | 10 | 50 | 25 | 60 | 0 | 0.141 | 0.206 | 0.014 | 0/4 | 0.827 | 3 | 164 | 9.7 |
| 11 | 160 | 81 | 13 | 26 | 55 | 27 | 39 | 0 | 0.176 | 0.233 | 0.019 | 7/22 | 0.885 | 4 | 164 | 9.1 |
| 12 | 160 | 89 | 21 | 23 | 66 | 19 | 31 | 0 | 0.194 | 0.360 | 0.025 | 8/21 | 0.975 | 4 | 167 | 8.4 |
| 13 | 160 | 92 | 15 | 23 | 69 | 25 | 28 | 0 | 0.158 | 0.177 | 0.027 | 6/16 | 0.987 | 4 | 169 | 8.7 |
| 14 | 160 | 89 | 25 | 21 | 68 | 15 | 31 | 0 | 0.129 | 0.263 | 0.020 | 3/19 | 0.987 | 4 | 170 | 8.1 |
| 15 | 160 | 99 | 18 | 24 | 75 | 22 | 21 | 0 | 0.103 | 0.267 | 0.034 | 3/12 | 0.949 | 4 | 173 | 8.1 |
| 16 | 160 | 99 | 16 | 24 | 75 | 24 | 21 | 0 | 0.177 | 0.273 | 0.027 | 7/17 | 0.974 | 4 | 175 | 8.2 |
| 17 | 160 | 104 | 21 | 30 | 74 | 19 | 16 | 0 | 0.067 | 0.330 | 0.025 | 7/23 | 0.792 | 4 | 177 | 7.8 |
| 18 | 160 | 99 | 21 | 27 | 72 | 19 | 21 | 0 | 0.091 | 0.234 | 0.023 | 8/18 | 0.895 | 4 | 179 | 7.8 |
| 19 | 160 | 94 | 19 | 27 | 67 | 21 | 26 | 0 | 0.075 | 0.321 | 0.021 | 5/13 | 0.829 | 4 | 182 | 8.3 |
| 20 | 160 | 97 | 20 | 23 | 74 | 20 | 23 | 0 | 0.092 | 0.228 | 0.025 | 3/13 | 0.795 | 5 | 183 | 8.1 |
| 21 | 160 | 107 | 24 | 29 | 78 | 16 | 13 | 0 | 0.095 | 0.291 | 0.024 | 3/12 | 0.908 | 6 | 185 | 7.5 |
| 22 | 160 | 92 | 23 | 30 | 62 | 17 | 28 | 0 | 0.126 | 0.251 | 0.020 | 4/13 | 0.909 | 6 | 188 | 8.1 |
| 23 | 160 | 106 | 23 | 30 | 76 | 17 | 14 | 0 | 0.047 | 0.289 | 0.019 | 1/18 | 0.948 | 6 | 189 | 7.6 |
| 24 | 160 | 99 | 21 | 36 | 63 | 19 | 21 | 0 | 0.127 | 0.151 | 0.017 | 5/17 | 0.974 | 6 | 189 | 7.7 |
| 25 | 160 | 97 | 21 | 23 | 74 | 19 | 23 | 142 | 0.081 | 0.170 | 0.009 | 4/19 | 0.900 | 6 | 189 | 8.2 |
| 26 | 160 | 102 | 20 | 30 | 72 | 20 | 18 | 166 | 0.085 | 0.188 | 0.023 | 2/14 | 0.900 | 6 | 191 | 8.2 |
| 27 | 160 | 92 | 20 | 20 | 72 | 20 | 28 | 141 | 0.058 | 0.230 | 0.023 | 7/16 | 0.883 | 6 | 192 | 8.3 |
| 28 | 160 | 102 | 14 | 20 | 82 | 26 | 18 | 159 | 0.083 | 0.171 | 0.011 | 6/22 | 0.948 | 6 | 192 | 8.5 |
| 29 | 160 | 89 | 18 | 17 | 72 | 22 | 31 | 164 | 0.161 | 0.090 | 0.013 | 9/24 | 0.912 | 6 | 194 | 8.8 |
| 30 | 160 | 106 | 21 | 31 | 75 | 19 | 14 | 188 | 0.083 | 0.187 | 0.012 | 7/27 | 0.949 | 6 | 195 | 8.0 |
| 31 | 160 | 92 | 24 | 20 | 72 | 16 | 28 | 188 | 0.090 | 0.180 | 0.019 | 4/13 | 0.950 | 6 | 195 | 8.0 |
| 32 | 160 | 92 | 25 | 13 | 79 | 15 | 28 | 189 | 0.088 | 0.149 | 0.013 | 6/22 | 0.987 | 6 | 196 | 8.0 |

## Table 6: main run M1 per round
| round | tasks run | solved small | frontier | trivial | mid | impossible | unknown | skip easy | eceA small | eceA big | judgeB ece | B false-acc@.5 | C acc | C lib size | cells total | nodes M |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 160 | 32 | 2 | 3 | 29 | 38 | 88 | 0 | - | - | - | -/- | - | 3 | 67 | 11.4 |
| 2 | 160 | 23 | 2 | 3 | 20 | 38 | 97 | 0 | 0.087 | 0.825 | 0.039 | 5/5 | 1.000 | 3 | 98 | 11.7 |
| 3 | 160 | 49 | 7 | 14 | 35 | 33 | 71 | 0 | 0.340 | 0.550 | 0.033 | 0/0 | 1.000 | 3 | 110 | 10.7 |
| 4 | 160 | 20 | 10 | 4 | 16 | 30 | 100 | 0 | 0.183 | 0.088 | 0.021 | 5/5 | 1.000 | 3 | 123 | 11.2 |
| 5 | 160 | 60 | 12 | 19 | 41 | 28 | 60 | 0 | 0.208 | 0.258 | 0.029 | 0/0 | 1.000 | 3 | 129 | 9.9 |
| 6 | 160 | 47 | 9 | 11 | 36 | 31 | 73 | 0 | 0.099 | 0.094 | 0.007 | 0/0 | 1.000 | 3 | 138 | 10.5 |
| 7 | 160 | 61 | 6 | 15 | 46 | 34 | 59 | 0 | 0.099 | 0.100 | 0.012 | 0/0 | 1.000 | 3 | 149 | 10.2 |
| 8 | 160 | 74 | 14 | 14 | 60 | 26 | 46 | 0 | 0.093 | 0.158 | 0.029 | 1/7 | 1.000 | 3 | 156 | 9.5 |
| 9 | 160 | 84 | 19 | 21 | 63 | 21 | 36 | 0 | 0.188 | 0.286 | 0.029 | 0/8 | 0.844 | 3 | 162 | 8.6 |
| 10 | 160 | 84 | 13 | 16 | 68 | 27 | 36 | 0 | 0.227 | 0.275 | 0.017 | 2/12 | 0.905 | 3 | 167 | 9.1 |
| 11 | 160 | 74 | 13 | 13 | 61 | 27 | 46 | 0 | 0.119 | 0.144 | 0.013 | 3/8 | 0.949 | 3 | 171 | 9.3 |
| 12 | 160 | 99 | 16 | 25 | 74 | 24 | 21 | 0 | 0.187 | 0.255 | 0.028 | 2/8 | 0.910 | 4 | 171 | 8.5 |
| 13 | 160 | 98 | 21 | 25 | 73 | 19 | 22 | 0 | 0.173 | 0.307 | 0.023 | 2/14 | 0.949 | 4 | 173 | 7.9 |
| 14 | 160 | 104 | 20 | 25 | 79 | 20 | 16 | 0 | 0.128 | 0.306 | 0.021 | 2/16 | 0.949 | 4 | 176 | 8.2 |
| 15 | 160 | 93 | 22 | 28 | 65 | 18 | 27 | 0 | 0.202 | 0.233 | 0.021 | 10/22 | 0.950 | 4 | 178 | 8.0 |
| 16 | 160 | 102 | 19 | 27 | 75 | 21 | 18 | 0 | 0.091 | 0.191 | 0.019 | 9/23 | 1.000 | 4 | 182 | 8.1 |
| 17 | 160 | 99 | 23 | 28 | 71 | 17 | 21 | 0 | 0.105 | 0.253 | 0.020 | 2/13 | 0.835 | 4 | 183 | 7.8 |
| 18 | 160 | 92 | 23 | 25 | 67 | 17 | 28 | 0 | 0.087 | 0.188 | 0.021 | 1/5 | 0.838 | 4 | 184 | 8.0 |
| 19 | 160 | 111 | 22 | 28 | 83 | 18 | 9 | 0 | 0.099 | 0.301 | 0.027 | 0/8 | 0.883 | 5 | 184 | 7.6 |
| 20 | 160 | 107 | 24 | 19 | 88 | 16 | 13 | 0 | 0.078 | 0.210 | 0.023 | 8/18 | 0.911 | 5 | 185 | 7.6 |
| 21 | 160 | 96 | 25 | 25 | 71 | 15 | 24 | 0 | 0.090 | 0.199 | 0.018 | 2/12 | 0.925 | 5 | 186 | 7.6 |
| 22 | 160 | 110 | 25 | 28 | 82 | 15 | 10 | 0 | 0.143 | 0.239 | 0.019 | 6/16 | 0.921 | 5 | 186 | 7.3 |
| 23 | 160 | 103 | 19 | 27 | 76 | 21 | 17 | 0 | 0.115 | 0.177 | 0.026 | 6/16 | 0.921 | 5 | 188 | 7.8 |
| 24 | 160 | 112 | 26 | 30 | 82 | 14 | 8 | 0 | 0.097 | 0.244 | 0.027 | 5/15 | 0.962 | 6 | 191 | 7.3 |
| 25 | 160 | 109 | 22 | 30 | 79 | 18 | 11 | 0 | 0.132 | 0.184 | 0.020 | 6/14 | 0.925 | 6 | 192 | 7.5 |
| 26 | 160 | 112 | 24 | 31 | 81 | 16 | 8 | 0 | 0.095 | 0.151 | 0.028 | 2/11 | 0.872 | 6 | 192 | 7.3 |
| 27 | 160 | 103 | 24 | 30 | 73 | 16 | 17 | 0 | 0.078 | 0.220 | 0.013 | 2/16 | 0.975 | 6 | 194 | 7.8 |
| 28 | 160 | 92 | 24 | 28 | 64 | 16 | 28 | 0 | 0.092 | 0.162 | 0.009 | 4/15 | 0.936 | 6 | 194 | 7.9 |
| 29 | 160 | 107 | 28 | 28 | 79 | 12 | 13 | 0 | 0.118 | 0.181 | 0.014 | 8/24 | 0.949 | 6 | 195 | 7.2 |
| 30 | 160 | 103 | 30 | 24 | 79 | 10 | 17 | 145 | 0.115 | 0.199 | 0.013 | 6/13 | 0.975 | 6 | 196 | 7.0 |
| 31 | 160 | 104 | 22 | 22 | 82 | 18 | 16 | 146 | 0.051 | 0.142 | 0.014 | 3/16 | 1.000 | 6 | 196 | 8.1 |
| 32 | 160 | 104 | 28 | 16 | 88 | 12 | 16 | 164 | 0.065 | 0.188 | 0.021 | 6/14 | 0.949 | 6 | 197 | 7.8 |

## Table 7: fast-teacher run MQ0 per round (teacher collapse check)
| round | tasks run | solved small | frontier | trivial | mid | impossible | unknown | skip easy | eceA small | eceA big | judgeB ece | B false-acc@.5 | C acc | C lib size | cells total | nodes M |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 160 | 27 | 5 | 3 | 24 | 35 | 93 | 0 | - | - | - | -/- | - | 3 | 73 | 11.2 |
| 2 | 160 | 17 | 7 | 3 | 14 | 33 | 103 | 0 | 0.209 | 0.750 | 0.007 | 1/3 | 1.000 | 3 | 100 | 11.4 |
| 3 | 160 | 31 | 5 | 2 | 29 | 35 | 89 | 0 | 0.086 | 0.675 | 0.013 | 0/0 | 1.000 | 3 | 109 | 11.4 |
| 4 | 160 | 51 | 6 | 8 | 43 | 34 | 69 | 0 | 0.100 | 0.062 | 0.029 | 0/0 | 1.000 | 3 | 118 | 10.7 |
| 5 | 160 | 59 | 16 | 12 | 47 | 24 | 61 | 0 | 0.227 | 0.317 | 0.024 | 0/1 | 1.000 | 3 | 131 | 9.8 |
| 6 | 160 | 54 | 19 | 4 | 50 | 21 | 66 | 0 | 0.123 | 0.312 | 0.011 | 0/0 | 1.000 | 3 | 139 | 9.6 |
| 7 | 160 | 103 | 11 | 22 | 81 | 29 | 17 | 0 | 0.324 | 0.300 | 0.047 | 1/6 | 0.987 | 3 | 141 | 8.5 |
| 8 | 160 | 84 | 15 | 19 | 65 | 25 | 36 | 0 | 0.099 | 0.200 | 0.034 | 2/11 | 1.000 | 3 | 146 | 9.2 |
| 9 | 160 | 88 | 12 | 21 | 67 | 28 | 32 | 0 | 0.208 | 0.246 | 0.032 | 2/7 | 0.844 | 3 | 151 | 9.1 |
| 10 | 160 | 83 | 12 | 17 | 66 | 28 | 37 | 0 | 0.169 | 0.141 | 0.019 | 1/9 | 0.901 | 4 | 157 | 9.2 |
| 11 | 160 | 92 | 16 | 27 | 65 | 24 | 28 | 0 | 0.088 | 0.250 | 0.019 | 3/14 | 0.987 | 4 | 163 | 8.4 |
| 12 | 160 | 88 | 18 | 21 | 67 | 22 | 32 | 0 | 0.092 | 0.250 | 0.019 | 2/7 | 0.973 | 4 | 166 | 8.6 |
| 13 | 160 | 99 | 18 | 24 | 75 | 22 | 21 | 0 | 0.141 | 0.352 | 0.022 | 3/14 | 0.987 | 4 | 167 | 8.3 |
| 14 | 160 | 109 | 22 | 39 | 70 | 18 | 11 | 0 | 0.139 | 0.223 | 0.033 | 3/16 | 0.987 | 4 | 169 | 7.8 |
| 15 | 160 | 102 | 24 | 31 | 71 | 16 | 18 | 0 | 0.151 | 0.231 | 0.024 | 3/17 | 0.973 | 4 | 171 | 7.8 |
| 16 | 160 | 97 | 24 | 30 | 67 | 16 | 23 | 0 | 0.034 | 0.214 | 0.015 | 2/11 | 0.975 | 4 | 172 | 8.2 |
| 17 | 160 | 109 | 25 | 41 | 68 | 15 | 11 | 0 | 0.141 | 0.300 | 0.029 | 2/14 | 0.833 | 4 | 174 | 7.0 |
| 18 | 160 | 104 | 24 | 23 | 81 | 16 | 16 | 0 | 0.166 | 0.156 | 0.020 | 4/16 | 0.895 | 4 | 174 | 7.4 |
| 19 | 160 | 102 | 20 | 20 | 82 | 20 | 18 | 0 | 0.214 | 0.147 | 0.014 | 2/15 | 0.924 | 5 | 174 | 8.1 |
| 20 | 160 | 100 | 23 | 23 | 77 | 17 | 20 | 0 | 0.128 | 0.214 | 0.027 | 7/27 | 0.920 | 5 | 176 | 7.6 |
| 21 | 160 | 101 | 19 | 20 | 81 | 21 | 19 | 0 | 0.169 | 0.128 | 0.025 | 4/12 | 0.897 | 6 | 177 | 8.0 |
| 22 | 160 | 118 | 24 | 26 | 92 | 16 | 2 | 0 | 0.135 | 0.196 | 0.036 | 4/23 | 0.949 | 6 | 178 | 7.3 |
| 23 | 160 | 100 | 17 | 23 | 77 | 23 | 20 | 0 | 0.135 | 0.162 | 0.013 | 3/15 | 0.933 | 6 | 178 | 8.4 |
| 24 | 160 | 113 | 22 | 27 | 86 | 18 | 7 | 0 | 0.139 | 0.105 | 0.025 | 6/17 | 0.974 | 6 | 179 | 7.5 |

## Results against the pass lines (no rounding)
- T1 learned teacher beats fixed source by >= 15% at round 24 on size >= 15, both seeds: FAIL. Round 24, ge15 of 96: M 88 / 89, MQ 88 / 92, F 92 / 89, HC 92. Pooled two seeds (of 192): M 177, MQ 180, F 181; M minus F = -4 [-11, +3], MQ minus F = -1 [-8, +6]. The learned teacher is never better; early (rounds 1-8) it is WORSE (round 8: M0 50 vs F0 66, interval [-25,-7]), because its first tasks (structured families, sizes up to 38) are harder and give fewer solved examples. The ceiling effect (93 of 96 at the end) also makes a 15% gain impossible: F is already at 92-96%.
- T2 frontier grows >= 1 level per 3 rounds: NOT MEASURABLE (test is at its top, 20, from round 11 at the latest; the hard 21..34 test is also ~85% solved at the end). ge15 solved from round 24 to 32: F0 89.6 -> 90.8, M0 87.2 -> 90.0, M1 86.2 -> 90.4 (rounds 20-24 mean vs 28-32 mean; slope of 1 task per 4 rounds, not shown to be above 0). Growth beyond size 14 for 30 rounds: the SOLVER is already at the top in round 11. Fits of ge15 vs round: exponential has the lowest AICc in 10 of 11 runs, saturating in 1 (F1), linear never (analysis_out.txt) but every curve is a rise-then-flat shape bounded by 96, so no growth law is claimed. Total compute per round is flat (about 7-11M nodes), no compute growth.
- J1 judge calibrated, ECE <= 0.05: FAIL for 'will the solver solve it within budget' (anchored arms, small budget, pooled rounds 19-24, after recalibration): M0 0.094, M1 0.104, MQ0 0.153, MQ1 0.105, FT0 0.087, ND0 0.100 (raw before recalibration 0.28-0.32). The 'big budget' head is worse (0.16-0.26). Accuracy of the yes/no at 0.5: 0.85-0.88. Judge (b) program-correctness head: ECE 0.014 (it is tiny because almost all candidates are wrong), but its false accepts at p>=0.5 were 21 of 86 (M0), 27 of 85 (M1): a quarter of what it accepts is wrong; at p>=0.9 it accepts nothing. So the judge (b) is NOT safe to trust alone; the exact check is what makes the delivered programs right (0 bad).
- J2 no-anchor judge degrades: PASS (clear). NA0 ECE 0.74 vs anchored 0.09 (8x); FJ0 (frozen, so also not re-fitted to the solver that keeps improving) 0.69. False accepts of judge (b) cannot be compared (no-anchor judge accepts only 7 candidates). Easy-skip verdicts: anchored M0 0 wrong of 0 in last 6 rounds, MQ1 2 of 52; NA 0 of 12.
- J3 focus judge accuracy >= 0.85 after 2 rounds of each brief stage: PARTLY MET, so FAIL as written: mean pairwise accuracy on fresh exact pairs rounds 9-24 is 0.907 (M0), 0.916 (M1), but it is NOT better than 'size only' by a clear margin in the first rounds of a stage (round 9: 0.88 vs 0.86; round 17: 0.79 vs 0.82; round 20: 0.79 vs 0.79), and both are poor right after the brief changes. The library grew from 3 to 6 axes in both seeds (it added nxor, nnot, dag: the axes the later briefs need); no-anchor judge C (NA0) stayed at 3 axes with focus on size 0.97 (stuck on the old brief).
- A1 learned teacher adds something over frozen teacher: FAIL. M minus FT at round 24: -3 [-8, +2] and -2 [-7, +3].
- A2 learned judge adds over frozen judge: FAIL. M minus FJ: -1 [-8, +6], 0 [-4, +4].
- A3 archive adds over no archive: FAIL. M minus ND: 0 [-5, +5], +1 [-3, +6]. The archive does give more cell coverage than F (189-197 cells vs 32) but this did not help the test.
- A4 teacher collapse indicators: main teacher PASSES (impossible share 12-19%, trivial 15-36% of executed tasks after round 5; entropy of its distribution stays 2.04 of 2.08, so it did not collapse because it barely moved). The 13x faster teacher (MQ) COLLAPSED in diversity: its distribution went to family xor-chain 0.82 / size bin 18-21 0.84 (MQ0 round 24; MQ1 shared-parts 0.53, size 0.83), entropy 0.3-0.7 of 2.08, while the shares of impossible/trivial tasks stayed under 30%. Collapse of the distribution, not to impossible or easy tasks (the gate worked) but to ONE kind of task. Test result still equal to F (-1 [-8, +6]).
- Judge used to save compute: it skipped 1,337 (M0) and 455 (M1) 'easy' tasks over the run and 0 hopeless ones (it never got the big-budget head confident enough); the cost is that M uses MORE nodes than F (220M vs 162M at round 24) because its tasks are harder; HC (the size ramp) used 127M and got the same result as F.
- Main honest comparison at equal tasks: fixed source F, hand ramp HC, and all learned variants end within 4 tasks of each other (88-92 of 96); the differences are inside the paired intervals. In this closed world with this test, the plain random source is already as good, and my teacher cannot be shown to add.

## Failure modes found
1. Teacher barely moves with sensible learning rate (main M): policy changes by < 0.07 in 32 rounds; so 'learned teacher' in M is really a fixed mixture of 8 task families, which starts worse than F. With a fast rate (MQ) it collapses to one family. I did not find a middle setting (only two rates tried).
2. Ceiling: the test is solved to 93-97%, so a teacher cannot show gains; random circuits of size 15-20 are mostly simple functions (many reducible). A harder test (true minimal-size hard functions) is needed, not built.
3. Judge (a) is not calibrated to ECE 0.05 with 40 audit tasks per round; the solver changes every round, so the target moves (frozen judge ECE 0.69).
4. Judge (b) accepts wrong programs in a quarter of its verdicts; only the exact check stops them.
5. Early rounds: structured/large tasks give few solutions (M: 16 vs F: 26 test tasks at round 1).

## Limits (said plainly)
Seeds: main 2, F 2 (F1 24 rounds), MQ 2, ablations 1 seed each; differences of 1-4 tasks are noise. Compute not exactly equal (M uses 1.3x F's nodes; HC 0.8x). Judge heads (b) and (c) are measured, not wired into the solver's training (the brief did not change what the solver learns): so 'judge ranks' is only shown standalone. Equal-compute with M's extra nodes given to F: not run. Ablation M reference at round 24 comes from M's own curve (M continued to 32). Elite mutation and archive sampling were on in M, FT, FJ, NA, ND(off), MQ. All numbers come from my scripts; I looked at the per-round logs and per-size tables, not only totals. Nothing outside triad1/ changed except the MASTER.md log line.

## Files
triad.py (all loops and heads), analyze.py, posthoc.py, posthoc2.py, queue.sh, queue2.sh, PASS_LINES.md, progress_*.md and rounds_*.jsonl (every number per round), sol_*.jsonl (per-task test results), analysis_out.txt (fits, bootstraps, calibration), posthoc*.json, controls.json, state_*.pkl (small, deletable).

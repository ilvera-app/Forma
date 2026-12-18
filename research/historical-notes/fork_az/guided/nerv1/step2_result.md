# NERV1 step 2: operator chooser (auto)
rounds done: {'FIXED0': 16, 'FIXED1': 16, 'BANDIT0': 16, 'BANDIT1': 16, 'UNIFORM0': 16, 'SHUF0': 16}
## TEST U per round (210 tasks)
| r | FIXED0 | FIXED1 | BANDIT0 | BANDIT1 | UNIFORM0 | SHUF0 |
|---|---|---|---|---|---|---|
| 1 | 0.054/0.12 | 0.024/0.07 | 0.038/0.09 | 0.020/0.06 | 0.050/0.10 | 0.050/0.12 |
| 2 | 0.101/0.20 | 0.067/0.12 | 0.065/0.17 | 0.109/0.24 | 0.097/0.17 | 0.075/0.27 |
| 3 | 0.091/0.29 | 0.121/0.23 | 0.117/0.28 | 0.097/0.21 | 0.115/0.21 | 0.073/0.25 |
| 4 | 0.129/0.30 | 0.113/0.20 | 0.113/0.26 | 0.081/0.18 | 0.109/0.26 | 0.030/0.29 |
| 5 | 0.135/0.30 | 0.091/0.24 | 0.121/0.33 | 0.109/0.20 | 0.093/0.20 | 0.063/0.23 |
| 6 | 0.117/0.23 | 0.115/0.21 | 0.123/0.24 | 0.089/0.16 | 0.125/0.25 | 0.056/0.39 |
| 7 | 0.141/0.29 | 0.139/0.27 | 0.133/0.28 | 0.103/0.20 | 0.153/0.32 | 0.036/0.35 |
| 8 | 0.141/0.31 | 0.137/0.30 | 0.119/0.35 | 0.097/0.17 | 0.125/0.30 | 0.050/0.40 |
| 9 | 0.137/0.30 | 0.137/0.35 | 0.181/0.38 | 0.115/0.26 | 0.103/0.32 | 0.073/0.35 |
| 10 | 0.179/0.32 | 0.185/0.39 | 0.163/0.33 | 0.113/0.24 | 0.163/0.31 | 0.056/0.38 |
| 11 | 0.175/0.27 | 0.187/0.38 | 0.169/0.35 | 0.135/0.22 | 0.177/0.35 | 0.089/0.36 |
| 12 | 0.151/0.26 | 0.200/0.32 | 0.157/0.34 | 0.127/0.23 | 0.157/0.32 | 0.113/0.42 |
| 13 | 0.200/0.31 | 0.159/0.27 | 0.133/0.29 | 0.161/0.24 | 0.165/0.29 | 0.115/0.34 |
| 14 | 0.206/0.32 | 0.167/0.29 | 0.187/0.36 | 0.165/0.25 | 0.169/0.30 | 0.125/0.38 |
| 15 | 0.165/0.30 | 0.171/0.30 | 0.200/0.36 | 0.208/0.30 | 0.165/0.29 | 0.121/0.38 |
| 16 | 0.192/0.29 | 0.179/0.33 | 0.192/0.36 | 0.208/0.31 | 0.190/0.35 | 0.117/0.41 |
(U/solved)
## P2a at round 16: BANDIT (2 seeds) minus FIXED (2 seeds), paired over tasks
- TEST U diff +0.0149 [-0.0169, +0.0476] line +0.02 with lower bound > 0 -> FAIL
- solved share 0.333 vs 0.310: diff +0.0238 [-0.0238, +0.0714], relative +7.7% (line +10% with lower bound > 0) -> FAIL
- seed 0: dU +0.0000 [-0.0456, +0.0476]
- seed 1: dU +0.0298 [-0.0139, +0.0754]
## P2b BANDIT minus UNIFORM0: dU +0.0099 [-0.0268, +0.0447] -> FAIL
   (FIXED minus UNIFORM0: -0.0050 [-0.0377, +0.0278])
## P2b BANDIT minus SHUF0: dU +0.0833 [+0.0516, +0.1161] -> PASS
   (FIXED minus SHUF0: +0.0685 [+0.0367, +0.1012])
## operator stats (cumulative tries / successes / nodes), last round, successes per million nodes
- FIXED0: bounded: 15110/93/16.12M (6 per M, 24% nodes); law: 4720/62/2.75M (23 per M, 4% nodes); sub: 15059/223/0.49M (457 per M, 1% nodes); resyn: 14468/49/7.77M (6 per M, 12% nodes); forms: 23345/405/13.14M (31 per M, 20% nodes); recomb: 14442/278/26.60M (10 per M, 40% nodes)
- FIXED1: bounded: 5843/102/15.54M (7 per M, 24% nodes); law: 0/0/0.00M (0 per M, 0% nodes); sub: 8607/299/0.45M (658 per M, 1% nodes); resyn: 8499/88/11.41M (8 per M, 18% nodes); forms: 11805/442/14.29M (31 per M, 22% nodes); recomb: 10902/311/22.34M (14 per M, 35% nodes)
- BANDIT0: bounded: 13751/66/11.98M (6 per M, 17% nodes); law: 602/1/0.35M (3 per M, 1% nodes); sub: 17382/165/0.58M (284 per M, 1% nodes); resyn: 13709/43/11.43M (4 per M, 17% nodes); forms: 18087/377/11.86M (32 per M, 17% nodes); recomb: 18586/455/32.44M (14 per M, 47% nodes) | Q {'bounded': 0.026, 'law': 0.0, 'sub': 0.065, 'resyn': 0.031, 'forms': 0.021, 'recomb': 0.053}
- BANDIT1: bounded: 5203/35/9.65M (4 per M, 15% nodes); law: 1896/11/1.12M (10 per M, 2% nodes); sub: 9563/184/0.46M (403 per M, 1% nodes); resyn: 5653/65/12.45M (5 per M, 20% nodes); forms: 8989/291/12.65M (23 per M, 20% nodes); recomb: 9691/300/27.47M (11 per M, 43% nodes) | Q {'bounded': 0.001, 'law': 0.0, 'sub': 0.001, 'resyn': 0.002, 'forms': 0.001, 'recomb': 0.001}
- UNIFORM0: bounded: 15497/90/19.53M (5 per M, 30% nodes); law: 923/57/0.52M (110 per M, 1% nodes); sub: 15226/193/0.36M (530 per M, 1% nodes); resyn: 15526/123/19.31M (6 per M, 30% nodes); forms: 15427/326/7.52M (43 per M, 12% nodes); recomb: 15615/243/17.38M (14 per M, 27% nodes)
- SHUF0: bounded: 1711/32/3.56M (9 per M, 5% nodes); law: 1562/50/0.89M (56 per M, 1% nodes); sub: 36757/142/0.54M (265 per M, 1% nodes); resyn: 10772/301/40.53M (7 per M, 61% nodes); forms: 1774/190/1.77M (107 per M, 3% nodes); recomb: 4799/359/19.57M (18 per M, 29% nodes) | Q {'bounded': 0.066, 'law': 0.119, 'sub': 0.191, 'resyn': 1.904, 'forms': 0.015, 'recomb': 1.735}
## nodes/task last round (cap check)
- FIXED0: 46585
- FIXED1: 45311
- BANDIT0: 45229
- BANDIT1: 45859
- UNIFORM0: 45547
- SHUF0: 44308
## leaks / wrong programs (must be 0)
- FIXED0: store blocked 48215, bad 0, law changed behaviour 0
- FIXED1: store blocked 48704, bad 0, law changed behaviour 0
- BANDIT0: store blocked 65063, bad 0, law changed behaviour 0
- BANDIT1: store blocked 43854, bad 0, law changed behaviour 0
- UNIFORM0: store blocked 37130, bad 0, law changed behaviour 0
- SHUF0: store blocked 59359, bad 0, law changed behaviour 0
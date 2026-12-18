R1 selfplay: 96 tasks solved 62 (L1 53 L2 8 L3 1) unsolved 34 found-size mean 2.1 max 5 n>=6 0 n>=10 0 | gen-size of tasks mean 5.7 max 12 solved-gen mean 5.6 | evals 119.9M judge_bad 0 {'pc': 0.2708333333333333, 'k': 1.0, 'loc': 4.0, 'pilot': [56, 12, 28]} (64s)
R1 train: pool rows 5888 (weight sum 10904) loss 0.552 (17s)
R1 TEST learned: 55/240 f50 0 bands 5-8 15 9-12 13 13-16 9 17-20 14 21-24 4 found>=4 1 >=6 0 >=8 0 >=10 0 dagmean 1.8 max 4 per {5: 5, 6: 4, 7: 2, 8: 4, 9: 4, 10: 2, 11: 2, 12: 5, 13: 3, 14: 2, 15: 3, 16: 1, 17: 4, 18: 1, 19: 4, 20: 5, 21: 0, 22: 2, 23: 2, 24: 0} bad 0 (189s)
R1 done 4.5 min
R2 selfplay: 96 tasks solved 46 (L1 38 L2 8 L3 0) unsolved 50 found-size mean 2.0 max 4 n>=6 0 n>=10 0 | gen-size of tasks mean 8.7 max 14 solved-gen mean 6.9 | evals 162.4M judge_bad 0 {'pc': 0.125, 'k': -0.5833333333333333, 'loc': 12.0, 'pilot': [67, 1, 28]} (640s)
R2 train: pool rows 9968 (weight sum 17479) loss 0.337 (2s)
R2 TEST learned: 55/240 f50 0 bands 5-8 16 9-12 13 13-16 7 17-20 15 21-24 4 found>=4 4 >=6 0 >=8 0 >=10 0 dagmean 2.0 max 5 per {5: 5, 6: 4, 7: 2, 8: 5, 9: 4, 10: 2, 11: 2, 12: 5, 13: 3, 14: 1, 15: 2, 16: 1, 17: 3, 18: 3, 19: 4, 20: 5, 21: 0, 22: 2, 23: 2, 24: 0} bad 0 (256s)
R2 done 15.0 min
R3 selfplay: 96 tasks solved 47 (L1 35 L2 11 L3 1) unsolved 49 found-size mean 2.4 max 8 n>=6 3 n>=10 0 | gen-size of tasks mean 6.2 max 12 solved-gen mean 5.4 | evals 170.6M judge_bad 0 {'pc': 0.20833333333333334, 'k': -5.083333333333333, 'loc': 11.357142857142858, 'pilot': [65, 3, 28]} (742s)
R3 train: pool rows 15028 (weight sum 30001) loss 0.482 (2s)
R3 TEST learned: 65/240 f50 0 bands 5-8 18 9-12 15 13-16 10 17-20 15 21-24 7 found>=4 17 >=6 5 >=8 1 >=10 0 dagmean 2.6 max 8 per {5: 5, 6: 4, 7: 4, 8: 5, 9: 4, 10: 3, 11: 3, 12: 5, 13: 3, 14: 2, 15: 2, 16: 3, 17: 6, 18: 1, 19: 3, 20: 5, 21: 1, 22: 3, 23: 2, 24: 1} bad 0 (193s)
R3 done 15.6 min
R4 selfplay: 96 tasks solved 57 (L1 41 L2 15 L3 1) unsolved 39 found-size mean 3.2 max 7 n>=6 6 n>=10 0 | gen-size of tasks mean 5.1 max 10 solved-gen mean 4.7 | evals 141.4M judge_bad 0 {'pc': 0.2881944444444444, 'k': -7.916666666666666, 'loc': 9.5, 'pilot': [62, 6, 28]} (519s)
R4 train: pool rows 22610 (weight sum 47703) loss 0.549 (2s)
R4 TEST learned: 86/240 f50 7 bands 5-8 25 9-12 19 13-16 12 17-20 20 21-24 10 found>=4 32 >=6 12 >=8 2 >=10 0 dagmean 3.2 max 8 per {5: 7, 6: 6, 7: 6, 8: 6, 9: 5, 10: 4, 11: 4, 12: 6, 13: 3, 14: 3, 15: 3, 16: 3, 17: 6, 18: 4, 19: 5, 20: 5, 21: 2, 22: 3, 23: 3, 24: 2} bad 0 (154s)
R4 TEST shuffled: 54/240 f50 0 bands 5-8 13 9-12 14 13-16 8 17-20 15 21-24 4 found>=4 0 >=6 0 >=8 0 >=10 0 dagmean 1.8 max 3 per {5: 5, 6: 2, 7: 2, 8: 4, 9: 4, 10: 2, 11: 2, 12: 6, 13: 3, 14: 1, 15: 3, 16: 1, 17: 3, 18: 3, 19: 4, 20: 5, 21: 0, 22: 2, 23: 2, 24: 0} bad 0 (185s)
R4 TEST frozen: 55/240 f50 0 bands 5-8 15 9-12 13 13-16 9 17-20 14 21-24 4 found>=4 1 >=6 0 >=8 0 >=10 0 dagmean 1.8 max 4 per {5: 5, 6: 4, 7: 2, 8: 4, 9: 4, 10: 2, 11: 2, 12: 5, 13: 3, 14: 2, 15: 3, 16: 1, 17: 4, 18: 1, 19: 4, 20: 5, 21: 0, 22: 2, 23: 2, 24: 0} bad 0 (179s)
R4 done 17.4 min
R5 selfplay: 96 tasks solved 74 (L1 55 L2 17 L3 2) unsolved 22 found-size mean 3.8 max 8 n>=6 11 n>=10 0 | gen-size of tasks mean 4.8 max 8 solved-gen mean 4.7 | evals 85.2M judge_bad 0 {'pc': 0.3020833333333333, 'k': -8.0, 'loc': 10.0, 'pilot': [56, 12, 28]} (318s)
R5 train: pool rows 33755 (weight sum 75787) loss 0.575 (3s)
R5 TEST learned: 86/240 f50 7 bands 5-8 26 9-12 18 13-16 13 17-20 18 21-24 11 found>=4 34 >=6 9 >=8 0 >=10 0 dagmean 3.1 max 7 per {5: 7, 6: 7, 7: 6, 8: 6, 9: 4, 10: 3, 11: 5, 12: 6, 13: 3, 14: 3, 15: 4, 16: 3, 17: 5, 18: 4, 19: 4, 20: 5, 21: 3, 22: 3, 23: 2, 24: 3} bad 0 (161s)
R5 done 8.0 min
R6 selfplay: 96 tasks solved 62 (L1 49 L2 12 L3 1) unsolved 34 found-size mean 3.8 max 10 n>=6 10 n>=10 1 | gen-size of tasks mean 4.8 max 11 solved-gen mean 4.5 | evals 109.0M judge_bad 0 {'pc': 0.3923611111111111, 'k': -8.0, 'loc': 4.72972972972973, 'pilot': [52, 16, 28]} (387s)
R6 train: pool rows 43204 (weight sum 95484) loss 0.526 (4s)
R6 TEST learned: 96/240 f50 7 bands 5-8 27 9-12 22 13-16 15 17-20 21 21-24 11 found>=4 46 >=6 22 >=8 5 >=10 0 dagmean 3.7 max 9 per {5: 9, 6: 7, 7: 6, 8: 5, 9: 6, 10: 6, 11: 4, 12: 6, 13: 3, 14: 5, 15: 4, 16: 3, 17: 6, 18: 4, 19: 6, 20: 5, 21: 3, 22: 3, 23: 3, 24: 2} bad 0 (166s)
R6 done 9.3 min
R7 selfplay: 96 tasks solved 72 (L1 57 L2 15 L3 0) unsolved 24 found-size mean 4.0 max 10 n>=6 16 n>=10 1 | gen-size of tasks mean 4.8 max 8 solved-gen mean 4.7 | evals 111.2M judge_bad 0 {'pc': 0.4097222222222222, 'k': -7.152777777777778, 'loc': 4.483870967741935, 'pilot': [53, 15, 28]} (469s)
R7 train: pool rows 55002 (weight sum 120290) loss 0.510 (5s)
R7 TEST learned: 100/240 f50 8 bands 5-8 31 9-12 20 13-16 15 17-20 21 21-24 13 found>=4 47 >=6 23 >=8 10 >=10 2 dagmean 3.8 max 12 per {5: 10, 6: 7, 7: 8, 8: 6, 9: 6, 10: 4, 11: 4, 12: 6, 13: 3, 14: 5, 15: 4, 16: 3, 17: 6, 18: 4, 19: 6, 20: 5, 21: 3, 22: 4, 23: 3, 24: 3} bad 0 (162s)
R7 done 10.6 min
R8 selfplay: 96 tasks solved 72 (L1 62 L2 8 L3 2) unsolved 24 found-size mean 4.4 max 12 n>=6 18 n>=10 5 | gen-size of tasks mean 5.1 max 12 solved-gen mean 5.1 | evals 83.1M judge_bad 0 {'pc': 0.34375, 'k': -5.958333333333333, 'loc': 4.652777777777778, 'pilot': [51, 17, 28]} (327s)
R8 train: pool rows 67627 (weight sum 148572) loss 0.517 (5s)
R8 TEST learned: 96/240 f50 8 bands 5-8 26 9-12 20 13-16 18 17-20 22 21-24 10 found>=4 41 >=6 24 >=8 12 >=10 5 dagmean 3.8 max 11 per {5: 9, 6: 5, 7: 7, 8: 5, 9: 6, 10: 4, 11: 3, 12: 7, 13: 4, 14: 4, 15: 4, 16: 6, 17: 7, 18: 4, 19: 6, 20: 5, 21: 1, 22: 4, 23: 3, 24: 2} bad 0 (154s)
R8 TEST shuffled: 54/240 f50 0 bands 5-8 12 9-12 15 13-16 7 17-20 16 21-24 4 found>=4 3 >=6 0 >=8 0 >=10 0 dagmean 1.9 max 4 per {5: 4, 6: 3, 7: 1, 8: 4, 9: 5, 10: 2, 11: 2, 12: 6, 13: 3, 14: 1, 15: 2, 16: 1, 17: 4, 18: 3, 19: 4, 20: 5, 21: 0, 22: 2, 23: 2, 24: 0} bad 0 (176s)
R8 TEST frozen: 55/240 f50 0 bands 5-8 15 9-12 13 13-16 9 17-20 14 21-24 4 found>=4 1 >=6 0 >=8 0 >=10 0 dagmean 1.8 max 4 per {5: 5, 6: 4, 7: 2, 8: 4, 9: 4, 10: 2, 11: 2, 12: 5, 13: 3, 14: 2, 15: 3, 16: 1, 17: 4, 18: 1, 19: 4, 20: 5, 21: 0, 22: 2, 23: 2, 24: 0} bad 0 (184s)
R8 done 14.2 min
R9 selfplay: 96 tasks solved 69 (L1 52 L2 17 L3 0) unsolved 27 found-size mean 4.6 max 11 n>=6 19 n>=10 4 | gen-size of tasks mean 6.0 max 12 solved-gen mean 5.7 | evals 123.0M judge_bad 0 {'pc': 0.3263888888888889, 'k': -6.083333333333332, 'loc': 10.666666666666666, 'pilot': [55, 13, 28]} (440s)
R9 train: pool rows 79978 (weight sum 176156) loss 0.563 (6s)
R9 TEST learned: 98/240 f50 8 bands 5-8 26 9-12 22 13-16 17 17-20 19 21-24 14 found>=4 45 >=6 27 >=8 15 >=10 8 dagmean 4.1 max 13 per {5: 8, 6: 5, 7: 8, 8: 5, 9: 6, 10: 5, 11: 4, 12: 7, 13: 3, 14: 5, 15: 4, 16: 5, 17: 5, 18: 4, 19: 5, 20: 5, 21: 3, 22: 4, 23: 4, 24: 3} bad 0 (146s)
R9 done 9.9 min
R10 selfplay: 96 tasks solved 69 (L1 55 L2 14 L3 0) unsolved 27 found-size mean 5.1 max 17 n>=6 23 n>=10 6 | gen-size of tasks mean 5.3 max 11 solved-gen mean 5.1 | evals 125.1M judge_bad 0 {'pc': 0.3194444444444444, 'k': -6.555555555555554, 'loc': 9.666666666666666, 'pilot': [51, 17, 28]} (451s)
R10 train: pool rows 93751 (weight sum 205454) loss 0.711 (8s)
R10 TEST learned: 96/240 f50 8 bands 5-8 27 9-12 22 13-16 15 17-20 21 21-24 11 found>=4 42 >=6 26 >=8 18 >=10 14 dagmean 4.4 max 17 per {5: 8, 6: 6, 7: 7, 8: 6, 9: 6, 10: 5, 11: 4, 12: 7, 13: 3, 14: 4, 15: 4, 16: 4, 17: 6, 18: 4, 19: 6, 20: 5, 21: 2, 22: 5, 23: 2, 24: 2} bad 0 (139s)
R10 done 10.0 min
R11 selfplay: 96 tasks solved 63 (L1 56 L2 7 L3 0) unsolved 33 found-size mean 4.6 max 14 n>=6 18 n>=10 6 | gen-size of tasks mean 5.4 max 10 solved-gen mean 4.9 | evals 112.4M judge_bad 0 {'pc': 0.3888888888888889, 'k': -7.166666666666664, 'loc': 9.333333333333334, 'pilot': [54, 14, 28]} (444s)
R11 train: pool rows 105455 (weight sum 226994) loss 0.703 (16s)
R11 TEST learned: 97/240 f50 11 bands 5-8 24 9-12 25 13-16 14 17-20 22 21-24 12 found>=4 47 >=6 30 >=8 18 >=10 8 dagmean 4.4 max 17 per {5: 8, 6: 5, 7: 6, 8: 5, 9: 7, 10: 5, 11: 5, 12: 8, 13: 3, 14: 3, 15: 4, 16: 4, 17: 7, 18: 4, 19: 6, 20: 5, 21: 2, 22: 4, 23: 3, 24: 3} bad 0 (141s)
R11 done 10.0 min
R12 selfplay: 96 tasks solved 58 (L1 44 L2 13 L3 1) unsolved 38 found-size mean 4.9 max 16 n>=6 17 n>=10 6 | gen-size of tasks mean 5.4 max 10 solved-gen mean 5.1 | evals 150.2M judge_bad 0 {'pc': 0.2951388888888889, 'k': -6.388888888888886, 'loc': 9.0, 'pilot': [65, 3, 28]} (458s)
R12 train: pool rows 116369 (weight sum 255304) loss 0.683 (9s)
R12 TEST learned: 90/240 f50 0 bands 5-8 21 9-12 21 13-16 16 17-20 22 21-24 10 found>=4 39 >=6 20 >=8 12 >=10 6 dagmean 4.1 max 21 per {5: 7, 6: 3, 7: 6, 8: 5, 9: 6, 10: 6, 11: 2, 12: 7, 13: 3, 14: 4, 15: 3, 16: 6, 17: 7, 18: 4, 19: 6, 20: 5, 21: 1, 22: 4, 23: 2, 24: 3} bad 0 (135s)
R12 TEST shuffled: 51/240 f50 0 bands 5-8 12 9-12 13 13-16 7 17-20 15 21-24 4 found>=4 0 >=6 0 >=8 0 >=10 0 dagmean 1.8 max 3 per {5: 4, 6: 2, 7: 2, 8: 4, 9: 4, 10: 2, 11: 2, 12: 5, 13: 3, 14: 1, 15: 2, 16: 1, 17: 4, 18: 2, 19: 4, 20: 5, 21: 0, 22: 2, 23: 2, 24: 0} bad 0 (165s)
R12 TEST frozen: 55/240 f50 0 bands 5-8 15 9-12 13 13-16 9 17-20 14 21-24 4 found>=4 1 >=6 0 >=8 0 >=10 0 dagmean 1.8 max 4 per {5: 5, 6: 4, 7: 2, 8: 4, 9: 4, 10: 2, 11: 2, 12: 5, 13: 3, 14: 2, 15: 3, 16: 1, 17: 4, 18: 1, 19: 4, 20: 5, 21: 0, 22: 2, 23: 2, 24: 0} bad 0 (142s)
R12 done 15.2 min

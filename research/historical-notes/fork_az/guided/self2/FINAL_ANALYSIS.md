# SELF2 final analysis (auto: analyze2.py)

## 1. Headline curve: rebuilt T1/T2 (outside knowledge only, C0), seeds 1..3, no ratchet

| round | pieces | T1 mean | T1 sd (seeds) | T1 per seed | T2 mean | T2 per seed |
|---|---|---|---|---|---|---|
| 1 | 1400 | 17.4 | 1.73 | 17.9 15.4 18.8 | 3.3 | 3.8 2.9 3.3 |
| 2 | 2200 | 20.4 | 1.25 | 20.4 19.2 21.7 | 4.3 | 5.8 2.9 4.2 |
| 3 | 3000 | 22.2 | 1.20 | 22.9 20.8 22.9 | 5.4 | 7.1 4.6 4.6 |
| 4 | 3800 | 25.8 | 1.25 | 27.1 24.6 25.8 | 5.7 | 7.1 5.0 5.0 |
| 5 | 4600 | 28.2 | 1.27 | 29.6 27.9 27.1 | 6.2 | 7.5 5.4 5.8 |
| 6 | 5400 | 29.9 | 1.27 | 31.2 28.7 29.6 | 6.7 | 7.9 5.8 6.2 |
| 7 | 6200 | 31.7 | 0.42 | 32.1 31.7 31.2 | 7.8 | 9.2 7.5 6.7 |
| 8 | 7000 | 33.2 | 0.64 | 33.8 33.3 32.5 | 7.8 | 8.8 7.9 6.7 |
| 9 | 7800 | 34.0 | 0.96 | 34.6 34.6 32.9 | 8.2 | 8.3 9.2 7.1 |
| 10 | 8600 | 35.0 | 0.83 | 34.2 35.8 35.0 | 8.6 | 8.3 10.0 7.5 |
| 11 | 9400 | 35.8 | 0.83 | 35.0 36.7 35.8 | 8.5 | 8.8 9.2 7.5 |
| 12 | 10200 | 36.4 | 0.87 | 35.4 36.7 37.1 | 9.3 | 9.2 9.6 9.2 |

## 2. Fits of the seed-mean T1 curve (AICc lower = better; holdout = mean abs error predicting the last 2 rounds from the earlier ones; pred+4 = value 4 rounds further with 95%% range)

### vs round
- linear: {"params": [17.91, 1.732], "rss": 24.587, "aicc": 13.941, "holdout_err": 3.596, "pred_plus4": [43.504, 45.618, 47.778]}
- exponential: {"params": [92028.583, 0.0, -92010.673], "rss": 24.593, "aicc": 17.611, "holdout_err": 3.596, "pred_plus4": [43.505, 45.619, 47.78]}
- saturating: {"params": [41.376, 0.15, 13.035], "rss": 1.623, "aicc": -15.009, "holdout_err": 0.551, "pred_plus4": [37.977, 38.785, 39.468]}
### vs log2(pieces)
- linear: {"params": [-58.773, 7.157], "rss": 5.479, "aicc": -4.074, "holdout_err": 0.144, "pred_plus4": [63.123, 65.158, 66.951]}
- exponential: {"params": [8.295, 0.147, -21.887], "rss": 3.645, "aicc": -5.299, "holdout_err": 1.269, "pred_plus4": [69.9, 84.367, 107.821]}
- saturating: {"params": [66180.856, 0.0, -58.828], "rss": 5.482, "aicc": -0.401, "holdout_err": 0.144, "pred_plus4": [63.102, 65.147, 66.828]}

## 3. Learning speed of the headline curve (T1 points gained per round; per CPU-hour; per 1000 new pieces), mean over seeds

| round | dT1 | dT1 per CPU-hour (eval cost only) | dT1 per 1000 pieces |
|---|---|---|---|
| 2 | +3.06 | +979 | +3.82 |
| 3 | +1.81 | +590 | +2.26 |
| 4 | +3.61 | +1213 | +4.51 |
| 5 | +2.36 | +745 | +2.95 |
| 6 | +1.67 | +547 | +2.08 |
| 7 | +1.81 | +610 | +2.26 |
| 8 | +1.53 | +501 | +1.91 |
| 9 | +0.83 | +274 | +1.04 |
| 10 | +0.97 | +322 | +1.22 |
| 11 | +0.83 | +290 | +1.04 |
| 12 | +0.56 | +188 | +0.69 |

Second derivative (slope of the per-round gain against the round): -0.250 points/round^2, 95% over libraries [-0.376, -0.120]. Negative = learning slows down.
Gain per doubling of memory (T1 points per log2 size): 7.16

Time to level (seed-mean T1): 20%: round 2 (2200 pieces); 25%: round 4 (3800 pieces); 30%: round 7 (6200 pieces); 35%: round 10 (8600 pieces); 40%: not reached

## 4. Self-made macros (F) vs same-size random pieces (CR) vs outside only (C0), final round, per seed (T1 / T2 counts of 240)

| seed | F T1/T2 | CR T1/T2 | C0 T1/T2 | macros | audit pass |
|---|---|---|---|---|---|
| 1 | 85 / 22 | 86 / 22 | 85 / 22 | 12 | 8/12 |
| 2 | 88 / 23 | 88 / 23 | 88 / 23 | 7 | 6/7 |
| 3 | 89 / 22 | 90 / 22 | 89 / 22 | 15 | 14/15 |

## 5. Mechanisms vs comparator, final round (seed 1), paired over libraries, points [95%]

| mechanism | comparator | T1 | T2 | S5 verdict |
|---|---|---|---|---|
| self-made macros (F) | CR | -0.4 [-1.3,+0.0] | +0.0 [+0.0,+0.0] | FAIL |
| M2 frontier order | F | +0.0 [+0.0,+0.0] | +0.0 [+0.0,+0.0] | FAIL |
| M3 compounding macros | F | +0.0 [+0.0,+0.0] | +0.0 [+0.0,+0.0] | FAIL |
| M5 gate fetch | C0 | -11.2 [-16.7,-6.0] | -2.9 [-5.7,-0.4] | FAIL |
| M6 diversity fetch | C0 | -2.5 [-5.9,+1.3] | +0.0 [-1.8,+1.7] | FAIL |
| M1 targeted fetch (v1 run) | C0 | +2.1 [+0.0,+4.8] | +0.0 [-1.7,+1.6] | FAIL |

## 6. What the strict ratchet would have done (v2 run, logged each round): rounds it would roll back
- C0: would roll back rounds [2, 3, 4, 5, 6, 7, 8, 9, 10, 12]
- F: would roll back rounds [2, 3, 4, 5, 6, 7, 8, 9, 10, 12]

## 7. M4 learned picker (trained on self-made arena+dev tasks with ground truth) vs twin+vote vs shuffled-label control; same memory (outside knowledge as C0)

| round | pieces | base T1 | learned T1 | shuffled T1 | base T2 | learned T2 | shuf T2 | oracle T1 | train rows |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 1400 | 17.9 | 17.1 | 17.5 | 3.8 | 3.8 | 2.9 | 20.0 | 2810 |
| 2 | 2200 | 20.4 | 20.4 | 20.4 | 5.8 | 6.2 | 5.8 | 23.8 | 6819 |
| 3 | 3000 | 22.9 | 23.3 | 23.3 | 7.1 | 7.9 | 6.2 | 27.5 | 12435 |
| 4 | 3800 | 27.1 | 27.1 | 25.4 | 7.1 | 7.9 | 7.1 | 32.1 | 16801 |
| 5 | 4600 | 29.6 | 29.2 | 29.2 | 7.5 | 7.5 | 7.1 | 35.8 | 21415 |
| 6 | 5400 | 31.2 | 30.8 | 31.2 | 7.9 | 7.9 | 7.9 | 37.1 | 25056 |
| 7 | 6200 | 32.1 | 32.9 | 30.8 | 9.2 | 8.8 | 8.3 | 38.8 | 28012 |
| 8 | 7000 | 33.8 | 33.8 | 31.2 | 8.8 | 8.8 | 9.6 | 40.4 | 29978 |
| 9 | 7800 | 34.6 | 34.6 | 33.8 | 8.3 | 8.8 | 8.3 | 41.7 | 31308 |
| 10 | 8600 | 34.2 | 34.2 | 32.9 | 8.3 | 8.3 | 6.7 | 42.1 | 31558 |
| 11 | 9400 | 35.0 | 34.2 | 34.2 | 8.8 | 8.8 | 7.1 | 42.9 | 32307 |
| 12 | 10200 | 35.4 | 36.7 | 35.4 | 9.2 | 9.2 | 8.8 | 43.3 | 32161 |
- round 12 T1: learned - base = +1.2 [-2.5,+5.1]; learned - shuffled = +1.2 [-1.7,+3.9]
- round 12 T2: learned - base = +0.0 [-2.5,+2.1]; learned - shuffled = +0.4 [-1.3,+2.6]
- final coefficients (standardised features: logLEN, length rank, consensus, log cluster, log K, cluster/K, is_old, best/20): [-0.28, 0.24, 1.17, -0.63, 0.27, 0.43, 0.78, 0.04]
- mean (learned - base) T1 over the last 4 rounds: +0.10 points

thr0 (E, wrong<=5% at noise 10%) = 0.532

| arm | rep-mean rounds out of band (2..12) | success pooled | wrong pooled | audited per wish | worst window |
|---|---|---|---|---|---|
| fixed | 0.00 of 11 (min 0, max 0) | 20.64% | 4.55% | 0.000 | 1.35 pts |
| ctrl | 0.50 of 11 (min 0, max 7) | 19.90% | 4.95% | 0.217 | 1.21 pts |
| rr | 6.00 of 11 (min 6, max 6) | 16.06% | 4.91% | 0.070 | 3.65 pts |

Windowed wrong (rounds t-1,t pooled, 2 seeds, mean over audit-sampling repeats), % ; band 3.5-6.5; round 6 = first noise-20% round
| round | fixed | ctrl | rr |
|---|---|---|---|
| 1 | 4.0 | 4.3 | 5.8 |
| 2 | 3.9 | 4.6 | 6.6 OUT |
| 3 | 3.6 | 5.0 | 6.1 |
| 4 | 4.0 | 5.7 | 6.1 |
| 5 | 4.6 | 5.7 | 7.7 OUT |
| 6 | 4.6 | 4.9 | 6.0 |
| 7 | 4.0 | 4.8 | 4.3 |
| 8 | 4.3 | 5.0 | 7.0 OUT |
| 9 | 5.3 | 5.1 | 5.5 |
| 10 | 5.2 | 5.0 | 1.4 OUT |
| 11 | 5.2 | 4.7 | 1.7 OUT |
| 12 | 5.4 | 4.6 | 2.4 OUT |

Success per round (%, pooled seeds, mean over repeats)
| round | fixed | ctrl | rr |
|---|---|---|---|
| 1 | 12.3 | 12.9 | 14.6 |
| 2 | 17.3 | 17.9 | 19.0 |
| 3 | 19.8 | 21.7 | 21.0 |
| 4 | 21.0 | 22.6 | 23.5 |
| 5 | 22.3 | 22.7 | 26.3 |
| 6 | 17.9 | 15.6 | 15.8 |
| 7 | 20.2 | 21.7 | 18.5 |
| 8 | 21.7 | 19.1 | 24.0 |
| 9 | 22.5 | 19.3 | 6.9 |
| 10 | 22.7 | 22.3 | 2.3 |
| 11 | 24.4 | 21.0 | 11.5 |
| 12 | 25.6 | 21.8 | 9.4 |

ctrl seed 0 modes per round (chunks of 40; T=TASK A=AUDIT) and threshold start->end
  r 1 TAATTT  thr 0.53 -> 0.46  audited 22
  r 2 AATTAA  thr 0.43 -> 0.41  audited 47
  r 3 ATAATT  thr 0.39 -> 0.37  audited 36
  r 4 AAAAAA  thr 0.33 -> 0.49  audited 77
  r 5 TAAAAA  thr 0.48 -> 0.46  audited 66
  r 6 TAAAAA  thr 0.47 -> 0.57  audited 55  SLEEP-flag
  r 7 TAAATT  thr 0.56 -> 0.48  audited 41  SLEEP-flag
  r 8 TAAAAA  thr 0.47 -> 0.59  audited 58  SLEEP-flag
  r 9 TAAAAT  thr 0.58 -> 0.48  audited 60
  r10 TAAAAA  thr 0.48 -> 0.42  audited 76
  r11 AAAAAA  thr 0.48 -> 0.68  audited 66  SLEEP-flag
  r12 AAAAAA  thr 0.67 -> 0.53  audited 63  SLEEP-flag

ctrl seed 1 modes per round (chunks of 40; T=TASK A=AUDIT) and threshold start->end
  r 1 TAAAAA  thr 0.53 -> 0.51  audited 36
  r 2 AAAAAA  thr 0.48 -> 0.43  audited 55
  r 3 AAATTA  thr 0.39 -> 0.30  audited 50
  r 4 AAAAAA  thr 0.26 -> 0.58  audited 76
  r 5 TTTAAA  thr 0.56 -> 0.50  audited 39
  r 6 TAAAAT  thr 0.51 -> 0.63  audited 29  SLEEP-flag
  r 7 AAAAAA  thr 0.59 -> 0.39  audited 63  SLEEP-flag
  r 8 AAAAAA  thr 0.41 -> 0.61  audited 61
  r 9 ATAAAA  thr 0.61 -> 0.53  audited 51
  r10 AATAAA  thr 0.55 -> 0.43  audited 65  SLEEP-flag
  r11 AAAATT  thr 0.48 -> 0.60  audited 46
  r12 AATTAA  thr 0.56 -> 0.46  audited 55
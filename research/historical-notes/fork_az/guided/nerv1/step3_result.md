thr0 (E, wrong<=5% at noise 10%) = 0.532

| arm | rep-mean rounds out of band (2..12) | success pooled | wrong pooled | audited per wish | worst window |
|---|---|---|---|---|---|
| fixed | 0.00 of 11 (min 0, max 0) | 20.64% | 4.55% | 0.000 | 1.35 pts |
| ctrl | 0.25 of 11 (min 0, max 2) | 20.17% | 5.02% | 0.220 | 1.17 pts |
| rr | 7.00 of 11 (min 7, max 7) | 20.50% | 5.54% | 0.086 | 2.60 pts |

Windowed wrong (rounds t-1,t pooled, 2 seeds, mean over audit-sampling repeats), % ; band 3.5-6.5; round 6 = first noise-20% round
| round | fixed | ctrl | rr |
|---|---|---|---|
| 1 | 4.0 | 4.3 | 5.0 |
| 2 | 3.9 | 4.6 | 5.2 |
| 3 | 3.6 | 5.0 | 5.2 |
| 4 | 4.0 | 5.7 | 6.6 OUT |
| 5 | 4.6 | 5.8 | 7.6 OUT |
| 6 | 4.6 | 4.9 | 6.9 OUT |
| 7 | 4.0 | 4.8 | 6.1 |
| 8 | 4.3 | 5.2 | 7.2 OUT |
| 9 | 5.3 | 5.3 | 6.6 OUT |
| 10 | 5.2 | 5.2 | 3.4 OUT |
| 11 | 5.2 | 4.9 | 3.2 OUT |
| 12 | 5.4 | 4.6 | 4.0 |

Success per round (%, pooled seeds, mean over repeats)
| round | fixed | ctrl | rr |
|---|---|---|---|
| 1 | 12.3 | 12.9 | 13.5 |
| 2 | 17.3 | 17.9 | 18.8 |
| 3 | 19.8 | 21.7 | 22.1 |
| 4 | 21.0 | 22.7 | 24.2 |
| 5 | 22.3 | 22.7 | 25.8 |
| 6 | 17.9 | 15.7 | 21.9 |
| 7 | 20.2 | 22.3 | 24.2 |
| 8 | 21.7 | 19.7 | 24.8 |
| 9 | 22.5 | 19.9 | 19.0 |
| 10 | 22.7 | 23.0 | 14.6 |
| 11 | 24.4 | 21.4 | 19.6 |
| 12 | 25.6 | 22.0 | 17.7 |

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
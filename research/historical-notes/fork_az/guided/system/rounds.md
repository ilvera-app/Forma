# SYS1 rounds (learning loop)
Round = outside ingestion of more pieces + experience wishes (self-play on own memory, 10% wrong, 10% dont-know) + retrain commit model and vocabulary + frozen T1/T2 test + ratchet. Noise 10%/dk 10%, 2 seeds.
Ratchet rule (PROPOSAL, owner decides): keep a round if paired lower bound of the change on T1+T2 > -1.0 point and the regression set loses <= 3 targets.
Composite (my definition) = mean of [T1/45.8, T2/14.6, 1-wrong_T1, 1-questions/25, audit share].

| round | memory | new pieces (outside) | T1 % | T2 % | wrong T1 % | questions | aid index | self-made entries | audit share | composite | learning gain same memory T1+T2 | ratchet delta [95%] | lost | kept | CPU min | speed (composite per CPU-h) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 2000 | 2000 | 1.7 | 0.0 | 4.2 | 2.1 | 0.8032 | 490 | 0.81 | 0.545 | - | - | - | True | 2.3 | - |
| 1 | 3500 | 1500 | 6.9 | 0.2 | 2.7 | 2.1 | 0.9288 | 115 | 0.81 | 0.572 | +1.6 [+0.3,+3.0] | +2.7 [+1.3,+4.3] | 1 | True | 2.7 | 0.599 |
| 2 | 5500 | 2000 | 2.9 | 0.8 | 1.0 | 2.1 | 0.9648 | 73 | 0.80 | 0.566 | -1.4 [-2.4,-0.4] | -1.7 [-3.3,+0.0] | 16 | False | 3.5 | -0.098 |
| 3 | 8500 | 5000 | 6.9 | 0.8 | 1.9 | 2.3 | 0.9733 | 137 | 0.81 | 0.580 | -1.1 [-3.0,+0.5] | +0.3 [-1.2,+1.9] | 11 | False | 3.4 | 0.254 |
| 4 | 12395 | 8895 | 15.4 | 1.9 | 2.3 | 2.7 | 0.9822 | 161 | 0.80 | 0.627 | +2.5 [-0.4,+5.6] | +5.1 [+2.5,+7.8] | 5 | False | 3.6 | 0.786 |

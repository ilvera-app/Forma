
## sort
| version | seeds correct | correct@try (s) | final worst-case cost | exp 32->128 | archive (different correct cost profiles) | tries/s |
|---|---|---|---|---|---|---|
| v6f | 5/5 | 12 (1s), 783 (7s), 35 (1s), 18 (4s), 10 (1s) | 10380, 105749, 10344, 9819, 53633 | 1.22, 2.03, 1.23, 1.23, 2.00 | 7, 1, 6, 6, 2 | 65 |
| v7f | 5/5 | 12 (1s), 783 (7s), 35 (1s), 18 (4s), 10 (1s) | 8486, 9216, 9541, 8112, 9776 | 1.25, 1.39, 1.18, 1.26, 1.25 | 4, 2, 3, 3, 2 | 90 |

## sort_small
| version | seeds correct | correct@try (s) | final worst-case cost | exp 32->128 | archive (different correct cost profiles) | tries/s |
|---|---|---|---|---|---|---|
| v6f | 5/5 | 12 (1s), 329 (4s), 35 (1s), 8 (1s), 10 (1s) | 4296, 4505, 4174, 4671, 36323 | 0.76, 0.96, 0.76, 0.97, 1.93 | 4, 4, 3, 4, 2 | 66 |
| v7f | 5/5 | 12 (1s), 329 (4s), 35 (1s), 8 (1s), 10 (1s) | 4325, 4177, 4127, 4149, 4387 | 0.79, 0.97, 0.81, 0.80, 0.85 | 3, 2, 4, 3, 6 | 72 |

## sort_nearly
| version | seeds correct | correct@try (s) | final worst-case cost | exp 32->128 | archive (different correct cost profiles) | tries/s |
|---|---|---|---|---|---|---|
| v6f | 5/5 | 12 (1s), 783 (8s), 35 (1s), 18 (5s), 10 (1s) | 8028, 43016, 21941, 6565, 22148 | 1.19, 1.99, 1.93, 1.26, 1.99 | 4, 2, 2, 3, 2 | 67 |
| v7f | 5/5 | 12 (1s), 783 (8s), 35 (1s), 18 (5s), 10 (1s) | 6603, 6630, 7023, 6565, 7364 | 1.22, 1.24, 1.24, 1.26, 1.22 | 4, 2, 2, 3, 2 | 59 |

## ksmall
| version | seeds correct | correct@try (s) | final worst-case cost | exp 32->128 | archive (different correct cost profiles) | tries/s |
|---|---|---|---|---|---|---|
| v6f | 5/5 | 11 (1s), 11 (0s), 58 (1s), 22 (1s), 87 (1s) | 25897, 24482, 24748, 27204, 27184 | 1.74, 1.81, 1.78, 1.82, 1.82 | 4, 2, 2, 2, 2 | 39 |
| v7f | 5/5 | 11 (0s), 11 (0s), 58 (1s), 22 (1s), 87 (1s) | 24293, 24261, 24748, 24485, 24742 | 1.81, 1.82, 1.78, 1.81, 1.79 | 4, 3, 2, 3, 2 | 44 |

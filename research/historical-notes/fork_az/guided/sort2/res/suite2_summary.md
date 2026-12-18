
## dedup
| version | seeds correct | correct@try (s) | final worst-case cost | exp 32->128 | archive (different correct cost profiles) | tries/s |
|---|---|---|---|---|---|---|
| v0f | 0/3 | -, -, - | NOT, NOT, NOT | -, -, - | 0, 0, 0 | 642 |
| v1f | 1/3 | -, -, 1 (0s) | NOT, NOT, 22636 | -, -, 1.92 | 0, 0, 6 | 610 |
| v2f | 1/3 | -, -, 1 (0s) | NOT, NOT, 22636 | -, -, 1.92 | 0, 0, 6 | 619 |

## median
| version | seeds correct | correct@try (s) | final worst-case cost | exp 32->128 | archive (different correct cost profiles) | tries/s |
|---|---|---|---|---|---|---|
| v0f | 3/3 | 213 (3s), 937 (27s), 18 (1s) | 65815, 95871, 50281 | 2.21, 2.01, 1.93 | 3, 5, 4 | 19 |
| v1f | 2/3 | 217 (3s), 0 (1s), - | 87384, 82496, NOT | 1.97, 2.38, - | 3, 2, 0 | 21 |
| v2f | 2/3 | 217 (3s), 0 (1s), - | 87387, 87605, NOT | 1.97, 1.97, - | 2, 1, 0 | 45 |

## ksmall
| version | seeds correct | correct@try (s) | final worst-case cost | exp 32->128 | archive (different correct cost profiles) | tries/s |
|---|---|---|---|---|---|---|
| v0f | 3/3 | 59 (1s), 157 (1s), 31 (1s) | 28549, 4345, 28547 | 1.89, 1.02, 1.90 | 1, 4, 2 | 38 |
| v1f | 3/3 | 11 (0s), 11 (0s), 58 (1s) | 28325, 28472, 28771 | 1.90, 1.90, 1.89 | 2, 3, 1 | 40 |
| v2f | 3/3 | 11 (0s), 11 (0s), 58 (1s) | 26765, 26204, 26708 | 1.84, 1.87, 1.83 | 2, 4, 3 | 22 |


## sort_small
| version | seeds correct | correct@try (s) | final worst-case cost | exp 32->128 | archive (different correct cost profiles) | tries/s |
|---|---|---|---|---|---|---|
| v0f | 3/3 | 145 (1s), 110 (1s), 443 (4s) | 57869, 36557, 36176 | 1.99, 1.93, 2.00 | 3, 1, 4 | 43 |
| v1f | 3/3 | 12 (1s), 355 (3s), 35 (1s) | 37037, 36557, 36188 | 1.95, 1.93, 2.00 | 3, 1, 2 | 46 |
| v2f | 3/3 | 12 (1s), 355 (3s), 35 (1s) | 3045, 3154, 3010 | 0.80, 0.84, 0.73 | 5, 2, 6 | 40 |

## sort_nearly
| version | seeds correct | correct@try (s) | final worst-case cost | exp 32->128 | archive (different correct cost profiles) | tries/s |
|---|---|---|---|---|---|---|
| v0f | 3/3 | 145 (2s), 162 (2s), 443 (4s) | 42893, 22190, 21929 | 1.99, 1.93, 1.93 | 3, 1, 4 | 51 |
| v1f | 3/3 | 12 (1s), 84 (1s), 35 (1s) | 42893, 22190, 21929 | 1.99, 1.93, 1.93 | 3, 1, 4 | 66 |
| v2f | 3/3 | 12 (1s), 84 (1s), 35 (1s) | 6303, 4992, 4836 | 1.16, 1.22, 1.24 | 4, 3, 3 | 38 |

## ksmall
| version | seeds correct | correct@try (s) | final worst-case cost | exp 32->128 | archive (different correct cost profiles) | tries/s |
|---|---|---|---|---|---|---|
| v0f | 3/3 | 59 (1s), 157 (1s), 31 (1s) | 28549, 4345, 28547 | 1.89, 1.02, 1.90 | 1, 4, 2 | 27 |
| v1f | 3/3 | 11 (1s), 11 (1s), 58 (1s) | 28325, 28472, 28771 | 1.90, 1.90, 1.89 | 2, 3, 1 | 29 |
| v2f | 3/3 | 11 (1s), 11 (1s), 58 (1s) | 26765, 26204, 26708 | 1.84, 1.87, 1.83 | 2, 4, 3 | 17 |

## median
| version | seeds correct | correct@try (s) | final worst-case cost | exp 32->128 | archive (different correct cost profiles) | tries/s |
|---|---|---|---|---|---|---|
| v0f | 1/3 | -, -, 18 (1s) | NOT, NOT, 50281 | -, -, 1.93 | 0, 0, 4 | 94 |
| v1f | 1/3 | -, 0 (1s), - | NOT, 82496, NOT | -, 2.38, - | 0, 2, 0 | 86 |
| v2f | 1/3 | -, 0 (1s), - | NOT, 87605, NOT | -, 1.97, - | 0, 1, 0 | 85 |

## search
| version | seeds correct | correct@try (s) | final worst-case cost | exp 32->128 | archive (different correct cost profiles) | tries/s |
|---|---|---|---|---|---|---|
| v0f | 3/3 | 9 (0s), 72 (0s), 127 (0s) | 472, 687, 472 | 0.94, 0.97, 0.94 | 2, 1, 5 | 244 |
| v1f | 3/3 | 347 (1s), 2 (0s), 51 (0s) | 469, 469, 463 | 0.94, 0.94, 0.96 | 6, 3, 5 | 263 |
| v2f | 3/3 | 347 (1s), 2 (0s), 51 (0s) | 687, 472, 687 | 0.97, 0.94, 0.97 | 1, 3, 1 | 252 |

## dedup
| version | seeds correct | correct@try (s) | final worst-case cost | exp 32->128 | archive (different correct cost profiles) | tries/s |
|---|---|---|---|---|---|---|
| v0f | 0/3 | -, -, - | NOT, NOT, NOT | -, -, - | 0, 0, 0 | 881 |
| v1f | 1/3 | -, -, 1 (1s) | NOT, NOT, 22636 | -, -, 1.92 | 0, 0, 6 | 846 |
| v2f | 1/3 | -, -, 1 (1s) | NOT, NOT, 22636 | -, -, 1.92 | 0, 0, 6 | 849 |


## sort v0  (5 seeds, budget 1000 iters)
| iter | seeds correct | median tests passed | median cost (steps n=32+64+128, correct only) | median growth exp (32->128) |
|---|---|---|---|---|
| 10 | 0/5 | 0.36 | - | - |
| 50 | 1/5 | 0.36 | 117019 | 2.02 |
| 100 | 1/5 | 0.38 | 117019 | 2.02 |
| 200 | 3/5 | 1.00 | 74886 | 2.01 |
| 400 | 4/5 | 1.00 | 74904 | 2.01 |
| 700 | 5/5 | 1.00 | 74438 | 2.01 |
| 1000 | 5/5 | 1.00 | 74438 | 2.01 |
| seed | correct@iter | sub-quadratic@iter (exp<1.5) | final cost | final exp | wall s | exact checks |
|---|---|---|---|---|---|---|
| 0 | 145 | - | 74438 | 2.019 | 67 | 98 |
| 1 | 162 | - | 53633 | 2.002 | 48 | 91 |
| 2 | 443 | - | 53630 | 2.004 | 42 | 74 |
| 3 | 329 | - | 74898 | 2.006 | 60 | 80 |
| 4 | 21 | - | 74459 | 2.016 | 111 | 120 |

## sort v1  (5 seeds, budget 1000 iters)
| iter | seeds correct | median tests passed | median cost (steps n=32+64+128, correct only) | median growth exp (32->128) |
|---|---|---|---|---|
| 10 | 0/5 | 0.35 | - | - |
| 50 | 4/5 | 1.00 | 85768 | 2.00 |
| 100 | 5/5 | 1.00 | 54090 | 2.00 |
| 200 | 5/5 | 1.00 | 54081 | 2.00 |
| 400 | 5/5 | 1.00 | 53633 | 2.00 |
| 700 | 5/5 | 1.00 | 53633 | 2.00 |
| 1000 | 5/5 | 1.00 | 53633 | 2.00 |
| seed | correct@iter | sub-quadratic@iter (exp<1.5) | final cost | final exp | wall s | exact checks |
|---|---|---|---|---|---|---|
| 0 | 12 | - | 53606 | 2.005 | 70 | 109 |
| 1 | 84 | - | 53633 | 2.002 | 55 | 93 |
| 2 | 35 | - | 53642 | 2.003 | 47 | 76 |
| 3 | 8 | - | 74886 | 2.007 | 80 | 90 |
| 4 | 10 | - | 53633 | 2.001 | 59 | 105 |

## sort v2  (5 seeds, budget 1000 iters)
| iter | seeds correct | median tests passed | median cost (steps n=32+64+128, correct only) | median growth exp (32->128) |
|---|---|---|---|---|
| 10 | 0/5 | 0.35 | - | - |
| 50 | 4/5 | 1.00 | 44766 | 1.82 |
| 100 | 5/5 | 1.00 | 44125 | 1.82 |
| 200 | 5/5 | 1.00 | 8565 | 1.17 |
| 400 | 5/5 | 1.00 | 8423 | 1.15 |
| 700 | 5/5 | 1.00 | 8374 | 1.15 |
| 1000 | 5/5 | 1.00 | 7663 | 1.15 |
| seed | correct@iter | sub-quadratic@iter (exp<1.5) | final cost | final exp | wall s | exact checks |
|---|---|---|---|---|---|---|
| 0 | 12 | 28 | 7557 | 1.153 | 59 | 178 |
| 1 | 84 | 183 | 9213 | 1.183 | 93 | 319 |
| 2 | 35 | 141 | 8374 | 1.134 | 70 | 227 |
| 3 | 8 | 92 | 7376 | 1.171 | 67 | 215 |
| 4 | 10 | 65 | 7663 | 1.101 | 64 | 193 |

## sort v3  (5 seeds, budget 1008 iters)
| iter | seeds correct | median tests passed | median cost (steps n=32+64+128, correct only) | median growth exp (32->128) |
|---|---|---|---|---|
| 10 | 0/5 | 0.35 | - | - |
| 50 | 2/5 | 0.37 | 53848 | 2.00 |
| 100 | 3/5 | 1.00 | 45872 | 1.79 |
| 200 | 4/5 | 1.00 | 46051 | 1.90 |
| 400 | 4/5 | 1.00 | 16674 | 1.46 |
| 700 | 4/5 | 1.00 | 7325 | 1.21 |
| 1000 | 4/5 | 1.00 | 7148 | 1.24 |
| seed | correct@iter | sub-quadratic@iter (exp<1.5) | final cost | final exp | wall s | exact checks |
|---|---|---|---|---|---|---|
| 0 | 29 | 55 | 7141 | 1.167 | 52 | 153 |
| 1 | - | - | NOT correct | None | 27 | 0 |
| 2 | 40 | - | 20524 | 1.738 | 90 | 244 |
| 3 | 160 | 421 | 6277 | 1.21 | 66 | 191 |
| 4 | 69 | 343 | 7156 | 1.269 | 69 | 174 |

## sort v3w  (5 seeds, budget 1001 iters)
| iter | seeds correct | median tests passed | median cost (steps n=32+64+128, correct only) | median growth exp (32->128) |
|---|---|---|---|---|
| 10 | 0/5 | 0.35 | - | - |
| 50 | 0/5 | 0.35 | - | - |
| 100 | 3/5 | 1.00 | 45720 | 1.86 |
| 200 | 4/5 | 1.00 | 10034 | 1.17 |
| 400 | 4/5 | 1.00 | 7844 | 1.18 |
| 700 | 4/5 | 1.00 | 7074 | 1.19 |
| 1000 | 4/5 | 1.00 | 6950 | 1.20 |
| seed | correct@iter | sub-quadratic@iter (exp<1.5) | final cost | final exp | wall s | exact checks |
|---|---|---|---|---|---|---|
| 0 | 55 | 76 | 6497 | 1.188 | 48 | 155 |
| 1 | - | - | NOT correct | None | 49 | 0 |
| 2 | 100 | 202 | 7662 | 1.193 | 51 | 173 |
| 3 | 80 | 107 | 6959 | 1.197 | 102 | 308 |
| 4 | 50 | 119 | 6941 | 1.269 | 74 | 207 |

## sort v4  (5 seeds, budget 1001 iters)
| iter | seeds correct | median tests passed | median cost (steps n=32+64+128, correct only) | median growth exp (32->128) |
|---|---|---|---|---|
| 10 | 0/5 | 0.35 | - | - |
| 50 | 2/5 | 0.37 | 53848 | 2.00 |
| 100 | 3/5 | 1.00 | 53600 | 1.99 |
| 200 | 4/5 | 1.00 | 26654 | 1.50 |
| 400 | 4/5 | 1.00 | 8284 | 1.19 |
| 700 | 4/5 | 1.00 | 8004 | 1.18 |
| 1000 | 4/5 | 1.00 | 8004 | 1.19 |
| seed | correct@iter | sub-quadratic@iter (exp<1.5) | final cost | final exp | wall s | exact checks |
|---|---|---|---|---|---|---|
| 0 | 29 | 308 | 7914 | 1.177 | 53 | 150 |
| 1 | - | - | NOT correct | None | 24 | 0 |
| 2 | 40 | 104 | 8363 | 1.208 | 45 | 139 |
| 3 | 160 | 238 | 7075 | 1.19 | 72 | 226 |
| 4 | 69 | 157 | 8094 | 1.182 | 73 | 215 |

## sort v4w  (5 seeds, budget 1005 iters)
| iter | seeds correct | median tests passed | median cost (steps n=32+64+128, correct only) | median growth exp (32->128) |
|---|---|---|---|---|
| 10 | 0/5 | 0.35 | - | - |
| 50 | 0/5 | 0.35 | - | - |
| 100 | 3/5 | 1.00 | 44193 | 1.90 |
| 200 | 4/5 | 1.00 | 7662 | 1.17 |
| 400 | 4/5 | 1.00 | 7404 | 1.16 |
| 700 | 4/5 | 1.00 | 7376 | 1.16 |
| 1000 | 4/5 | 1.00 | 7376 | 1.16 |
| seed | correct@iter | sub-quadratic@iter (exp<1.5) | final cost | final exp | wall s | exact checks |
|---|---|---|---|---|---|---|
| 0 | 55 | 93 | 8084 | 1.156 | 72 | 230 |
| 1 | - | - | NOT correct | None | 50 | 0 |
| 2 | 100 | 177 | 7419 | 1.171 | 53 | 179 |
| 3 | 80 | 92 | 7228 | 1.171 | 71 | 213 |
| 4 | 50 | 73 | 7333 | 1.115 | 57 | 179 |

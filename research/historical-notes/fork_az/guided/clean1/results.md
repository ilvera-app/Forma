# CLEAN1 raw tables

## T1 rebuilt % (mean over draws; "all" = whole allowed pool)


### picker: find

| variant | pool | 600 | 1.2k | 2.4k | 5k | 10k | all | oracle@all | slope/doubling (1.2k..all) [95%] |
|---|---|---|---|---|---|---|---|---|---|
| a_wide | 12651 | 10.3 | 14.2 | 19.0 | 26.7 | 32.2 | 33.8 | 45.8 | 5.9 [4.3, 7.6] |
| b_K | 11945 | 9.4 | 14.5 | 19.5 | 26.4 | 30.9 | 33.3 | 45.8 | 5.6 [3.8, 7.5] |
| b_D | 10780 | 8.5 | 10.8 | 16.6 | 21.7 | 27.0 | 27.1 | 38.3 | 5.2 [3.6, 6.7] |
| c_K | 5215 | 13.8 | 17.8 | 24.1 | 29.3 | - | 29.6 | 37.5 | 5.5 [3.6, 7.4] |
| c_D | 4051 | 11.9 | 15.7 | 19.6 | - | - | 22.9 | 28.7 | 4.1 [2.2, 5.9] |
| d_K | 4210 | 9.8 | 12.4 | 16.8 | - | - | 20.4 | 28.7 | 4.4 [2.4, 6.3] |
| d_D | 3382 | 11.2 | 13.9 | 18.2 | - | - | 20.0 | 26.2 | 4.1 [2.4, 5.8] |
| control: random a_wide of size 11945 (= b_K) | 11945 | - | - | - | - | - | 33.2 | 45.2 | - |
| control: random a_wide of size 10780 (= b_D) | 10780 | - | - | - | - | - | 32.1 | 44.0 | - |
| control: random a_wide of size 5215 (= c_K) | 5215 | - | - | - | - | - | 27.3 | 36.0 | - |
| control: random a_wide of size 4051 (= c_D) | 4051 | - | - | - | - | - | 23.4 | 31.6 | - |
| control: random a_wide of size 4210 (= d_K) | 4210 | - | - | - | - | - | 25.1 | 33.3 | - |
| control: random a_wide of size 3382 (= d_D) | 3382 | - | - | - | - | - | 22.2 | 29.9 | - |

### picker: vote

| variant | pool | 600 | 1.2k | 2.4k | 5k | 10k | all | oracle@all | slope/doubling (1.2k..all) [95%] |
|---|---|---|---|---|---|---|---|---|---|
| a_wide | 12651 | 9.2 | 14.2 | 21.2 | 27.8 | 33.2 | 34.4 | 45.8 | 6.0 [4.3, 7.7] |
| b_K | 11945 | 8.4 | 13.0 | 20.0 | 27.0 | 32.3 | 34.2 | 45.8 | 6.3 [4.6, 7.9] |
| b_D | 10780 | 8.0 | 12.0 | 17.3 | 22.7 | 27.8 | 28.3 | 38.3 | 5.2 [3.8, 6.7] |
| c_K | 5215 | 13.8 | 18.7 | 24.7 | 31.5 | - | 31.9 | 37.5 | 6.2 [4.2, 8.1] |
| c_D | 4051 | 10.9 | 15.9 | 20.8 | - | - | 24.2 | 28.7 | 4.7 [3.0, 6.4] |
| d_K | 4210 | 10.8 | 14.0 | 18.8 | - | - | 22.7 | 28.7 | 4.8 [3.2, 6.4] |
| d_D | 3382 | 10.9 | 15.1 | 18.5 | - | - | 21.9 | 26.2 | 4.4 [2.8, 5.8] |
| control: random a_wide of size 11945 (= b_K) | 11945 | - | - | - | - | - | 34.2 | 45.4 | - |
| control: random a_wide of size 10780 (= b_D) | 10780 | - | - | - | - | - | 33.7 | 44.4 | - |
| control: random a_wide of size 5215 (= c_K) | 5215 | - | - | - | - | - | 28.2 | 35.1 | - |
| control: random a_wide of size 4051 (= c_D) | 4051 | - | - | - | - | - | 25.6 | 31.5 | - |
| control: random a_wide of size 4210 (= d_K) | 4210 | - | - | - | - | - | 26.2 | 32.7 | - |
| control: random a_wide of size 3382 (= d_D) | 3382 | - | - | - | - | - | 24.9 | 31.0 | - |

### picker: twin+vote

| variant | pool | 600 | 1.2k | 2.4k | 5k | 10k | all | oracle@all | slope/doubling (1.2k..all) [95%] |
|---|---|---|---|---|---|---|---|---|---|
| a_wide | 12651 | 10.6 | 15.2 | 22.7 | 29.5 | 37.3 | 38.5 | 45.8 | 7.0 [5.3, 8.6] |
| b_K | 11945 | 9.8 | 14.4 | 23.1 | 28.8 | 36.6 | 38.8 | 45.8 | 7.1 [5.4, 8.9] |
| b_D | 10780 | 8.4 | 13.1 | 17.8 | 25.4 | 30.7 | 32.1 | 38.3 | 6.0 [4.6, 7.4] |
| c_K | 5215 | 13.9 | 19.8 | 25.2 | 33.3 | - | 33.1 | 37.5 | 6.5 [4.7, 8.3] |
| c_D | 4051 | 11.6 | 17.1 | 22.0 | - | - | 25.6 | 28.7 | 4.9 [3.0, 6.7] |
| d_K | 4210 | 9.2 | 15.0 | 19.5 | - | - | 24.6 | 28.7 | 5.3 [3.3, 7.0] |
| d_D | 3382 | 10.6 | 15.0 | 20.7 | - | - | 22.3 | 26.2 | 5.0 [3.1, 6.7] |
| control: random a_wide of size 11945 (= b_K) | 11945 | - | - | - | - | - | 37.4 | 45.3 | - |
| control: random a_wide of size 10780 (= b_D) | 10780 | - | - | - | - | - | 37.0 | 44.0 | - |
| control: random a_wide of size 5215 (= c_K) | 5215 | - | - | - | - | - | 30.5 | 35.5 | - |
| control: random a_wide of size 4051 (= c_D) | 4051 | - | - | - | - | - | 27.6 | 32.2 | - |
| control: random a_wide of size 4210 (= d_K) | 4210 | - | - | - | - | - | 28.5 | 33.0 | - |
| control: random a_wide of size 3382 (= d_D) | 3382 | - | - | - | - | - | 26.1 | 30.3 | - |

### T1 paired difference at "all" (points, 95% over libraries)

| picker | variant | variant minus a_wide(all) | variant minus random same-size control | picker gap = oracle - picker |
|---|---|---|---|---|
| find | b_K | -0.4 [-1.3, 0.0] | 0.2 [-0.9, 1.0] | 12.5 [7.6, 17.8] |
| find | b_D | -6.7 [-11.6, -2.6] | -5.1 [-10.1, -0.5] | 11.3 [6.7, 16.2] |
| find | c_K | -4.2 [-8.3, -0.4] | 2.2 [-1.6, 5.9] | 7.9 [4.3, 11.9] |
| find | c_D | -10.8 [-16.6, -5.7] | -0.5 [-5.4, 4.0] | 5.8 [2.8, 9.2] |
| find | d_K | -13.3 [-20.2, -7.4] | -4.7 [-10.2, 0.7] | 8.3 [4.3, 12.6] |
| find | d_D | -13.8 [-20.3, -8.1] | -2.2 [-6.4, 1.8] | 6.2 [2.9, 9.6] |
| vote | b_K | -0.2 [-1.9, 1.6] | 0.0 [-1.6, 1.6] | 11.7 [7.3, 16.0] |
| vote | b_D | -6.0 [-11.3, -1.3] | -5.4 [-10.6, -0.5] | 10.0 [6.2, 13.9] |
| vote | c_K | -2.5 [-6.6, 1.5] | 3.6 [0.3, 6.8] | 5.6 [2.6, 8.7] |
| vote | c_D | -10.2 [-16.1, -4.7] | -1.4 [-6.1, 3.0] | 4.6 [2.0, 7.2] |
| vote | d_K | -11.7 [-18.5, -6.0] | -3.5 [-8.6, 0.8] | 6.0 [3.2, 9.1] |
| vote | d_D | -12.5 [-19.2, -6.2] | -3.0 [-8.4, 1.8] | 4.4 [1.9, 7.0] |
| twin+vote | b_K | 0.2 [-1.7, 2.2] | 1.3 [-0.6, 3.3] | 7.1 [3.4, 10.9] |
| twin+vote | b_D | -6.5 [-11.6, -2.3] | -4.9 [-10.7, -0.4] | 6.2 [3.3, 9.6] |
| twin+vote | c_K | -5.4 [-9.6, -1.6] | 2.7 [-0.6, 5.6] | 4.4 [2.0, 7.0] |
| twin+vote | c_D | -12.9 [-18.6, -7.9] | -2.0 [-6.6, 2.1] | 3.1 [1.1, 5.6] |
| twin+vote | d_K | -14.0 [-20.7, -8.1] | -3.9 [-9.2, 1.2] | 4.2 [1.7, 7.3] |
| twin+vote | d_D | -16.2 [-22.6, -10.7] | -3.9 [-8.6, 0.7] | 4.0 [1.5, 6.7] |

### T1 slope per doubling difference: a_wide minus variant (points per doubling, 1.2k..)

- find b_K: 0.3 [-0.2, 0.8]
- find b_D: 0.8 [-0.3, 1.9]
- find c_K: 0.4 [-0.9, 1.8]
- find c_D: 1.8 [0.2, 3.5]
- find d_K: 1.5 [-0.3, 3.4]
- find d_D: 1.8 [0.4, 3.3]
- vote b_K: -0.3 [-1.0, 0.3]
- vote b_D: 0.8 [-0.4, 2.1]
- vote c_K: -0.3 [-1.6, 1.1]
- vote c_D: 1.3 [-0.3, 3.1]
- vote d_K: 1.2 [-0.4, 2.8]
- vote d_D: 1.6 [-0.1, 3.3]
- twin+vote b_K: -0.2 [-0.9, 0.6]
- twin+vote b_D: 1.0 [-0.0, 2.2]
- twin+vote c_K: 0.5 [-1.0, 1.8]
- twin+vote c_D: 2.1 [0.5, 4.0]
- twin+vote d_K: 1.7 [0.0, 3.5]
- twin+vote d_D: 2.0 [0.4, 3.8]

### T1 false friends: targets solved at the smaller size and lost at the larger (majority of draws), gained

| picker | variant | 1.2k->2.4k lost/gained | 2.4k->all lost/gained | 5k->all lost/gained |
|---|---|---|---|---|
| find | a_wide | 5/24 | 3/37 | 6/14 |
| find | b_K | 5/27 | 7/37 | 2/12 |
| find | b_D | 2/30 | 10/28 | 6/11 |
| find | c_K | 4/17 | 3/12 | 0/0 |
| find | c_D | 3/16 | 1/2 | - |
| find | d_K | 4/25 | 4/2 | - |
| find | d_D | 1/13 | 2/2 | - |
| vote | a_wide | 1/33 | 9/34 | 5/16 |
| vote | b_K | 4/26 | 4/38 | 5/15 |
| vote | b_D | 2/19 | 4/27 | 3/12 |
| vote | c_K | 6/25 | 2/10 | 0/1 |
| vote | c_D | 3/13 | 0/3 | - |
| vote | d_K | 5/18 | 3/10 | - |
| vote | d_D | 2/10 | 0/6 | - |
| twin+vote | a_wide | 3/25 | 5/42 | 6/20 |
| twin+vote | b_K | 3/35 | 7/38 | 2/19 |
| twin+vote | b_D | 6/18 | 1/38 | 2/10 |
| twin+vote | c_K | 10/19 | 4/17 | 1/0 |
| twin+vote | c_D | 3/18 | 1/2 | - |
| twin+vote | d_K | 4/19 | 1/10 | - |
| twin+vote | d_D | 0/13 | 1/2 | - |


## T2 rebuilt % (mean over draws; "all" = whole allowed pool)


### picker: find

| variant | pool | 600 | 1.2k | 2.4k | 5k | 10k | all | oracle@all | slope/doubling (1.2k..all) [95%] |
|---|---|---|---|---|---|---|---|---|---|
| a_wide | 12669 | 2.2 | 3.1 | 4.3 | 5.2 | 6.8 | 7.5 | 14.6 | 1.3 [0.5, 2.1] |
| b_K | 11964 | 2.1 | 2.6 | 4.7 | 5.4 | 7.4 | 7.5 | 14.2 | 1.4 [0.6, 2.3] |
| b_D | 10778 | 2.1 | 2.9 | 3.9 | 6.2 | 7.1 | 7.1 | 13.8 | 1.4 [0.5, 2.4] |
| c_K | 5248 | 1.8 | 2.6 | 3.2 | 5.3 | - | 5.4 | 7.5 | 1.4 [0.4, 2.4] |
| c_D | 4062 | 2.3 | 3.0 | 3.6 | - | - | 4.6 | 6.7 | 0.9 [0.2, 1.7] |
| d_K | 4230 | 2.1 | 3.2 | 4.7 | - | - | 5.4 | 7.5 | 1.2 [0.2, 2.3] |
| d_D | 3388 | 2.4 | 3.4 | 3.9 | - | - | 4.6 | 6.7 | 0.8 [-0.1, 1.6] |
| control: random a_wide of size 11964 (= b_K) | 11964 | - | - | - | - | - | 7.4 | 14.4 | - |
| control: random a_wide of size 10778 (= b_D) | 10778 | - | - | - | - | - | 7.3 | 13.6 | - |
| control: random a_wide of size 5248 (= c_K) | 5248 | - | - | - | - | - | 5.3 | 9.5 | - |
| control: random a_wide of size 4062 (= c_D) | 4062 | - | - | - | - | - | 4.9 | 8.4 | - |
| control: random a_wide of size 4230 (= d_K) | 4230 | - | - | - | - | - | 5.7 | 9.2 | - |
| control: random a_wide of size 3388 (= d_D) | 3388 | - | - | - | - | - | 5.8 | 8.5 | - |

### picker: vote

| variant | pool | 600 | 1.2k | 2.4k | 5k | 10k | all | oracle@all | slope/doubling (1.2k..all) [95%] |
|---|---|---|---|---|---|---|---|---|---|
| a_wide | 12669 | 2.4 | 3.3 | 5.2 | 6.2 | 7.0 | 7.7 | 14.6 | 1.2 [0.5, 2.0] |
| b_K | 11964 | 2.3 | 3.0 | 5.0 | 5.8 | 7.1 | 7.3 | 14.2 | 1.2 [0.6, 2.0] |
| b_D | 10778 | 2.7 | 2.7 | 4.8 | 6.1 | 7.1 | 7.3 | 13.8 | 1.4 [0.6, 2.2] |
| c_K | 5248 | 2.7 | 3.1 | 4.2 | 5.9 | - | 6.2 | 7.5 | 1.5 [0.6, 2.4] |
| c_D | 4062 | 2.3 | 3.0 | 4.2 | - | - | 5.4 | 6.7 | 1.4 [0.6, 2.2] |
| d_K | 4230 | 2.6 | 3.5 | 4.4 | - | - | 6.0 | 7.5 | 1.4 [0.5, 2.3] |
| d_D | 3388 | 2.1 | 3.1 | 4.2 | - | - | 5.4 | 6.7 | 1.5 [0.5, 2.6] |
| control: random a_wide of size 11964 (= b_K) | 11964 | - | - | - | - | - | 7.6 | 14.1 | - |
| control: random a_wide of size 10778 (= b_D) | 10778 | - | - | - | - | - | 7.4 | 13.3 | - |
| control: random a_wide of size 5248 (= c_K) | 5248 | - | - | - | - | - | 6.6 | 10.8 | - |
| control: random a_wide of size 4062 (= c_D) | 4062 | - | - | - | - | - | 5.8 | 9.0 | - |
| control: random a_wide of size 4230 (= d_K) | 4230 | - | - | - | - | - | 5.7 | 8.8 | - |
| control: random a_wide of size 3388 (= d_D) | 3388 | - | - | - | - | - | 5.8 | 8.2 | - |

### picker: twin+vote

| variant | pool | 600 | 1.2k | 2.4k | 5k | 10k | all | oracle@all | slope/doubling (1.2k..all) [95%] |
|---|---|---|---|---|---|---|---|---|---|
| a_wide | 12669 | 2.3 | 4.1 | 5.2 | 7.0 | 10.2 | 11.5 | 14.6 | 2.2 [1.4, 3.1] |
| b_K | 11964 | 2.4 | 3.7 | 4.5 | 7.8 | 10.5 | 10.0 | 14.2 | 2.2 [1.3, 3.1] |
| b_D | 10778 | 2.7 | 3.6 | 5.1 | 7.3 | 10.3 | 10.2 | 13.8 | 2.2 [1.3, 3.1] |
| c_K | 5248 | 2.4 | 3.3 | 4.6 | 6.3 | - | 6.7 | 7.5 | 1.6 [0.7, 2.4] |
| c_D | 4062 | 2.5 | 3.1 | 4.4 | - | - | 5.8 | 6.7 | 1.5 [0.6, 2.6] |
| d_K | 4230 | 2.8 | 3.1 | 4.7 | - | - | 6.5 | 7.5 | 1.8 [0.8, 2.9] |
| d_D | 3388 | 3.1 | 3.3 | 4.7 | - | - | 5.6 | 6.7 | 1.5 [0.5, 2.7] |
| control: random a_wide of size 11964 (= b_K) | 11964 | - | - | - | - | - | 10.8 | 14.0 | - |
| control: random a_wide of size 10778 (= b_D) | 10778 | - | - | - | - | - | 10.5 | 13.9 | - |
| control: random a_wide of size 5248 (= c_K) | 5248 | - | - | - | - | - | 7.4 | 9.4 | - |
| control: random a_wide of size 4062 (= c_D) | 4062 | - | - | - | - | - | 6.2 | 8.4 | - |
| control: random a_wide of size 4230 (= d_K) | 4230 | - | - | - | - | - | 6.2 | 8.5 | - |
| control: random a_wide of size 3388 (= d_D) | 3388 | - | - | - | - | - | 6.3 | 8.3 | - |

### T2 paired difference at "all" (points, 95% over libraries)

| picker | variant | variant minus a_wide(all) | variant minus random same-size control | picker gap = oracle - picker |
|---|---|---|---|---|
| find | b_K | 0.0 [-1.3, 1.2] | 0.1 [-1.2, 1.3] | 6.7 [3.4, 9.7] |
| find | b_D | -0.4 [-1.8, 0.9] | -0.3 [-1.6, 1.0] | 6.7 [3.4, 9.7] |
| find | c_K | -2.1 [-5.0, 0.8] | 0.2 [-1.8, 2.1] | 2.1 [0.4, 4.2] |
| find | c_D | -2.9 [-5.9, 0.0] | -0.3 [-2.3, 1.8] | 2.1 [0.4, 4.2] |
| find | d_K | -2.1 [-5.0, 0.8] | -0.3 [-2.3, 1.6] | 2.1 [0.4, 4.2] |
| find | d_D | -2.9 [-5.9, 0.0] | -1.3 [-3.0, 0.5] | 2.1 [0.4, 4.2] |
| vote | b_K | -0.4 [-1.3, 0.0] | -0.3 [-1.5, 0.5] | 6.9 [3.8, 10.0] |
| vote | b_D | -0.4 [-2.0, 1.1] | -0.2 [-1.7, 1.4] | 6.5 [3.5, 9.5] |
| vote | c_K | -1.5 [-4.1, 1.1] | -0.4 [-2.0, 1.3] | 1.2 [0.0, 2.8] |
| vote | c_D | -2.3 [-4.9, 0.2] | -0.4 [-2.0, 1.3] | 1.2 [0.0, 2.8] |
| vote | d_K | -1.7 [-4.3, 0.8] | 0.4 [-1.6, 2.3] | 1.5 [0.2, 3.0] |
| vote | d_D | -2.3 [-4.9, 0.2] | -0.4 [-2.4, 1.6] | 1.2 [0.0, 2.8] |
| twin+vote | b_K | -1.5 [-2.8, -0.4] | -0.8 [-2.4, 0.4] | 4.2 [2.0, 6.5] |
| twin+vote | b_D | -1.2 [-2.9, 0.4] | -0.3 [-1.9, 1.4] | 3.5 [1.5, 5.6] |
| twin+vote | c_K | -4.8 [-7.5, -1.9] | -0.7 [-2.6, 1.3] | 0.8 [0.0, 1.9] |
| twin+vote | c_D | -5.6 [-8.7, -2.5] | -0.4 [-2.3, 1.6] | 0.8 [0.0, 2.1] |
| twin+vote | d_K | -5.0 [-7.9, -2.0] | 0.3 [-1.8, 2.4] | 1.0 [0.0, 2.4] |
| twin+vote | d_D | -5.8 [-8.8, -2.8] | -0.7 [-2.5, 1.3] | 1.0 [0.0, 2.3] |

### T2 slope per doubling difference: a_wide minus variant (points per doubling, 1.2k..)

- find b_K: -0.2 [-0.6, 0.2]
- find b_D: -0.2 [-0.7, 0.4]
- find c_K: -0.1 [-1.2, 1.0]
- find c_D: 0.3 [-0.7, 1.3]
- find d_K: 0.0 [-1.0, 1.1]
- find d_D: 0.5 [-0.4, 1.4]
- vote b_K: -0.0 [-0.4, 0.4]
- vote b_D: -0.2 [-0.7, 0.4]
- vote c_K: -0.2 [-1.2, 0.7]
- vote c_D: -0.1 [-1.1, 0.7]
- vote d_K: -0.2 [-1.1, 0.8]
- vote d_D: -0.3 [-1.3, 0.7]
- twin+vote b_K: 0.0 [-0.3, 0.4]
- twin+vote b_D: -0.0 [-0.5, 0.5]
- twin+vote c_K: 0.6 [-0.2, 1.5]
- twin+vote c_D: 0.7 [-0.4, 1.7]
- twin+vote d_K: 0.4 [-0.8, 1.4]
- twin+vote d_D: 0.7 [-0.6, 1.7]

### T2 false friends: targets solved at the smaller size and lost at the larger (majority of draws), gained

| picker | variant | 1.2k->2.4k lost/gained | 2.4k->all lost/gained | 5k->all lost/gained |
|---|---|---|---|---|
| find | a_wide | 1/5 | 3/13 | 0/7 |
| find | b_K | 1/6 | 3/13 | 3/6 |
| find | b_D | 0/2 | 3/13 | 5/6 |
| find | c_K | 1/3 | 0/5 | 0/0 |
| find | c_D | 0/3 | 0/1 | - |
| find | d_K | 1/8 | 0/0 | - |
| find | d_D | 2/3 | 0/0 | - |
| vote | a_wide | 0/8 | 4/11 | 2/7 |
| vote | b_K | 1/7 | 3/9 | 3/7 |
| vote | b_D | 0/4 | 3/12 | 2/4 |
| vote | c_K | 0/6 | 0/2 | 0/0 |
| vote | c_D | 0/2 | 0/1 | - |
| vote | d_K | 1/6 | 0/2 | - |
| vote | d_D | 0/6 | 0/1 | - |
| twin+vote | a_wide | 2/4 | 2/21 | 1/14 |
| twin+vote | b_K | 3/4 | 0/17 | 2/8 |
| twin+vote | b_D | 1/4 | 0/18 | 2/5 |
| twin+vote | c_K | 1/6 | 0/4 | 0/1 |
| twin+vote | c_D | 1/8 | 0/1 | - |
| twin+vote | d_K | 1/6 | 0/4 | - |
| twin+vote | d_D | 0/6 | 0/0 | - |

Fresh-checked (T2 only: also agrees with the target on the 1,154 fresh inputs) twin+vote at all:
- a_wide: probe-judge 11.5, fresh-checked 10.0
- b_K: probe-judge 10.0, fresh-checked 9.2
- b_D: probe-judge 10.2, fresh-checked 9.2
- c_K: probe-judge 6.7, fresh-checked 5.4
- c_D: probe-judge 5.8, fresh-checked 4.6
- d_K: probe-judge 6.5, fresh-checked 5.0
- d_D: probe-judge 5.6, fresh-checked 4.2
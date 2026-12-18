## T1 per-picker curves
PER-PICKER growth (rebuilt %, mean over draws) ; picker: find=shortest wins, vote, twin(+3 judge questions), adapt(same 20 budget), twin+vote, twin+adapt+vote
| config | 300 | 600 | 1200 | 2400 | 5000 | 10000 | all(12315) |
| find | 5.1 | 8.9 | 13.5 | 18.9 | 25.8 | 32.3 | 33.8 |
| vote | 5.2 | 8.9 | 13.8 | 19.7 | 27.3 | 34.3 | 36.2 |
| twin | 5.1 | 9.5 | 14.4 | 21.7 | 29.2 | 35.7 | 37.9 |
| adapt | - | - | 12.7 | - | 28.8 | 34.4 | 38.1 |
| twin+vote | 5.2 | 9.4 | 14.5 | 21.7 | 29.4 | 36.3 | 39.2 |
| adapt+twin+vote | - | - | 14.1 | - | 29.2 | 37.3 | 39.3 |
## all configs T1
| config | 300 | 600 | 1200 | 2400 | 5000 | 10000 | all(12315) |
| find | 5.1 | 8.9 | 13.5 | 18.9 | 25.8 | 32.3 | 33.8 |
| twin | 5.1 | 9.5 | 14.4 | 21.7 | 29.2 | 35.7 | 37.9 |
| adapt | - | - | 12.7 | - | 28.8 | 34.4 | 38.1 |
| vote | 5.2 | 8.9 | 13.8 | 19.7 | 27.3 | 34.3 | 36.2 |
| twin+adapt | - | - | 14.2 | - | 29.1 | - | 38.9 |
| twin+vote | 5.2 | 9.4 | 14.5 | 21.7 | 29.4 | 36.3 | 39.2 |
| adapt+vote | - | - | 12.8 | - | 29.0 | - | 39.0 |
| twin+adapt+vote | - | - | 14.1 | - | 29.2 | 37.3 | 39.3 |
| crit | 5.2 | 8.9 | 13.8 | 19.6 | 27.3 | 34.3 | 36.2 |
## T1 control curves: rebuilt % (find)
old+rnd 5000 27.7
old+rnd 10000 32.0
old 1200 22.8
old 2400 26.0
new 1200 7.6
new 2400 12.1
new 5000 18.9
old-only full (2.4k, via pool old) 26.031746031746035
random-question control size 5000 twinR 26.3  twin(max-disagreement) 29.2  find 25.8
random-question control size None twinR 33.8  twin(max-disagreement) 37.9  find 33.8
{"T1": {"rebuilt": 1.6666666666666667, "mean_best_match": 2.816666666666667}, "T2": {"rebuilt": 0.4166666666666667, "mean_best_match": 3.0}}
## marginal gains T1
MARGINAL GAIN (points, paired boot over libraries, 95%) of each component; (a) alone vs find, (b) averaged over the other 4 on/off combos
twin   size 1200   alone +1.0 [-0.2,+2.1]   avg over combos +1.1 (n=4)
twin   size 5000   alone +3.3 [+1.6,+5.1]   avg over combos +1.5 (n=4)
twin   size all    alone +4.2 [+1.9,+6.7]   avg over combos +2.0 (n=4)
adapt  size 1200   alone -0.7 [-2.3,+0.7]   avg over combos -0.6 (n=4)
adapt  size 5000   alone +3.0 [+1.1,+5.0]   avg over combos +1.1 (n=4)
adapt  size all    alone +4.3 [+2.0,+7.0]   avg over combos +2.0 (n=4)
vote   size 1200   alone +0.3 [-0.0,+0.7]   avg over combos +0.1 (n=4)
vote   size 5000   alone +1.5 [+0.6,+2.5]   avg over combos +0.5 (n=4)
vote   size all    alone +2.5 [+0.4,+5.0]   avg over combos +1.3 (n=4)
crit   size 1200   alone +0.3 [-0.1,+0.7]   avg over combos +0.3 (n=1)
crit   size 5000   alone +1.4 [+0.6,+2.4]   avg over combos +1.4 (n=1)
crit   size all    alone +2.5 [+0.4,+5.0]   avg over combos +2.5 (n=1)
## false friends / regression
find         2.4k->all: lost 5 gained 46 (targets, majority over draws)
vote         2.4k->all: lost 5 gained 49 (targets, majority over draws)
twin         2.4k->all: lost 6 gained 45 (targets, majority over draws)
twin+vote    2.4k->all: lost 5 gained 47 (targets, majority over draws)
T3 regression, find-solved targets lost by ('vote',) 2 of 81
   vs find@2.4k-solved(majority) lost at all: 4
T3 regression, find-solved targets lost by ('twin',) 0 of 81
   vs find@2.4k-solved(majority) lost at all: 5
T3 regression, find-solved targets lost by ('twin', 'vote') 0 of 81
   vs find@2.4k-solved(majority) lost at all: 4
T3 regression, find-solved targets lost by ('twin', 'adapt', 'vote') 1 of 81
   vs find@2.4k-solved(majority) lost at all: 4
## P1: best (twin+vote) minus find at largest size, per seed, paired boot over libraries
seed 0 39.2 vs 33.8 diff +5.4 [+2.8,+8.5]
seed 1 39.2 vs 33.8 diff +5.4 [+2.9,+8.6]
seed 2 39.2 vs 33.8 diff +5.4 [+2.8,+8.4]
twin+adapt+vote (3 seeds avg) 39.3 vs find 33.8 diff +5.6 [+2.8,+8.8]
## T2 (other-repo targets)
find ['1200:3.4', '2400:4.1', '5000:6.0', '10000:7.7', 'all:8.3']
twin ['1200:3.6', '2400:4.8', '5000:5.8', '10000:-', 'all:10.8']
twin+vote ['1200:4.6', '2400:-', '5000:6.2', '10000:-', 'all:10.8']
twin+adapt+vote ['1200:-', '2400:-', '5000:5.8', '10000:-', 'all:10.4']
T2 twin+vote minus find size 1200 +1.2 [+0.1,+2.3]
T2 twin+vote minus find size 5000 +0.2 [-1.4,+2.0]
T2 twin+vote minus find size None +2.5 [+0.4,+4.9]
## growth fit (find and twin+vote), T1
oracle ceiling (any allowed piece rebuilds) 45.8%
curve find [np.float64(5.1), np.float64(8.9), np.float64(13.5), np.float64(18.9), np.float64(25.8), np.float64(32.3), np.float64(33.8)]
  linlog params [-41.766   5.516] SSE 6.3 predict(10k,all) from fit on <=5k: [29.9 31.5] (true [32.3 33.8]) extrap 2x,5x,10x: [38.7 46.  51.5]
  power params [0.657 0.423] SSE 12.6 predict(10k,all) from fit on <=5k: [37.5 41.7] (true [32.3 33.8]) extrap 2x,5x,10x: [47.1 69.4 93. ]
  saturating params [11.802  1.754] SSE 0.4 predict(10k,all) from fit on <=5k: [31.7 33.3] (true [32.3 33.8]) extrap 2x,5x,10x: [38.1 41.8 43.5]
  last doubling 5k->10k gain +6.6 [+4.1,+8.9] points
  slope per doubling (sizes 2.4k..all) 6.40 [4.13,8.54]
  extrap linlog 2x/5x/10x mean [38.7 46.  51.5] 95%% lo [30.6 36.2 40.4] hi [47.3 56.5 63.6]
  extrap power 2x/5x/10x mean [47.3 69.9 93.9] 95%% lo [36.3 50.7 64.6] hi [ 59.2  88.8 123.1]
  extrap saturating 2x/5x/10x mean [37.8 41.5 43.2] 95%% lo [31.7 36.7 39.4] hi [42.8 44.6 45.3]
curve twin+vote [np.float64(5.2), np.float64(9.4), np.float64(14.5), np.float64(21.7), np.float64(29.4), np.float64(36.3), np.float64(39.2)]
  linlog params [-49.97    6.474] SSE 9.2 predict(10k,all) from fit on <=5k: [34.4 36.2] (true [36.3 39.2]) extrap 2x,5x,10x: [44.5 53.  59.5]
  power params [0.637 0.441] SSE 20.1 predict(10k,all) from fit on <=5k: [43.9 49.2] (true [36.3 39.2]) extrap 2x,5x,10x: [ 54.8  82.  111.4]
  saturating params [11.329  1.456] SSE 3.2 predict(10k,all) from fit on <=5k: [35.4 36.9] (true [36.3 39.2]) extrap 2x,5x,10x: [41.4 43.9 44.9]
  last doubling 5k->10k gain +6.9 [+4.7,+9.1] points
  slope per doubling (sizes 2.4k..all) 7.29 [5.23,9.31]
  extrap linlog 2x/5x/10x mean [44.5 53.1 59.5] 95%% lo [36.1 42.9 48.1] hi [54.4 64.7 72.4]
  extrap power 2x/5x/10x mean [ 54.9  82.5 112.2] 95%% lo [43.4 63.7 84. ] hi [ 66.9 102.4 141.9]
  extrap saturating 2x/5x/10x mean [41.1 43.7 44.7] 95%% lo [36.3 40.5 42.5] hi [44.6 45.5 45.7]
## axes
[{"mode": "pkg", "f": 0.03, "units": 382.88874999999996, "pkgs": 92.0, "classes": 322.2, "rebuilt": 5.958333333333333, "sd": 3.471361004306844}, {"mode": "pkg", "f": 0.06, "units": 721.9595833333333, "pkgs": 185.0, "classes": 627.6, "rebuilt": 9.125000000000002, "sd": 3.6631138090124606}, {"mode": "pkg", "f": 0.12, "units": 1389.6433333333332, "pkgs": 371.0, "classes": 1185.7, "rebuilt": 11.916666666666666, "sd": 2.827199242281229}, {"mode": "pkg", "f": 0.25, "units": 3153.2362500000004, "pkgs": 774.0, "classes": 2569.4, "rebuilt": 19.958333333333332, "sd": 3.361598908588326}, {"mode": "pkg", "f": 0.5, "units": 6002.801666666667, "pkgs": 1549.0, "classes": 4671.7, "rebuilt": 25.25, "sd": 3.4064889059949497}, {"mode": "pkg", "f": 1.0, "units": 12315.020833333332, "pkgs": 3099.0, "classes": 9010.0, "rebuilt": 33.75, "sd": 0.0}, {"mode": "unit", "f": 0.03, "units": 365.8116666666667, "pkgs": 286.7, "classes": 337.7, "rebuilt": 5.416666666666667, "sd": 1.25}, {"mode": "unit", "f": 0.06, "units": 727.2208333333333, "pkgs": 505.4, "classes": 655.3, "rebuilt": 8.791666666666666, "sd": 1.4123709380565246}, {"mode": "unit", "f": 0.12, "units": 1473.7225, "pkgs": 851.9, "classes": 1286.6, "rebuilt": 14.416666666666666, "sd": 1.9472202409246528}, {"mode": "unit", "f": 0.25, "units": 3079.891666666667, "pkgs": 1381.4, "classes": 2542.6, "rebuilt": 21.583333333333336, "sd": 1.3149778198382909}, {"mode": "unit", "f": 0.5, "units": 6170.0858333333335, "pkgs": 2112.0, "classes": 4828.2, "rebuilt": 26.75, "sd": 0.9464847243000453}, {"mode": "unit", "f": 1.0, "units": 12315.020833333332, "pkgs": 3099.0, "classes": 9010.0, "rebuilt": 33.75, "sd": 0.0}, {"mode": "class", "f": 0.03, "units": 411.41291666666666, "pkgs": 303.9, "classes": 270.0, "rebuilt": 1.8333333333333333, "sd": 1.024017143953709}, {"mode": "class", "f": 0.06, "units": 711.01375, "pkgs": 491.0, "classes": 540.0, "rebuilt": 2.8750000000000004, "sd": 0.7083333333333334}, {"mode": "class", "f": 0.12, "units": 1435.2133333333331, "pkgs": 831.5, "classes": 1081.0, "rebuilt": 5.916666666666666, "sd": 1.654119436773267}, {"mode": "class", "f": 0.25, "units": 3142.3925, "pkgs": 1387.2, "classes": 2252.0, "rebuilt": 11.166666666666668, "sd": 1.9075871903765997}, {"mode": "class", "f": 0.5, "units": 6208.253333333333, "pkgs": 2123.1, "classes": 4505.0, "rebuilt": 19.458333333333336, "sd": 2.548488113895505}, {"mode": "class", "f": 1.0, "units": 12315.020833333332, "pkgs": 3099.0, "classes": 9010.0, "rebuilt": 33.75, "sd": 0.0}]

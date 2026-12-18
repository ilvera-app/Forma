# M16c PASS_LINES. Written BEFORE the final runs. Never changed after.

## What is tested
Same code, same checker, same graphs as M16b (copy in model/m16c; m16b untouched).
Decoder = net_B (tables only). net_B_ep3 = the epoch-3 net of M16b (kept). net_B = same net trained on to epoch 6 (resume from epoch-3 weights, same cosine schedule; Adam moments restart; documented).
Metric: share of ROOT functions built AND right (same as M14/M16b). WRONG = built, passed own check, judged wrong. Own-check rejections = built but rejected by the loop's own check.
Full sets: layer (57 graphs), long30 (14), long100 (7); union4/union10/union20 only if time allows (reported as "not run" if not).
Decoder OFF long100 and decoder ON (3-epoch) long100 are the M16b runs (same code, same graphs, copied unchanged); everything else is run new in m16c. OFF and ON use the same checker.

## Pass lines
P1  WRONG = 0 on every full set run with the decoder ON (6-epoch net), and 0 with decoder OFF.
P2  Decoder ON >= decoder OFF + 10 points (built-and-right share) on layer (full).
P3  Decoder ON >= decoder OFF + 10 points on long30 (full).
P4  Decoder ON >= decoder OFF + 10 points on long100 (6-epoch ON vs OFF).
P5  6-epoch net >= 3-epoch net on long100 (built-and-right share, same 7 graphs). (Equal counts as pass; lower = FAIL.)
P6  Wrong-spec control (outputs rotated by 7 rows, no statements, net_B 6-epoch, 200 items): fits all rows on <= 2% of items.
P7  Eye reading of 10 decoder-closed concepts (chosen by fixed rule: every k-th line of the decoder log of the final long100/layer runs, no cherry-picking): at least 7 of 10 sensible (not bloated). Bloated = has dead parts that never change the output, or is clearly larger than a plain equivalent. My judgement, examples shown.
Words: PASS only if met as written; otherwise FAIL. No "partly".

#!/bin/bash
cd /c/Users/ilver/Desktop/AI/pv2
export OMP_NUM_THREADS=2
for n in identity isWildcard isTokenCode checkHeader r is_surrogate_pair_start is_surrogate_pair_end stripWithoutWhitespace isString isNumber degrees radians hpF dhpF aHpF defaultStringLength get_bit ensure_valid_lat altitude astroRefraction observerAngle greaterThanHundredError validateStrict; do
  P2TAG=_pl_$n NOINV=1 timeout 400 python rust_p2.py plant 4 $n 4 >> data/plant.log 2>&1
done
echo done >> data/plant.log

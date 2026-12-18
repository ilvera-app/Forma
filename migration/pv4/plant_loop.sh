#!/bin/bash
cd /c/Users/ilver/Desktop/AI/pv4
export NOINV=1 SUMM=1 RUN_SECS=30 EQ_TOTAL=30 MAX_HANG=3 OMP_NUM_THREADS=2
for n in identity defaultStringLength getPsValue greaterThanHundredError lessThanZeroError nanError stripWithoutWhitespace serialize wrapPi observerAngle siderealTime nutationObliquity hoursLater astroRefraction altitude azimuth sunCoords; do
  P2TAG=_pl7_$n P2ONLY=$n timeout 240 python big.py plant 4 - 3 >> data4/run_pl7.log 2>&1 || echo "TIMEOUT $n" >> data4/run_pl7.log
done
echo PL7DONE >> data4/run_pl7.log

#!/bin/bash
cd /c/Users/ilver/Desktop/AI/pv2
export OMP_NUM_THREADS=2
for n in encode_int decode_bbox_int ensure_valid_lon fromJulian deltaT azimuth siderealTime sunCoords wrapPi nutationObliquity getMoonPosition hoursLater refineMoonCross lessThanZeroError nanError getPsValue; do
  P2TAG=_re_$n timeout 300 python rust_p2.py orig 4 $n >> data/rest.log 2>&1
done
echo done >> data/rest.log

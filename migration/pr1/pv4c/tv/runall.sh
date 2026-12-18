#!/bin/bash
cd /c/Users/ilver/Desktop/AI/pv4
export TV_TO=300 TVCHECK=300 OMP_NUM_THREADS=2
for n in acos atan atan2 kcos tan sin cos; do echo "=== $n"; timeout 3000 python tv/fdtv.py $n 2>&1 | grep -v '^ *"\|^ *[][{}]'; done
echo ALLDONE

#!/bin/bash
# runw.sh <worker 0|1> <mind.py args without libs...> -- libs...   (two workers, one cargo target dir each)
W=$1; shift
export OMP_NUM_THREADS=2 LP1_TARGET=C:/Users/ilver/Desktop/AI/lp1/target$W
cd /c/Users/ilver/Desktop/AI/lp1
python mind.py "$@"

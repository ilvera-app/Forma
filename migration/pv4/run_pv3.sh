#!/bin/bash
# PV3 full run: 2 shards (at most 2 processes). usage: bash run_pv3.sh [TAG] [SUMM=0|1] [NAMES...]
cd /c/Users/ilver/Desktop/AI/pv4
export OMP_NUM_THREADS=2
TAG=${1:-a}; export SUMM=${2:-0}
for s in 0 1; do
  SHARD=$s P2TAG=_${TAG}s$s nohup python big.py orig 4 > data/run_${TAG}_s$s.log 2>&1 &
done
wait
echo done > data/run_${TAG}.done

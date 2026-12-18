#!/bin/bash
export NODE_PATH=C:/Users/ilver/Desktop/AI/tsmeasure/tools/node_modules OMP_NUM_THREADS=2 TZ=UTC
cd C:/Users/ilver/Desktop/AI/src1
NIN=${NIN:-500} node ts/check.ts > out/check_all.log 2>&1
echo CHECKDONE >> out/check_all.log

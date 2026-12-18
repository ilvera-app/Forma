#!/bin/bash
# usage: go.sh TAG STEP ; env: OFF EXCL ; best config defaults
cd /c/Users/ilver/Desktop/AI/mg2/loopc
export NOPOOL=1 CUTINV=1 LEAFS=1 LCATCUT=1 DECMAX=${DECMAX:-200} ORMEMO=1 CALLHEAD=torch
export NR=${NR:-160} NG=${NG:-80} EDGECUT=1 AFFLEAF=1 HARD=1 HK=${HK:-600} HR=${HR:-10} HMAX=${HMAX:-80}
export E111_SRV=srv4.ts
bash run2.sh $1 layer $2 99

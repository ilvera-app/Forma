#!/bin/bash
# PR5b: official runs, one library at a time. usage: official.sh lib1 lib2 ...
cd /c/Users/ilver/Desktop/AI
export TZ=UTC NODE_PATH=C:/Users/ilver/Desktop/AI/tsmeasure/tools/node_modules PYTHONIOENCODING=utf8
for L in "$@"; do echo "START $L $(date +%H:%M:%S)" >> pr5/out/official/progress.log; bash e2e/migrate.sh $L > pr5/out/official/$L.log 2>&1; echo "END $L $(date +%H:%M:%S)" >> pr5/out/official/progress.log; done
echo ALLDONE >> pr5/out/official/progress.log

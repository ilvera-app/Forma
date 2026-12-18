#!/bin/bash
# PR3: official e2e runs, one library at a time (Git bash). usage: bash pr3/tools/run_libs.sh LOGNAME lib1 lib2 ...
AI=/c/Users/ilver/Desktop/AI; LOG=$AI/pr4/out/$1.log; shift
for L in "$@"; do
  echo "=== $L $(date)" >> $LOG
  bash $AI/e2e/migrate.sh $L >> $LOG 2>&1
  taskkill //F //IM "one_*" > /dev/null 2>&1
  grep "^$L {" $LOG | tail -1 | cut -c1-300 >> $LOG
done
echo "ALLDONE $(date)" >> $LOG

#!/bin/bash
AI=/c/Users/ilver/Desktop/AI
until grep -q QDONE $AI/pr3/out/plants1.log 2>/dev/null; do sleep 30; done
bash $AI/pr3/tools/run_libs.sh runC compare-versions
bash $AI/pr3/tools/hand.sh compare-versions validate '["str"]' bool cv_validate_noi cv_validate_w cv_validate_or
cd $AI && INV_SECS=900 EQ_TOTAL=300 RUN_SECS=600 python pr3/tools/plant.py 4 compare-versions/validate > $AI/pr3/out/plants2.log 2>&1
echo Q2DONE >> $AI/pr3/out/plants2.log

#!/bin/bash
AI=/c/Users/ilver/Desktop/AI
until grep -q Q2DONE $AI/pr3/out/plants2.log 2>/dev/null; do sleep 30; done
bash $AI/pr3/tools/run_libs.sh runD tinyduration
bash $AI/pr3/tools/hand.sh tinyduration parseNum '["str"]' 'Option<num>' td_pn_helper_bug td_pn_comma td_pn_empty
cd $AI && INV_SECS=900 EQ_TOTAL=300 RUN_SECS=600 python pr3/tools/plant.py 4 tinyduration/parseNum > $AI/pr3/out/plants3.log 2>&1
echo Q3DONE >> $AI/pr3/out/plants3.log

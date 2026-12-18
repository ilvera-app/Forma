#!/bin/bash
AI=/c/Users/ilver/Desktop/AI
until grep -q Q3DONE $AI/pr3/out/plants3.log 2>/dev/null; do sleep 30; done
bash $AI/pr3/tools/run_libs.sh runE jsesc
bash $AI/pr3/tools/hand.sh jsesc hexadecimal '["num","bool"]' str js_hex_radix8 js_hex_lower js_hex_helper
cd $AI && INV_SECS=800 EQ_TOTAL=300 RUN_SECS=600 python pr3/tools/plant.py 4 jsesc/hexadecimal > $AI/pr3/out/plants4.log 2>&1
echo Q4DONE >> $AI/pr3/out/plants4.log

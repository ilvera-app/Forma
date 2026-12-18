#!/bin/bash
AI=/c/Users/ilver/Desktop/AI; cd $AI
while ! grep -q DONE pr5/out/plant_eace.log; do sleep 20; done
bash pr5/tools/hand.sh shell-quote expandAnsiCEscape eace_h1 eace_h2 eace_h3
bash pr5/tools/hand.sh markdown-table toAlignment ta_h1 ta_h2 ta_h3
INV_SECS=800 EQ_TOTAL=300 RUN_SECS=600 EQ_MS2=60000 timeout 4000 python pr3/tools/plant.py 8 markdown-table/toAlignment > pr5/out/plant_ta.log 2>&1
echo Q1DONE >> pr5/out/hand.log

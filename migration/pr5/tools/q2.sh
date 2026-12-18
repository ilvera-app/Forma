#!/bin/bash
# PR5 queue 2: recheck of all PROVEN (after plant5 ends); then after the regression: merge serialize/format, official runs.
AI=/c/Users/ilver/Desktop/AI; cd $AI
while pgrep -f "plant5.py" > /dev/null 2>&1 || tasklist //FI "IMAGENAME eq python.exe" //V 2>/dev/null | grep -q plant5; do sleep 30; done
while [ "$(grep -c 'markdown-table/toAlignment plant' pr5/out/plant5.log 2>/dev/null)" -lt 8 ]; do sleep 30; done
python pr4/tools/recheck.py pr5/out/recheck.jsonl 0 1 > pr5/out/recheck.log 2>&1
echo RECHECKDONE >> pr5/out/recheck.log

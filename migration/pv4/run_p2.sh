#!/bin/bash
cd /c/Users/ilver/Desktop/AI/p2
export OMP_NUM_THREADS=2
for i in $(cat data/p2_order.txt); do
  [ -f data/p2out/$i.json ] && grep -q total_secs data/p2out/$i.json && continue
  timeout 100 python p2run.py $i 4 45 6 3 > /dev/null 2>&1 || echo timeout $i >> data/p2.timeouts
done
echo done >> data/p2.done

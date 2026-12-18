#!/bin/bash
export NODE_PATH=C:/Users/ilver/Desktop/AI/tsmeasure/tools/node_modules
cd C:/Users/ilver/Desktop/AI/model
python3 gen.py data/g_train.jsonl 1000000 1200000 mix &
python3 gen.py data/g_test.jsonl 5000000 5006000 mix &
wait
python3 gen.py data/g_large.jsonl 7000000 7003000 large
for n in test large train; do node teach.js data/g_$n.jsonl data/t_$n.jsonl; done
python3 check_gen.py data/t_test.jsonl; python3 check_gen.py data/t_large.jsonl
echo DONE

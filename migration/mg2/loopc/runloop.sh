#!/bin/bash
# usage: runloop.sh TAG NET.pt   -> full no-pool 12-layer old loop (MG2 vocab, old-token mask); out in mg2/loopc/out/TAG.jsonl
export F1_ZMASK= W2_VOCAB=C:/Users/ilver/Desktop/AI/w2/data/vocab/vocab_w2.json DECNET=$2
cd /c/Users/ilver/Desktop/AI/mg2/loopc
bash full.sh $1 5
C:/Users/ilver/AppData/Local/Programs/Python/Python312/python.exe summ.py $1 > out/$1.summ.txt 2>&1

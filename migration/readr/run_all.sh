#!/bin/sh
# Re-run everything (about 8 minutes CPU): reads all tests/, self-replay, Python ports, naive controls, mutants, pass lines.
cd "$(dirname "$0")" && . ./env.sh && node check.js | tee FINAL_RUN.rerun.txt
# single tools:
#   node read.js tests/t01_strutil.ts out/t01.wish.json        (TS module or folder -> wish file)
#   node show.js out/t01.wish.json '*' 10                       (look at cases)
#   node replay.js out/t01.wish.json CANDIDATE.(ts|py|folder)   (bit-exact mismatches)
#   node mutate.js tests/t01_strutil.ts out/t01.wish.json out/mut.json

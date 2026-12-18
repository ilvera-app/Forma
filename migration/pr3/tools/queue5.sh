#!/bin/bash
AI=/c/Users/ilver/Desktop/AI
until grep -q Q4DONE $AI/pr3/out/plants4.log 2>/dev/null; do sleep 30; done
bash $AI/pr3/tools/hand.sh fast-diff diff_commonPrefix '["str","str"]' num fd_cp_mid2 fd_cp_self fd_cp_char1
echo Q5DONE >> $AI/pr3/out/hand.log

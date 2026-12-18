#!/bin/bash
AI=/c/Users/ilver/Desktop/AI
until grep -q Q5DONE $AI/pr3/out/hand.log 2>/dev/null; do sleep 30; done
cp $AI/e2e/SUMMARY.md $AI/e2e/SUMMARY_before_pr3_all1.md
cd $AI/e2e && bash migrate.sh all > $AI/pr3/out/run_all1.log 2>&1
taskkill //F //IM "one_*" > /dev/null 2>&1
echo ALL1DONE >> $AI/pr3/out/run_all1.log

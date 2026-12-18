cd /c/Users/ilver/Desktop/AI
unset N9_ONLY
N9_GLUE=$PWD/n9/pv_glue_n9.py python n9/recheck_n9.py n9/out/race1job.jsonl 0 1 > n9/out/race1job.log 2>&1
echo "race1job exit $?" > n9/out/race1job.end
N9_GLUE=$PWD/e2e/pv_glue.py python n9/recheck_n9.py n9/out/base1job.jsonl 0 1 > n9/out/base1job.log 2>&1
echo "base1job exit $?" > n9/out/base1job.end

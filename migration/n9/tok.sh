cd /c/Users/ilver/Desktop/AI
export N9_ONLY=content-type/isTokenValid
for i in 1 2; do
 N9_GLUE=$PWD/e2e/pv_glue.py python n9/recheck_n9.py n9/out/tok_plain$i.jsonl 0 1 > n9/out/tok_plain$i.log 2>&1
 N9_GLUE=$PWD/n9/pv_glue_n9.py python n9/recheck_n9.py n9/out/tok_race$i.jsonl 0 1 > n9/out/tok_race$i.log 2>&1
done
echo TOKDONE > n9/out/tok.end

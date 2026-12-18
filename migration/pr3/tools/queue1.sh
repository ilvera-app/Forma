#!/bin/bash
# PR3 queue: wait for runA, then official runs of querystringify + jsonpointer, then hand plants + pv4-method plants.
AI=/c/Users/ilver/Desktop/AI
until grep -q ALLDONE $AI/pr3/out/runA.log; do sleep 30; done
bash $AI/pr3/tools/run_libs.sh runB querystringify jsonpointer
H=$AI/pr3/tools/hand.sh
bash $H querystringify decode '["str"]' 'Nul<str>' qs_decode_catch_some qs_decode_rep_plus
bash $H querystringify encode '["str"]' 'Nul<str>' qs_encode_noencode qs_encode_decode
bash $H jsonpointer untilde '["str"]' str jp_untilde_re02 jp_untilde_notest jp_untilde_noglobal jp_untilde_cbtext
bash $H strip-json-comments stripWithWhitespace '["str","num","num"]' str sjc_sww_rep2 sjc_sww_noend sjc_sww_noglobal
cd $AI && INV_SECS=900 EQ_TOTAL=300 RUN_SECS=600 python pr3/tools/plant.py 4 querystringify/decode querystringify/encode jsonpointer/untilde strip-json-comments/stripWithWhitespace fast-diff/diff_commonPrefix > $AI/pr3/out/plants1.log 2>&1
echo QDONE >> $AI/pr3/out/plants1.log

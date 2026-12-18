time: 2026-12-07T18:06:02.324Z
source: agent-a926f0b9afac82d64.jsonl
(helper output, saved verbatim; not owner text)

X1 is NOT finished. This is a partial hand-back; I am not sending a final report yet.

Status: part (a) is done. Part (b) is still running in the background (real pairs, then the control).

PART (a) results (night2/b, strict set)
- The strict set is res.jsonl with the res_strict.jsonl rerun on top. 240 targets, 71 solved by BUILD, 169 unsolved.
- Classes (rules fixed before I looked at examples):
  - A: 16. One memory piece already rebuilds the target, but BUILD did not pick it. 15 of 16 fit all 20 examples, along with 1 to 344 twin pieces. The 20 examples cannot tell the twins apart. One extra judge input would act here; this is not a glue problem.
  - B: 23 (13.6% of unsolved). A near piece exists (at least 0.8 agreement on informative and on all inputs) but is not exact.
  - C: 102. No near piece.
  - D: 28. Target is barely expressible with text inputs: it throws on 90% or more of inputs, has 2 or fewer distinct outputs, or fewer than 10% informative inputs.
- Glue in B, hand-labelled over all 23:
  - 12 other_algorithm_edge: different algorithm on edge cases.
  - 4 post_replace: a text replace after the piece (escape set, quote style).
  - 3 pre_text_edit.
  - 2 predicate_charset.
  - 2 catch_default.
  - No glue is shared by 5 or more targets (the maximum is 4).
- Pass line (a) FAILS: 23 glue-missing targets is 13.6% (under 20%), and no glue is shared by 5 or more. Even adding all 16 of class A gives 39 of 169 = 23%, but A is not glue, so I do not count it.
- Hand check: I read all 23 B and all 16 A. I read 20 of C and 20 of D. The B and C boundary is fuzzy: a few C targets (186 pathcase, 657/291/540/633 the escape-regex family) are close relatives, not unrelated.

PART (b), running
- Real set: 212 separable pairs in the eval half (md5(pkg) mod 2 == 0; 470 pairs, E6 breaker separates 212).
- Method: up to 70 catalogue sites per parent, then all 1-edit and 2-edit mutants. The catalogue is pi's 10 kinds plus return_const, stmt_delete, incdec_flip, bool_flip, arg_swap, regex_flag.
- Stage 1: a mutant must equal the real fix on all of 2,500 probe inputs.
- Stage 2: surviving mutants are re-checked with the full E6 breaker (6 s, 50k inputs).
- Control: parent paired with another pair's fix.

State of the run
- Stage 1 on the real pairs was at about 60 of 212 when I stopped.
- The real check and the control run are queued behind it in one shell chain started with nohup.
- Expected total is about 2 more hours.

Files
- Everything is in C:\Users\ilver\Desktop\AI\fork_az\guided\x1\.
- Part (a): a_classes.py, a_rows.json, a_unsolved.json, a_outputs.json, b_glue_labels.json.
- Part (b) code: run_x1.py, harness_x1.js, mutate_x1.js, verify_x1.py, analyze_b.py.
- Part (b) outputs, when they finish: x1_real.jsonl, x1_real_ver.jsonl, x1_ctrl.jsonl, x1_ctrl_ver.jsonl.

Caveats I will state in the final report
- Pairs with no separating input in the 2,500-input stream (about 26) count as not reached.
- Mutation runs have a 25 s time cap per pair.

Not done yet
- REPORT.md is not written.
- The (b) numbers are not in.
- The (b) hand check of 20 reached and 20 not-reached pairs is not done.

Because this is a partial hand-back, nothing here should be read as the X1 verdict. The (b) result decides whether X1 passes.

Processes I started and still have running: the python run_x1/verify chain and their node children. They are at Idle priority, 1 process at a time. They are not killed yet; I will kill them at the end.

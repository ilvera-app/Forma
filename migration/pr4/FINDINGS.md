# PR4 findings
1. pv4 loop-invariant hole (pv4/inv.py loop_inv): only the item COUNT of old heap objects was checked after a loop step. Demo pr4/demo/loop_heap.py:
   two programs that differ at n=1 (a[0]=i vs a[0]=i+1 in a loop) were judged "equal for all inputs". Fixed by e2e/pv_pr4.py F1 (full content check).
2. pv4 Rust model hole (pv4/rust3.py rmeth): clone()/to_vec()/to_owned() of an array returned the same object. Demo pr4/demo/clone_alias.py:
   model gave 4 items where Rust gives 3. Fixed by F2 (copy).
3. My first F1 version compared z3 term ids; z3 reuses ids of freed terms, so it gave false "heap changed" (content-type isTokenValid lost PROVEN in recheck v1).
   Fixed: compare the terms themselves (kept alive). Lesson: never compare z3 get_id() of terms you do not keep.
4. pv4 with Vec parameters: the 4 length plans (0..3) carry no length literal, so paths of different lengths are compared against each other;
   so a Vec-parameter function could never be BOUNDED/PROVEN there (seen on percentile validateInput).

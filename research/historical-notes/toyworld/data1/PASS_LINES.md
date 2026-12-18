# data1 pass lines (written 2026-11-23 BEFORE the final run; not to be changed afterwards)

Final run = `sh run.sh final` (see FORMAT.md). Train: 16 shards, seeds 1000..1015, program sizes 3-25, 15,500 records each (248,000 total).
Test (held out): 16 shards, seeds 9000..9015 (different seeds, nothing shared), program sizes 26-40 (all bigger than any train program), 1,250 records each (20,000 total).
Dev runs before this (seeds 1, 2, 3, 5, 777; about 1,500-4,000 records each) were used only to find speed and bugs. Dev speed seen: 190-260 records/s per process on sizes 3-25, 26 records/s on sizes 26-40.

Words: "record" = one node of one program (wish at the node + split label). "Failure" = a record that the check does not accept.

1. SPLIT CHECK: 0 failures. Every record of train and test replays (all non-forward child wishes, witnesses drawn at random, 3 tries, composed with the node's other parts, must give the parent wish exactly).
   It must hold twice: inside the generator (on the written line) AND in verify.ts (re-read from the files, different random seed). Both 0.
2. EVALUATORS: 0 disagreements. Evaluator A (hand-written meaning) and evaluator B (printed JavaScript, run by node) both give the wish outputs for every record, and agree on every program input.
   Counts evalAFail, evalBFail, progAB all 0 in verify.ts; evalBFail 0 in the generator; the fast dead-part code disagrees with evalA on 0 kept programs (fastDisagree = 0).
3. SIZE: train >= 200,000 records; test >= 20,000 records; train program sizes all within 3-25; test program sizes all within 26-40; test seeds not equal to any train seed.
4. SPEED: generator >= 100 records per second per process on the train shards (records / total shard time, all 16 shards), and every train shard >= 60 records per second.
5. NO DEAD PARTS: the slow dead-part check (evalA only, independent of the fast code) finds 0 dead parts in the sampled programs (every 10th program of every train and test shard; at least 1,500 programs).
6. MUST-FAIL CONTROLS (control.ts, BADRULE run): C1 swapped child entries caught >= 99%; C2 changed wish output caught >= 90% by evaluator A and by evaluator B (not caught = changes that do nothing, like NaN+1);
   C3 wrong idea name caught 100%; C4 planted dead parts: fast check right 4/4 and slow check right 4/4; BADRULE=1 generator run gives > 0 split-check failures.
7. LIMITS: data on disk < 3 GB; total CPU (generator + verify + ambiguity + stats, all processes added up) < 60 minutes.
8. [hypothesis, may fail] COVERAGE: each of the 31 ideas appears at least 100 times in train.
9. [hypothesis, may fail] ENUMERATOR SANITY for the ambiguity count: on a sample of 3,000 train records of size <= 5, the enumerator finds the true top idea again in >= 95% of them.
10. [report only, no line] duplicates of wishes, ambiguous labels, records per second, output MB per million records, size and idea distributions, share of child wishes exact / symbolic / forward-only, train/test wish overlap.

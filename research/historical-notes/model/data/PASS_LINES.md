# M7 pass lines (written BEFORE the final runs and before any held-out number of the head; never changed after)

## Part A: data engine
- A1 SIZE: Part A (new graphs, train + held-out) has >= 20,000 concepts, every graph re-realised exactly (verify2.ts re-run on the written files: 0 failures), and the train part is >= 10x the concepts of the old train sets (spec toy+long30+long100+real+eff train, counted from the files).
- A2 NEW BEHAVIOUR: >= 3,000 distinct behaviour fingerprints of ROOT functions, none equal to a fingerprint of the old data (data1 programs, long2 repos used before); no fingerprint shared between train and held-out.
- A3 VARIETY: >= 25 of the 30 core ideas each occur >= 100 times in the new set; >= 8% of concepts are calls (reuse of helper functions); >= 1,500 concepts are library-concept instances (self-play); >= 20% of concepts are in graphs with >= 3 functions.
- A4 EVERY concept carries mined statements + an aimed table (checked by count: 0 concepts without a table).
- Diversity is also REPORTED (not a pass line): distinct fingerprints, op entropy, depth/size distribution, signature classes, vs the old sets.

## Part B: generative child-spec head
Test set "H" = Part A held-out items + model/spec held-out (toy, long30, long100) items, same item rule as thinker1 (op does not bind a variable, children share the parent scope, >= 5 table rows). Strata: "small" = every child <= 4 nodes (thinker1's stratum), "all".
Old bank = thinker1 tab/cols.ts bank (<= 3-node columns + prefix/suffix of the result), built by the same code on the same items.
- B1 COMPOSES (checked): on stratum "small" of H, the head's best checked proposal (<= 81 combinations, in score order) composes to the parent on ALL table rows in >= 60% of items.
- B2 BEYOND THE BANK: among children whose true column is NOT in the old bank (stratum "all" of H), >= 20% have their exact true column among the head's top-20 generated columns for that child.
- B3 VS BANK RANKER: on stratum "small" of H, head top-1 unchecked "composes" >= 54.2% (thinker1's 49.2% + 5 points) AND head exact (every child column = the true column, top-1) >= 41.9%+5 = 46.9%.
- B4 NO WRONG ACCEPTED: 0 accepted child specs that fail composition (accepted = passes the check; re-checked by an independent evaluator run), and a control (proposals with columns shuffled) is accepted in 0 cases.
- B5 ABLATION (reported, pass line): the learned head beats the same search with uniform costs (no learning) by >= 3 points on B1 stratum.
Failures are reported as failures.

## Clarifications added BEFORE any held-out run of the head (thresholds above are unchanged)
- C1 NO COPIES: a proposed child column that is identical to the parent's own result column is excluded from every list (head and bank baseline alike). Reason: "if(c, res, res)" or "lcat(prefix 0, res)" compose to the parent but make no progress (found in a development run on a TRAIN shard: with copies allowed, a no-learning search "composed" 54% of big items for this reason).
- C2 "old train set" for A1 = the concepts of spec toy+long30+long100+real+eff train + thinker1 long30x+long100x train, counted from the files by stats2.ts (11,192), so the 10x line is 111,920 train concepts.
- C3 B3 "head" = the full head (stage 1 token model + stage 2 value-aware reranker, both trained only on Part A train graphs); B5 compares stage 1 + stage 2 with the same search with uniform costs and no reranker.
- C4 Thinker1's published numbers (41.9 / 49.2 / 60.2) were measured on another held-out mix (with long30x/long100x). On OUR items the old-bank baseline is re-measured by the same code path (bank ranked by frequency of (op, slot, description) learned on train items, no copies). B3 is judged against thinker1's published numbers as written; the re-measured bank baseline is reported next to it.

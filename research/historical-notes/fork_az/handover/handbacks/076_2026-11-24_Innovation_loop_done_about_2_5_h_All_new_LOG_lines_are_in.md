time: 2026-11-24T02:09:18.099Z
source: agent-a9de66cee7daf7656.jsonl
(helper output, saved verbatim; not owner text)

Innovation loop done (about 2.5 h). All new LOG lines are in model/innov/LOG.md (E27, E28, E28b, E29, E29b, E29c, E30). Code and logs are in model/innov: e26.ts (edited), e28dump.ts, e28.py, e28_w.json, e28b.ts, e29.ts, e27_*, e28b_*, e29*_ logs.

New LOG lines, short form:
- E27 (KEEP, strong): E26 with 10 counter-example rounds and up to 30 wrong rows kept per round (env ROUNDS=10 CEXN=30). Full 164 test programs: built 56/164 (34%), all 56 correct, 0 WRONG. Prog 580 is now built and correct. Prog 512 stays unbuilt, which is an honest "can not" instead of a wrong answer. The 2 WRONG in E26 were only the loop stopping too early. I did not add edge1-style aimed questions to the pool.
- E28 (static, KEEP): learned if-condition ranker. Numpy MLP, 398 train if-nodes, tested on 178 test if-nodes. The true condition lands in the top 15 for 75% of nodes, against 41% for the hand score. For big if-subtrees it is 63% against 27%. A version with only balance, size and op features already gets 60%. So most of the gain is the toy generator's habits (which ops, sizes and balance its conditions have). On real code it is untested and probably much smaller.
- E28b (DROP as placed): the learned ranker plugged into the search (LG=15). It built exactly the same 56/164 programs as the hand gate (0 wrong). It was slower: 1728 s against 1444 s. The hand gate already puts the true condition in its top 15 where it matters. This is the same result as E20: an accurate ranker does not move the search result.
- E29 (KEEP, positive): numeric add/sub/mul gate (NK=40). Only the candidates whose child table is simplest (fewest distinct values) get the recursive solve. Result: 58/164, 0 wrong, 25% less CPU (1086 s against 1444 s). No learning needed.
- E29b (KEEP, strong): NK=20 plus depth 6 gives 63/164 (38%), all correct, 0 wrong, 1558 s CPU.
- E29c (KEEP, flat): NK=12, IFK=12, depth 7 gives 64/164 (39%), all correct, 0 wrong, 1650 s CPU.
- E30 (DROP): the 180 real functions are 165 num->num, with no list inputs. 163 of them are "x + constant" wrappers. List-homomorphism laws (E25) cannot be tested on them, and the numeric laws (monotone, f(x+c)=f(x)+c) are already mined by mine.ts. Real list/map code is needed to test the law idea at all.
- E31 (wild idea): not run.

Top 3:
1. Best no-oracle toy setting now: branches-first + condition gate K=15 + numeric gate NK=20 + depth 6 + 10 counter-example rounds. It builds 63/164 (38%) of the big programs (size 26-40), all correct, 0 wrong, at about the same CPU as E26 (24% before the gates). Depth 7 with tighter gates reaches 64. The cheap gates turn saved time into depth. The "never accept a build until a fresh-row round passes" loop makes it "just correct".
2. Accurate learned rankers (E20, E28b) do not help once a cheap hand gate is in place. The simple "child table is simple" and "branches are explained" signals give the speed. Do not spend more effort on learned rankers for toy search unless real data shows hand scores fail.
3. The remaining ~100 unbuilt programs are limited by rule gaps (lget, sat, floor, div and similar, from E19) and by the real-code gap. The real 180 set is too trivial to test laws or rankers. The most useful next step is a real list/map code set, or adding inverse rules for lget/sat/floor/div.

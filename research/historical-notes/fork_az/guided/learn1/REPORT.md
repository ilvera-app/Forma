# LEARN1 report (2026-12-08). Short and plain.
Pass lines were written first: PASS_LINES.md. All numbers held-out. One seed unless said.

## Verdict
Training on a landscape of many different programs with the same behaviour works in the EXACT world. It does NOT fix SEE1's real-data failure: real retrieval and the real picker still FAIL. A small real gain (the guesser) comes from longer exec training alone, not from the landscape.

## Part E exact boolean world (400 unseen behaviours, larger programs). MRR deepL / bank / algo
untrained .024/.187/.050; root table only .264/.597/.187; +trace .335/.728/.258; +contrastive .431/.710/.270; full (+cost, cheaper-of-two, masked subtree) .410/.707/.243; shuffled labels .038/.205/.058; shallow twins .039/.445/.060; random-structure variants .222/.833/.316.
4000 steps: root .406/.710/.287; trace only .675/.878/.510; trace+contrastive .674/.820/.382; full .625/.810/.363; shallow .056/.472/.055; random-structure .349/.886/.417.
E1 PASS (full - root +0.219 [0.175,0.261]) but the gain is the TRACE; at convergence trace-only >= every richer mix (full - trace-only -0.05 [-0.09,-0.01]).
E2: deep beats shallow twins hugely (+0.57 deepL); vs random-structure variants deep wins big deep test (+0.28), loses on small natural (-0.08) and algo1 (-0.05).
E3 variants per behaviour K=1/3/10/30 (400 behaviours): deep .067/.069/.323/.442; shallow .067/.042/.037/.038. Equal total 4000: .080/.239/.323/.302. Rise then plateau, not exponential.
E4 shuffled at chance PASS. Audit: 118,773 variants re-checked, 0 wrong.
## Part R real code
R1 FAIL (Z MRR .03-.10 vs words .329). R2 FAIL (any vector, even untrained/shuffled, adds +0.01-0.07 to raw: tie-breaking). R4 picker FAIL (T1 tie-break by embedding 36.8-38.1 vs shortest 39.2; T2 9.2-10.4 vs 10.3). R3 guesser: exec-only 3 seeds throws +.042/+.052/+.017, ident +.024/+.026/+.012 over best baseline (2 of 3 seeds pass); landscape pretrain same; shuffled landscape control same. R5 not run.
## Answer
NO: deep variants do not fix SEE1 on real code. Full details in the hand-back; tables in tables_E.txt, table_L.txt, cmp_L.txt, real_table.txt.

# innov3 (model track): 9 quick experiments on the concept/proof model (2026-11-23 night)
(Written by the innovation helper; saved by the main session. Toy random trees or small spec/out graphs: check examples before trusting.)
- E1 ~1.7 statements kill 71-77% of single-edit mutants, flat from 4 to 40 nodes; statements alone do not pin a function: tables needed too.
- E1b rare-branch mutants: statements kill 42-55%; random table cases needed jump to 24-214.
- E8 AIMED table cases (inputs that flip a comparison/if): cases needed 121 -> 17 (size 6-15), 85 -> 11 (16-40); little help at 41+.
- E2 cutting only at decisions gives uneven pieces: needs a size cap too.
- E3 denoising: a MIX (scatter drop + subtree drop + blur) matches every specialist; single-type training transfers badly.
- E4 one parallel round = 100 sequential steps on toy (independent masks; re-test on real graphs).
- E5 69% of synthetic programs share a repeated sub-concept; real180 too tiny to tell.
- E6 statement text predicts the realising op 71% (baseline 10%) but never "call a known concept": needs a REUSE head.
- E7 47-58% of parent statements are copied from a child (mostly "never fails").
Top 3: checker chooses AIMED table cases; separate REALISE and REUSE heads; train on a damage MIX and decode a level in one parallel round.

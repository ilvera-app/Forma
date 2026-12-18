time: 2026-11-23T18:01:10.143Z
source: agent-a13d0f2ab1e094e65.jsonl
(helper output, saved verbatim; not owner text)

# layers1: layers of proof (Test A and Test B), 2026-11-23

## Summary
1. `check.py` ends with SUMMARY PASS. It takes about 165 s on 2 Lean processes. All pass lines A1-A4 and B1-B4 hold.
2. A layer is a set of boxes. A box has a contract: an optional LEN fact plus a value TABLE on 3 sample inputs. Boxes link to the boxes they use.
3. Three layers. L2 is every node a box, proved from the Lean model Ieee.ops by one rule each. L1 is regions of about sqrt(n) nodes. L0 is the whole program. Each cut is a Lean theorem "small boxes imply the big box".
4. Test A: 20 programs, sizes 5-30. All 20 accepted: 0 errors, 0 sorry, 0 axiom declarations, standard axioms only (20/20 prints).
5. 166 broken cuts in 9 kinds: 166/166 rejected, 0 wrong accepts, 0 errors outside the broken theorems. Detail on one earlier run in item 9.
6. Locality: the median L2 box time is 0.53 ms (size <= 12) vs 0.61 ms (size >= 21), ratio 1.15. L1 box time grows slowly (about 1 ms to 3 ms) because regions grow like sqrt(n).
7. Test B: 10 planted faults. All 10 rejected by Lean, all stuck boxes found, all 10 repaired by going up. Re-proved theorems were 3-11 of 17-30 per program, and 0 changed outside the branch. Final programs equal the old ones on 200/200 inputs, and Lean proved `Eqv OP new old` for all 10.
8. Easy and automatic: tables for any idea, universal length facts for list and string builders, all cut proofs. Hand work: sortedness, permutation, "for all x, f x = g x" (not attempted). Section "Limits" says what these results do not show.
9. First full run: A3 FAIL, 164/166. Two accepted mutants were "same proof" cases, not wrong accepts: a swap of two children with equal values, and an assumed contract that was equal to the real one. I changed only the mutant generator to skip such cases (A3 allows this) and re-ran everything. All pass lines are unchanged. The first run is in the report so it is not hidden.
10. All numbers come from scripts that can be wrong. The Lean checks are what decide. I looked at generated Lean (p3 below) and at the repair traces.

## The layer format
- Program = tree of nodes, one per core idea (Lean `Expr`). Node `i` has a Lean def `n<i>`.
- Contract `c<i>` = `LenIs n<i> c refs ∧ eval OP n<i> en_k = v_k ∧ ...`
  - The table entries are every (environment, value) the old program shows at that node on the 3 samples (2 tame, 1 edge-heavy with NaN/Inf/-0). They come from running the old program (evaluator A).
  - LEN says `len(out) = c + sum of lengths of named variables`. It exists only for list and string builders: var, strLit, nil, cons, lcat, cat, map.
- Box = region of nodes. Cut theorem = hypotheses (the contracts of the boxes it uses) and one conclusion (its own contract).
- Rule library `LayerLib.lean`: 57 theorems, 0 sorry. One rule per core idea (`r_add`, `r_map` and so on) and the LEN rules `rl_*`. Binders (map, filter, fold, let) use `F2` / `FC` chains of per-element facts.
- Chain for each program:
  - L2: `l2_i : loc_i`, with `loc_i = c_kid1 → c_kid2 → c_i`. Leaves need no hypothesis.
  - L1: `l1_r (h_a : loc_a) ... : locR_r`. This is the cut of a region into its node theorems.
  - L0: `cut0 (R_a : locR_a) ... : c_root`. This is the top cut over the regions. Then `theorem program : c_root := cut0 (l1_.. l2_..) ...`.
- Full chain, program 3 (`getB(mkRec(n, s)) :: s :: []`, 8 nodes). Its checked file is `gen/A/all_good.lean`, namespace P3; here is the tail:
  ```
  abbrev c0 : Prop := LenIs n0 2 [] ∧ eval OP n0 en0 = ([[98,45,97],[98,45,97]] : Val D (Ty.list Ty.str)) ∧ ... (3 samples)
  abbrev c1 : Prop := eval OP n1 en0 = ([98,45,97] : Val D Ty.str) ∧ ...      -- n1 = getB n2
  abbrev loc0 : Prop := c1 → c5 → c0          abbrev loc1 : Prop := c2 → c1
  abbrev locR0 : Prop := c2 → c5 → c0         -- region 0 = {n0, n1}; its frontier boxes are n2 and n5
  theorem l2_0 : loc0 := fun ⟨k0_0,k0_1,k0_2⟩ ⟨k1_L,k1_1,k1_2,k1_3⟩ => ⟨rl_cons k1_L, r_cons k0_0 k1_1 (by decide +kernel), ...⟩
  theorem l2_1 : loc1 := fun ⟨k0_0,k0_1,k0_2⟩ => ⟨r_getB k0_0 (by decide +kernel), ...⟩
  theorem l1_0 (h0 : loc0) (h1 : loc1) : locR0 := fun f2 f5 => (h0 (h1 f2) f5)
  theorem cut0 (R0 : locR0) (R2 : locR2) (R5 : locR5) : c0 := (R0 R2 R5)
  theorem program : c0 := cut0 (l1_0 l2_0 l2_1) (l1_2 l2_2 l2_3 l2_4) (l1_5 l2_5 l2_6 l2_7)
  ```
  `#print axioms program` gives `[propext, Classical.choice, Quot.sound]`.
- Syntax is only printed by the node defs and `show`. No program text is parsed by Lean.

## Tables
Test A, proof size and Lean time per theorem (microseconds, from `timed` wrappers; the first lines are examples):

| prog (nodes) | regions | chars L2 / L1 / L0 | median L2 us | median L1 us | layered total us | mono (kernel runs whole program) us |
|---|---|---|---|---|---|---|
| p0 (5) | 2 | 585 / 138 / 121 | 693 | 3966 | 15221 | 13319 |
| p6 (12) | 4 | 1475 / 315 / 204 | 529 | 1418 | 21481 | 12415 |
| p13 (21) | 3 | 1568 / 458 / 239 | 596 | 2145 | 27698 | 20501 |
| p19 (30) | 5 | 3635 / 705 / 349 | 674 | 3383 | 60837 | 17583 |

- All 20 rows are printed by `check.py`.
- Proof text grows about linearly with size. L1 and L0 are small next to L2.
- The mono baseline is a single `decide +kernel` of the root table entries. It also stays cheap at these sizes (10-50 ms, noisy), so this test does NOT show layering beating a whole-program check. It shows the layered cost per box stays flat. Layered total time is a bit higher than mono at these sizes.

Broken cuts, Test A (166 generated; each kind rejected 20/20 except where noted): wrong (weakened) child contract 20, missing child 20, swapped link 20, wrong parent value 20, wrong rule 13, region cut missing a node 20, region cut with a swapped link 13, region cut with a wrong child contract 20, top cut missing a region 20.

Test B (one fault each):

| fault | planted in | repaired by | re-proved / total theorems |
|---|---|---|---|
| W1 weak child contract (x3, sizes 12,14,15) | child box drops its last table entry | C1: re-derive the branch contracts from the old behaviour | 5/17, 5/19, 5/18 |
| W3 wrong parent contract (x2, sizes 17,19) | box claims a wrong value / length one too long | C1 | 5/22, 3/24 |
| W2 wrong implementation (x3, sizes 18,19,23) | a literal or an op (mul to add) | C3: other implementation of the stuck box | 3/23, 3/24, 3/28 |
| W4 broken cut (x2, sizes 23,25) | region theorem lacks a hypothesis | C2: re-cut the branch (size 6 still failed in Lean, size 4 passed) | 10/27, 11/30 |

- C1 is re-derived contracts, C2 a re-cut of the branch, C3 a different implementation of the stuck node.
- The cheap data check ran before Lean. It rejected one wrong candidate (`sub` instead of `mul`), without using Lean. A candidate that changes nothing is skipped.
- "Re-proved" = theorems whose text, or the text of the contracts and node defs they name, changed, plus theorems of failed tries.
- The program-assembly theorem is excluded from the count. It is checked in the final full compile.

## Pass lines (PASS_LINES.md, written before the final runs, unchanged)
- A1 20/20 accepted, 0 sorry, standard axioms: PASS.
- A2 table values equal evaluator A and printed JS (0 mismatches); sizes 5..30: PASS.
- A3 at least 20 broken cuts, at least 6 kinds, all rejected, 0 errors outside: PASS (166/166, 9 kinds).
- A4 locality ratio <= 2.0: PASS (1.15).
- B1 10/10 planted rejected in round 0; B2 10/10 stuck box inside the planted branch; B3 10/10 repaired, 0 outside changes, 0 < re-proved < total; B4 200/200 behaviour match plus the Lean certificate: all PASS.

## Limits
- Contracts are sample tables plus an optional length fact. This anchors behaviour on 3 inputs only (not "for all inputs"). A top contract is not blurry in the owner's sense; it is just loose beyond the samples.
- The cuts follow the program tree. Scripts only split the old tree into regions; nothing here chooses a new design.
- The first Test A run had 2 accepted mutants (see item 9). That showed a generator bug, not a Lean bug.
- Because the unit proofs are table facts that the kernel recomputes, the Lean model `Ieee.ops` is trusted. Model = JS only by earlier tests. Any model or JS mismatch would show as a rejected program; none appeared.
- Test B "only the branch is re-checked" is by text fingerprints, plus Lean on only those theorems. Cut theorems state their hypotheses abstractly, so they check alone. Final acceptance is a full compile.
- The cert `Eqv OP new old` is proved by `rfl` because the repaired tree equals the old tree. The real equivalence prover was not used.
- Stuck-box finding is deterministic from which theorems fail. The candidate lists are scripted, not learned.
- The mono baseline does not show the layered approach winning, only that per-box cost stays flat. The programs are small.

## Easy vs hand work, and what a learned proposer must output
- Automatic and easy: value tables for any idea and type (including NaN, -0, strings, records), LEN facts for cons, lcat, cat, map, var, literals, all cut proofs (term built from rules), and broken-cut rejection.
- Needed hand work: the rule library (57 theorems), the contract format, and the rules for `and`/`or`/`ite` laziness. Not attempted: sorted, permutation, "for all x, f x = g x", LEN for filter, slice, ite, let.
- A learned proposer would have to output, per box:
  - (a) which nodes form the region, and the cut points;
  - (b) a contract for each child (which table entries, which LEN fact);
  - (c) a new implementation for a stuck box.
- Lean then checks. In the test the stuck theorem name told the repair where to go up, and the cheap data check removed bad candidates before Lean.

## Files and re-run
All files are in `C:\Users\ilver\Desktop\AI\work\layers1\`:
- `PASS_LINES.md`
- `LayerLib.lean` / `LayerLib.olean` (rules)
- `layers.ts` (tree, tables, LEN, regions, Lean text)
- `runA.ts` (Test A files and broken cuts)
- `runB.ts` (Test B rounds, runs Lean itself)
- `lrun.py`, `check.py`, `check.log` (last run, SUMMARY PASS)
- `gen/A/` (all_good.lean, all_bad0..6.lean, all_mono.lean, manifest.json)
- `gen/B/` (round0..N.lean, final.lean, result.json)

Re-run: `"$LOCALAPPDATA/Programs/Python/Python312/python.exe" check.py` (about 3 min, at most 2 Lean processes at a time). It needs `NODE_PATH=...\tsmeasure\tools\node_modules`, which check.py sets itself. Nothing outside `work/layers1` was edited, and `worldmodel/Kernel.lean` is unchanged (sha a109d06941d54fd4). My processes have finished. The `node.exe` processes still running on the machine are not mine.

time: 2026-11-23T02:28:43.861Z
source: agent-a3e281219038877cc.jsonl
(helper output, saved verbatim; not owner text)

REPORT: the number facts proven from a concrete IEEE binary64 model (work/ieee_lean)

SUMMARY (10 lines)
1. I built one concrete model of binary64 doubles in core Lean: NaN, +Inf, -Inf, and finite numbers with a sign. +0 and -0 are included. Rounding is real round-to-nearest-even with overflow to Inf. No Mathlib, no new axioms, no Float in the proofs.
2. EqIEEE.lean has 48 facts, not 52. The "52" in REPORT.md is a miscount; `grep -c "^abbrev F_"` gives 48.
3. 41 of the 48 are PROVEN as stated, from the model alone. No extra rounding assumption is left.
4. 7 of the 48 are FALSE for real doubles as stated. I proved each is false with a concrete example. Six are only true for lengths below 2^53 (the cases are in the table).
5. For those 7 I proved corrected versions: 6 for numbers below 2^53, 1 for truncated values only. The rules in equiv1 use them only in those ranges. The fixed forms are G_ofNatAdd, G_ofNatLt, G_ofNatEq, G_ltOfNatInf, G_eqOfNatInf, G_cutNat and S_satNegTrunc.
6. All of it holds in ONE model (`Ieee.ops`, a NumOps D). Theorem `all_hold` bundles it, and the model has a hypothesis-free instance, so the facts are consistent.
7. Nothing is NOT DONE. No leftover rounding assumptions: rounding is concrete, and the rounding properties are proven lemmas.
8. Audit: 126 theorems, 0 errors, 0 sorry, 0 axiom declarations, 126 of 126 axiom prints within {propext, Classical.choice, Quot.sound}, 11 of 11 must-fail controls fail, kernel sha unchanged.
9. Extra test, not a proof: the model equals the hardware Float on 30000 random pairs x 10 operations (300000 checks), 0 mismatches. A deliberately wrong comparison is caught (1393 mismatches).
10. Re-run: `check.py` with the real Python, about 96 s. It printed SUMMARY PASS.

THE MODEL (IeeeDef.lean)
- A finite double is (sign, significand m < 2^53, exponent e), counted in ticks of 2^-1074. It is valid when e = 0 or m >= 2^52, and e <= 2045.
- Zero is m=0, e=0 with a sign, so +0 and -0 both exist. The type is `D`, with NaN, Inf s and a finite constructor carrying a validity proof.
- Exact results come from integer arithmetic on ticks.
  - Add and sub are exact in ticks. The sum 0 gets sign - only when both zeros are -0. x + -x gives +0.
  - Mul and div are exact rationals in ticks.
  - Mod is exact fmod.
- `roundMag s N D` rounds the positive rational N/D, in ticks, to nearest with ties to even. It picks the binade with Nat.log2 and handles the carry into the next binade. Anything outside range becomes Inf.
- Special rules are written out: Inf-Inf is NaN, 0*Inf is NaN, 0/0 is NaN, x/0 is Inf, Inf/Inf is NaN.
- Also defined: floor, trunc, order (lt, le, eq, false on NaN), ofNat, toNat?, satIdx and cut.
- `ops : NumOps D` plugs all of it into the NumOps structure from EqModel.lean.
- The model is hand-written, so I tested it. It matches Lean's hardware Float on add, sub, mul, div, floor, trunc, neg, lt, le and eq for random bit patterns, including subnormals, huge numbers, NaN and Inf. That is a test, not a proof. Mod, toNat?, satIdx and cut are NOT covered by this test; cut and satIdx are my own reading of JS, as in the old model.

FACT TABLE (48 facts)
PROVEN from the model, no assumption (41), with the key lemma used.

Free of rounding (exact-value or sign arguments only):
- F_addComm, F_mulComm, F_negNeg, F_subAddNeg (rfl, sub is defined as add of neg), F_eqComm
- F_ltSelf, F_ltNaNR, F_ltNaNL, F_eqNaNR, F_eqNaNL, F_ltNeg, F_eqNeg, F_leDef
- F_negMul, F_negDivL, F_negDivR (rounding is symmetric in sign)
- F_ofNatZero, F_ofNatOne
- F_cutZero, F_cutNZero, F_cutInf
- F_eqNZero (both zeros compare equal)

Proven using "rounding a valid double gives itself" (`round_rep`):
- F_mulOne, F_mulNegOne, F_divOne, F_divNegOne
- F_addNZero, F_subZero (the -0 case is handled)

Proven using `roundMag` scaling (`round_scale`) plus `round_rep`:
- F_addSelf

Proven using the floor and trunc lemmas (`floor_fin`, `trunc_fin`: floor and trunc of a double are exact doubles) and `round_mult` (the rounded value of a whole number is a whole number):
- F_floorFloor, F_floorNat (for ALL n), F_floorNegOne
- F_cutTrunc, F_satTrunc
- F_ltOfNatNonpos, F_ltInfOfNat, F_ltNegOfNat (all n)
- F_ltOfNatCeil, F_ltFloorOfNat (these use the ceil/floor arithmetic lemmas)
- F_eqOfNatNonWhole, F_eqOfNatNeg

FALSE as stated, with a proved counterexample, and PROVEN in a corrected form (7):

| Fact as stated | Counterexample (in `Ieee.*_false`) | Proven instead |
|---|---|---|
| F_ofNatAdd | a = 2^53+1, b = 1 | G_ofNatAdd: a, b < 2^53 |
| F_ofNatLt | a = 2^53, b = 2^53+1 | G_ofNatLt: a, b < 2^53 |
| F_ofNatEq | a = 2^53, b = 2^53+1 | G_ofNatEq: a, b < 2^53 |
| F_ltOfNatInf | n = 2^1024 (ofNat gives Inf) | G_ltOfNatInf: n < 2^53 |
| F_eqOfNatInf | n = 2^1024 | G_eqOfNatInf: n < 2^53 |
| F_cutNat | n = 2^53+1 | G_cutNat: n < 2^53 |
| F_satNeg | x = -0.5: lt x zero is true, but charAt index = 0 (matches JS) | S_satNegTrunc: lt (trunc x) zero = true gives satIdx (trunc x) = none |

The rule `sat_lit_neg` only uses F_satNeg on trunc c, so S_satNegTrunc is enough for it. All the other rules use these facts only on lengths of real strings and lists, far below 2^53. I did NOT edit EqIEEE.lean. Switching the rules to the bounded facts needs a "lengths < 2^53" hypothesis in the old model. That is the next step, and I have not done it.

NOT DONE: none.

REMAINING ASSUMPTIONS
- None inside the model. Everything is a theorem.
- Outside the model: the model is hand-written. The fit to IEEE is tested against hardware Float, not proven. The fit of cut and satIdx to JS is my reading.
- The 6 facts that are false as stated mean the old rules need a "length < 2^53" side condition.

AUDIT COUNTS (check.py)
- Kernel sha a109d06941d54fd4: PASS (unchanged).
- 9 files compile: 0 errors, 0 sorry, 0 axiom declarations.
- 126 theorems, 126 axiom prints, 0 non-standard. This includes the `decide +kernel` proofs, which add no axioms.
- 11 must-fail controls (CtlIeee.lean), all fail, 0 errors outside blocks:
  - addition associative
  - x + (+0) = x
  - x * 0 = 0
  - x === x for NaN
  - unbounded ofNat addition fact
  - F_satNeg as stated
  - x <= x for NaN
  - mul distributes over add
  - neg x = 0 - x
  - ofNat(n+1) = ofNat n + 1 with no bound
  - floor = trunc

LIMITS
- The model match to real doubles is tested (300000 checks, 0 mismatches), not proven.
- Mod, toNat?, satIdx and cut have no fact about them and are not covered by the Float test.
- The old Lean model of the rules (EqIEEE.lean) is unchanged.
- I did not re-run work/equiv_lean/check.py. check.py here reads the existing equiv_lean .olean files and does not rebuild them. Nothing outside work/ieee_lean was edited.
- One control (CTL10) fails with a recursion-depth error, not an arithmetic error. It still fails as required.

FILES (all in C:\Users\ilver\Desktop\AI\work\ieee_lean)
- IeeeDef.lean: the model and the `ops` operations.
- IeeeEasy.lean: comm, neg, compare facts.
- IeeeRound.lean: rounding lemmas (round_rep, round_exact, round_int, round_mult, rm_cases).
- IeeeFloor.lean: floor and trunc are exact.
- IeeeFacts1.lean: the NumOps instance `ops` and the sign facts.
- IeeeFacts2.lean: add and x+x.
- IeeeFacts3.lean: floor and ofNat order facts.
- IeeeFacts4.lean: cut and sat facts, bounded versions and the 7 counterexamples.
- IeeeAll.lean: `all_hold`, `seven_false`, and six rules of equiv1 in the model with no hypotheses.
- CtlIeee.lean: the controls.
- TestFloat.lean: the Float test.
- check.py: the check script; it generates CheckIeee.lean.

RE-RUN
`cd C:\Users\ilver\Desktop\AI\work\ieee_lean`, then run `check.py` with `%LOCALAPPDATA%\Programs\Python\Python312\python.exe`. It takes about 96 s. It last printed SUMMARY PASS.

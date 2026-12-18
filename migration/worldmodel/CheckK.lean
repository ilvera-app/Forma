import Arith
open Kernel Arith

-- POSITIVE 1: axioms under the kernel's theorems and the arithmetic language
#print axioms Kernel.eval_subst
#print axioms Kernel.beq_eq
#print axioms Kernel.replaceAt_eval
#print axioms Kernel.checkStep_sound
#print axioms Kernel.checkTrace_sound
#print axioms Kernel.checkEq_sound
#print axioms Arith.check_sound
#print axioms Arith.foldAdd
#print axioms Arith.foldMul
#print axioms Arith.distrib

-- POSITIVE 2: a real derivation, accepted by the kernel code AS EVALUATED BY LEAN'S OWN KERNEL
-- (so the running program and the proven program are checked against each other on this case).
def t1 : T := mul (v 0) (add (v 1) (lit 0))
def t2 : T := mul (v 0) (v 1)
example : check t1 t2 [⟨2, true, [v 1], [1]⟩] = true := by decide
-- constant folding with its running side check: 2 + 3 becomes 5
example : check (add (lit 2) (lit 3)) (lit 5) [⟨10, true, [lit 2, lit 3, lit 5], []⟩] = true := by decide
-- distribute, then fold: 2 * (3 + 4)  ->  2*3 + 2*4  ->  6 + 8  ->  14   (four steps, accepted)
def steps14 : List (Step Op) :=
    [⟨7, true, [lit 2, lit 3, lit 4], []⟩,
     ⟨11, true, [lit 2, lit 3, lit 6], [0]⟩,
     ⟨11, true, [lit 2, lit 4, lit 8], [1]⟩,
     ⟨10, true, [lit 6, lit 8, lit 14], []⟩]
example : check (mul (lit 2) (add (lit 3) (lit 4))) (lit 14) steps14 = true := by decide
-- the same derivation with one wrong number (15 instead of 14) is refused
example : check (mul (lit 2) (add (lit 3) (lit 4))) (lit 15) steps14 = false := by decide
-- and with a wrong sum inside a step (6 + 8 = 15) is refused too
example : check (mul (lit 2) (add (lit 3) (lit 4))) (lit 15)
    [⟨7, true, [lit 2, lit 3, lit 4], []⟩,
     ⟨11, true, [lit 2, lit 3, lit 6], [0]⟩,
     ⟨11, true, [lit 2, lit 4, lit 8], [1]⟩,
     ⟨10, true, [lit 6, lit 8, lit 15], []⟩] = false := by decide

-- POSITIVE 3: the checks in the kernel are all NEEDED.  For each check we build a kernel WITHOUT it and
-- PROVE that it accepts a false claim.
namespace Weak

/-- the claim the real kernel proves for one step -/
def StepClaim (f : T → Step Op → Option T) : Prop :=
  ∀ t t' st, f t st = some t' → ∀ ρ : Nat → Int, eval I ρ t' = eval I ρ t

theorem real_step : StepClaim (checkStep Th rules) :=
  fun t t' st h ρ => checkStep_sound Th rules t t' st h ρ trivial

/-- W1: the check "the term at the place really is the rule's left side" is left out. -/
def stepNoMatch (t : T) (st : Step Op) : Option T :=
  match rules[st.rule]? with
  | none => none
  | some r =>
    let b := if st.fwd then r.rhs else r.lhs
    if r.chk st.σ then replaceAt t st.path (subst (sub st.σ) b) else none

theorem noMatch_unsound : ¬ StepClaim stepNoMatch := by
  intro h
  have := h (mul (v 0) (v 1)) (v 0) ⟨2, true, [v 0], []⟩ (by rfl) (fun i => if i = 0 then 2 else 3)
  simp [ev_mul, ev_var] at this

/-- W2: the running side check of the rule (`chk`) is left out. -/
def stepNoChk (t : T) (st : Step Op) : Option T :=
  match rules[st.rule]? with
  | none => none
  | some r =>
    let a := if st.fwd then r.lhs else r.rhs
    let b := if st.fwd then r.rhs else r.lhs
    match getAt t st.path with
    | none => none
    | some u => if Kernel.beq u (subst (sub st.σ) a) then replaceAt t st.path (subst (sub st.σ) b) else none

theorem noChk_unsound : ¬ StepClaim stepNoChk := by
  intro h
  -- 1 + 1  "=" 5  by constant folding with the wrong sum
  have := h (add (lit 1) (lit 1)) (lit 5) ⟨10, true, [lit 1, lit 1, lit 5], []⟩ (by rfl) (fun _ => 0)
  simp [ev_add, ev_lit] at this

/-- W3: the check is made at one place, but the replacement happens at the root. -/
def stepWrongPlace (t : T) (st : Step Op) : Option T :=
  match rules[st.rule]? with
  | none => none
  | some r =>
    let a := if st.fwd then r.lhs else r.rhs
    let b := if st.fwd then r.rhs else r.lhs
    if r.chk st.σ then
      match getAt t st.path with
      | none => none
      | some u => if Kernel.beq u (subst (sub st.σ) a) then replaceAt t [] (subst (sub st.σ) b) else none
    else none

theorem wrongPlace_unsound : ¬ StepClaim stepWrongPlace := by
  intro h
  -- (x + 0) + y   ->  "x" (the whole term replaced by x)
  have := h (add (add (v 0) (lit 0)) (v 1)) (v 0) ⟨2, true, [v 0], [0]⟩ (by rfl) (fun i => if i = 0 then 2 else 3)
  simp [ev_add, ev_var, ev_lit] at this

/-- W4: the final comparison with the claimed end term is left out. -/
def eqNoEnd (t1 _t2 : T) (sts : List (Step Op)) : Bool :=
  match checkTrace Th rules t1 sts with
  | none => false
  | some _ => true

def EqClaim (f : T → T → List (Step Op) → Bool) : Prop :=
  ∀ t1 t2 sts, f t1 t2 sts = true → ∀ ρ : Nat → Int, eval I ρ t1 = eval I ρ t2

theorem real_eq : EqClaim check := fun t1 t2 sts h ρ => check_sound t1 t2 sts h ρ

theorem noEnd_unsound : ¬ EqClaim eqNoEnd := by
  intro h
  have := h (v 0) (v 1) [] (by rfl) (fun i => if i = 0 then 2 else 3)
  simp [ev_var] at this

/-- the wrong rule of control C5 really is false -/
theorem wrongRule_false :
    ¬ ∀ ρ : Nat → Int, eval I ρ (add (v 0) (lit 0)) = eval I ρ (add (v 0) (lit 1)) := by
  intro h
  have := h (fun _ => 0)
  simp [ev_add, ev_var, ev_lit] at this

end Weak

#print axioms Weak.noMatch_unsound
#print axioms Weak.noChk_unsound
#print axioms Weak.wrongPlace_unsound
#print axioms Weak.noEnd_unsound
#print axioms Weak.wrongRule_false

-- NEGATIVE CONTROLS.  Each of the six blocks below must make Lean report an error.
namespace Ctl

-- C1: claim the kernel WITHOUT the match check is sound (its proof uses that check)
example : Weak.StepClaim Weak.stepNoMatch :=
  fun t t' st h ρ => checkStep_sound Th rules t t' st h ρ trivial

-- C2: claim the kernel WITHOUT the rule's running check is sound
example : Weak.StepClaim Weak.stepNoChk :=
  fun t t' st h ρ => checkStep_sound Th rules t t' st h ρ trivial

-- C3: claim the kernel that replaces at the wrong place is sound
example : Weak.StepClaim Weak.stepWrongPlace :=
  fun t t' st h ρ => checkStep_sound Th rules t t' st h ρ trivial

-- C4: claim the kernel WITHOUT the final comparison is sound
example : Weak.EqClaim Weak.eqNoEnd := fun t1 t2 sts h ρ => check_sound t1 t2 sts h ρ

-- C5: a WRONG rule: "x + 0 = x + 1" cannot be built (its soundness proof does not exist)
example : Rule Th := eqRule (add (v 0) (lit 0)) (add (v 0) (lit 1)) (by
  intro ρ; simp only [ev_add, ev_var, ev_lit]; omega)

-- C6: the kernel answering yes to a false claim: x * 0 = x
example : check (mul (v 0) (lit 0)) (v 0) [] = true := by decide

end Ctl

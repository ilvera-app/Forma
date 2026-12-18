import Kernel
open Kernel

/-! A first language definition for the kernel: whole numbers with + , * , negation.
    Every rule below carries its own proof.  The kernel file is not touched. -/
namespace ArithX

inductive Op where
  | c : Int → Op
  | add : Op
  | mul : Op
  | neg : Op
  deriving DecidableEq

abbrev T := Tm Op

def I : Op → List Int → Int
  | .c n, _ => n
  | .add, [a, b] => a + b
  | .add, _ => 0
  | .mul, [a, b] => a * b
  | .mul, _ => 0
  | .neg, [a] => -a
  | .neg, _ => 0

def Th : Theory Op Int := { I := I, Good := fun _ => True }

def v (i : Nat) : T := .var i
def lit (n : Int) : T := .app (.c n) []
def add (a b : T) : T := .app .add [a, b]
def mul (a b : T) : T := .app .mul [a, b]
def neg (a : T) : T := .app .neg [a]

section
variable (ρ : Nat → Int) (a b : T)
theorem ev_var (i : Nat) : eval I ρ (v i) = ρ i := by simp [v, eval]
theorem ev_lit (n : Int) : eval I ρ (lit n) = n := by simp [lit, eval, I]
theorem ev_add : eval I ρ (add a b) = eval I ρ a + eval I ρ b := by simp [add, eval, evalL, I]
theorem ev_mul : eval I ρ (mul a b) = eval I ρ a * eval I ρ b := by simp [mul, eval, evalL, I]
theorem ev_neg : eval I ρ (neg a) = - eval I ρ a := by simp [neg, eval, evalL, I]
end

/-- A rule that always holds (no side condition). -/
def eqRule (lhs rhs : T) (h : ∀ ρ : Nat → Int, eval I ρ lhs = eval I ρ rhs) : Rule Th :=
  { lhs := lhs, rhs := rhs, pre := fun _ => True, sound := fun ρ _ => h ρ,
    chk := fun _ => true, chk_ok := fun _ _ _ _ => trivial }

def addComm : Rule Th := eqRule (add (v 0) (v 1)) (add (v 1) (v 0)) (by
  intro ρ; simp only [ev_add, ev_var]; exact Int.add_comm _ _)
def addAssoc : Rule Th := eqRule (add (add (v 0) (v 1)) (v 2)) (add (v 0) (add (v 1) (v 2))) (by
  intro ρ; simp only [ev_add, ev_var]; exact Int.add_assoc _ _ _)
def addZero : Rule Th := eqRule (add (v 0) (lit 0)) (v 0) (by
  intro ρ; simp only [ev_add, ev_var, ev_lit]; exact Int.add_zero _)
def mulComm : Rule Th := eqRule (mul (v 0) (v 1)) (mul (v 1) (v 0)) (by
  intro ρ; simp only [ev_mul, ev_var]; exact Int.mul_comm _ _)
def mulAssoc : Rule Th := eqRule (mul (mul (v 0) (v 1)) (v 2)) (mul (v 0) (mul (v 1) (v 2))) (by
  intro ρ; simp only [ev_mul, ev_var]; exact Int.mul_assoc _ _ _)
def mulOne : Rule Th := eqRule (mul (v 0) (lit 1)) (v 0) (by
  intro ρ; simp only [ev_mul, ev_var, ev_lit]; exact Int.mul_one _)
def mulZero : Rule Th := eqRule (mul (v 0) (lit 0)) (lit 0) (by
  intro ρ; simp only [ev_mul, ev_var, ev_lit]; exact Int.mul_zero _)
def distrib : Rule Th := eqRule (mul (v 0) (add (v 1) (v 2))) (add (mul (v 0) (v 1)) (mul (v 0) (v 2))) (by
  intro ρ; simp only [ev_mul, ev_add, ev_var]; exact Int.mul_add _ _ _)
def negNeg : Rule Th := eqRule (neg (neg (v 0))) (v 0) (by
  intro ρ; simp only [ev_neg, ev_var]; exact Int.neg_neg _)
def addNeg : Rule Th := eqRule (add (v 0) (neg (v 0))) (lit 0) (by
  intro ρ; simp only [ev_add, ev_neg, ev_var, ev_lit]; omega)

/-- THE NEW RULE (admitted below): a * (-1) = -a -/
def mulNegOne : Rule Th := eqRule (mul (v 0) (lit (-1))) (neg (v 0)) (by
  intro ρ; simp only [ev_mul, ev_neg, ev_var, ev_lit]; omega)

/-- Constant folding: a rule with a RUNNING side check.
    `lhs` is `x + y`, `rhs` is `z`; allowed only when the terms put in x, y, z are literals with z = x + y. -/
def foldAdd : Rule Th :=
  { lhs := add (v 0) (v 1), rhs := v 2,
    pre := fun ρ => ρ 2 = ρ 0 + ρ 1,
    sound := fun ρ h => by
      change eval I ρ (add (v 0) (v 1)) = eval I ρ (v 2)
      simp only [ev_add, ev_var]; exact h.symm,
    chk := fun σl => match σl with
      | [.app (.c a) [], .app (.c b) [], .app (.c d) []] => decide (d = a + b)
      | _ => false,
    chk_ok := by
      intro σl h ρ _
      split at h
      next _ a b d =>
        have h' : d = a + b := by simpa using h
        simp [Th, sub, eval, I, h']
      next => simp at h }

def foldMul : Rule Th :=
  { lhs := mul (v 0) (v 1), rhs := v 2,
    pre := fun ρ => ρ 2 = ρ 0 * ρ 1,
    sound := fun ρ h => by
      change eval I ρ (mul (v 0) (v 1)) = eval I ρ (v 2)
      simp only [ev_mul, ev_var]; exact h.symm,
    chk := fun σl => match σl with
      | [.app (.c a) [], .app (.c b) [], .app (.c d) []] => decide (d = a * b)
      | _ => false,
    chk_ok := by
      intro σl h ρ _
      split at h
      next _ a b d =>
        have h' : d = a * b := by simpa using h
        simp [Th, sub, eval, I, h']
      next => simp at h }

def rules : Array (Rule Th) :=
  #[addComm, addAssoc, addZero, mulComm, mulAssoc, mulOne, mulZero, distrib, negNeg, addNeg, foldAdd, foldMul, mulNegOne]

/-- The kernel on this language, ready to use. -/
def check (t1 t2 : T) (sts : List (Step Op)) : Bool := checkEq Th rules t1 t2 sts

/-- The kernel's soundness theorem, for THIS language. -/
theorem check_sound (t1 t2 : T) (sts : List (Step Op)) (h : check t1 t2 sts = true) :
    ∀ ρ : Nat → Int, eval I ρ t1 = eval I ρ t2 :=
  fun ρ => checkEq_sound Th rules t1 t2 sts h ρ trivial

end ArithX

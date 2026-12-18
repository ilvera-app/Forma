import Kernel
open Kernel

/-! The language definition that matches World2's numbers: values are `Nat`, every operation wraps at 256.
    It plugs into the kernel without touching it.  Rules that only hold for values below 256 carry a RUNNING check
    ("the term put in this place is certainly a byte"), with a proof that the check is right. -/
namespace M8

inductive Op where
  | lit : Nat → Op     -- n % 256
  | raw : Nat → Op     -- n, not wrapped (what `store` writes)
  | add : Op
  | mul : Op
  | lt : Op
  | ite : Op           -- ite c a b = if c = 0 then b else a
  deriving DecidableEq

abbrev T := Tm Op

def I : Op → List Nat → Nat
  | .lit n, _ => n % 256
  | .raw n, _ => n
  | .add, [a, b] => (a + b) % 256
  | .add, _ => 0
  | .mul, [a, b] => (a * b) % 256
  | .mul, _ => 0
  | .lt, [a, b] => if a < b then 1 else 0
  | .lt, _ => 0
  | .ite, [c, a, b] => if c = 0 then b else a
  | .ite, _ => 0

def Th : Theory Op Nat := { I := I, Good := fun _ => True }

def tv (i : Nat) : T := .var i
def tlit (n : Nat) : T := .app (.lit n) []
def traw (n : Nat) : T := .app (.raw n) []
def tadd (a b : T) : T := .app .add [a, b]
def tmul (a b : T) : T := .app .mul [a, b]
def tlt (a b : T) : T := .app .lt [a, b]
def tite (c a b : T) : T := .app .ite [c, a, b]

section
variable (ρ : Nat → Nat) (a b c : T)
theorem ev_var (i : Nat) : eval I ρ (tv i) = ρ i := by simp [tv, eval]
theorem ev_lit (n : Nat) : eval I ρ (tlit n) = n % 256 := by simp [tlit, eval, I]
theorem ev_raw (n : Nat) : eval I ρ (traw n) = n := by simp [traw, eval, I]
theorem ev_add : eval I ρ (tadd a b) = (eval I ρ a + eval I ρ b) % 256 := by simp [tadd, eval, evalL, I]
theorem ev_mul : eval I ρ (tmul a b) = (eval I ρ a * eval I ρ b) % 256 := by simp [tmul, eval, evalL, I]
theorem ev_lt : eval I ρ (tlt a b) = if eval I ρ a < eval I ρ b then 1 else 0 := by simp [tlt, eval, evalL, I]
theorem ev_ite : eval I ρ (tite c a b) = if eval I ρ c = 0 then eval I ρ b else eval I ρ a := by
  simp [tite, eval, evalL, I]
end

/-- A term that certainly evaluates below 256, checked by looking at its top only. -/
def isByte : T → Bool
  | .app (.lit _) _ => true
  | .app (.raw n) _ => decide (n < 256)
  | .app .add _ => true
  | .app .mul _ => true
  | .app .lt _ => true
  | _ => false

theorem isByte_lt (t : T) (h : isByte t = true) (ρ : Nat → Nat) : eval I ρ t < 256 := by
  match t, h with
  | .app (.lit n) as, _ => simp only [eval, I]; exact Nat.mod_lt _ (by decide)
  | .app (.raw n) as, h => simp only [eval, I]; simpa [isByte] using h
  | .app .add as, _ =>
    simp only [eval]
    match evalL I ρ as with
    | [a, b] => simp only [I]; exact Nat.mod_lt _ (by decide)
    | [] => simp [I]
    | [_] => simp [I]
    | _ :: _ :: _ :: _ => simp [I]
  | .app .mul as, _ =>
    simp only [eval]
    match evalL I ρ as with
    | [a, b] => simp only [I]; exact Nat.mod_lt _ (by decide)
    | [] => simp [I]
    | [_] => simp [I]
    | _ :: _ :: _ :: _ => simp [I]
  | .app .lt as, _ =>
    simp only [eval]
    match evalL I ρ as with
    | [a, b] => simp only [I]; split <;> omega
    | [] => simp [I]
    | [_] => simp [I]
    | _ :: _ :: _ :: _ => simp [I]

def eqRule (lhs rhs : T) (h : ∀ ρ : Nat → Nat, eval I ρ lhs = eval I ρ rhs) : Rule Th :=
  { lhs := lhs, rhs := rhs, pre := fun _ => True, sound := fun ρ _ => h ρ,
    chk := fun _ => true, chk_ok := fun _ _ _ _ => trivial }

def addComm : Rule Th := eqRule (tadd (tv 0) (tv 1)) (tadd (tv 1) (tv 0)) (by
  intro ρ; simp only [ev_add, ev_var]; rw [Nat.add_comm])
def addAssoc : Rule Th := eqRule (tadd (tadd (tv 0) (tv 1)) (tv 2)) (tadd (tv 0) (tadd (tv 1) (tv 2))) (by
  intro ρ; simp only [ev_add, ev_var]; omega)
def mulComm : Rule Th := eqRule (tmul (tv 0) (tv 1)) (tmul (tv 1) (tv 0)) (by
  intro ρ; simp only [ev_mul, ev_var]; rw [Nat.mul_comm])
def mulAssoc : Rule Th := eqRule (tmul (tmul (tv 0) (tv 1)) (tv 2)) (tmul (tv 0) (tmul (tv 1) (tv 2))) (by
  intro ρ; simp only [ev_mul, ev_var]
  rw [Nat.mod_mul_mod, Nat.mul_mod_mod, Nat.mul_assoc])
def distrib : Rule Th := eqRule (tmul (tv 0) (tadd (tv 1) (tv 2))) (tadd (tmul (tv 0) (tv 1)) (tmul (tv 0) (tv 2))) (by
  intro ρ; simp only [ev_mul, ev_add, ev_var]
  rw [Nat.mul_mod_mod, Nat.mul_add, Nat.add_mod (ρ 0 * ρ 1) (ρ 0 * ρ 2) 256])
def mulZero : Rule Th := eqRule (tmul (tv 0) (tlit 0)) (tlit 0) (by
  intro ρ; simp [ev_mul, ev_var, ev_lit])
def iteSame : Rule Th := eqRule (tite (tv 0) (tv 1) (tv 1)) (tv 1) (by
  intro ρ; simp only [ev_ite, ev_var]; split <;> rfl)
def iteAddL : Rule Th := eqRule (tadd (tite (tv 0) (tv 1) (tv 2)) (tv 3)) (tite (tv 0) (tadd (tv 1) (tv 3)) (tadd (tv 2) (tv 3))) (by
  intro ρ; simp only [ev_ite, ev_add, ev_var]; split <;> rfl)
def iteAddR : Rule Th := eqRule (tadd (tv 3) (tite (tv 0) (tv 1) (tv 2))) (tite (tv 0) (tadd (tv 3) (tv 1)) (tadd (tv 3) (tv 2))) (by
  intro ρ; simp only [ev_ite, ev_add, ev_var]; split <;> rfl)
def iteMulL : Rule Th := eqRule (tmul (tite (tv 0) (tv 1) (tv 2)) (tv 3)) (tite (tv 0) (tmul (tv 1) (tv 3)) (tmul (tv 2) (tv 3))) (by
  intro ρ; simp only [ev_ite, ev_mul, ev_var]; split <;> rfl)
def iteMulR : Rule Th := eqRule (tmul (tv 3) (tite (tv 0) (tv 1) (tv 2))) (tite (tv 0) (tmul (tv 3) (tv 1)) (tmul (tv 3) (tv 2))) (by
  intro ρ; simp only [ev_ite, ev_mul, ev_var]; split <;> rfl)
def iteIte : Rule Th := eqRule (tite (tv 0) (tite (tv 0) (tv 1) (tv 2)) (tv 3)) (tite (tv 0) (tv 1) (tv 3)) (by
  intro ρ; simp only [ev_ite, ev_var]; split <;> simp_all)
def iteIteElse : Rule Th := eqRule (tite (tv 0) (tv 1) (tite (tv 0) (tv 2) (tv 3))) (tite (tv 0) (tv 1) (tv 3)) (by
  intro ρ; simp only [ev_ite, ev_var]; split <;> simp_all)

/-- x + 0 = x, only for a value below 256 (checked on the term put in x). -/
def addZero : Rule Th :=
  { lhs := tadd (tv 0) (tlit 0), rhs := tv 0,
    pre := fun ρ => ρ 0 < 256,
    sound := fun ρ h => by
      change eval I ρ (tadd (tv 0) (tlit 0)) = eval I ρ (tv 0)
      simp only [ev_add, ev_var, ev_lit]
      simp [Nat.mod_eq_of_lt h],
    chk := fun σl => match σl with
      | t :: _ => isByte t
      | [] => false,
    chk_ok := by
      intro σl h ρ _
      split at h
      next _ t _ => simpa [Th, sub] using isByte_lt t h ρ
      next => simp at h }

def mulOne : Rule Th :=
  { lhs := tmul (tv 0) (tlit 1), rhs := tv 0,
    pre := fun ρ => ρ 0 < 256,
    sound := fun ρ h => by
      change eval I ρ (tmul (tv 0) (tlit 1)) = eval I ρ (tv 0)
      simp only [ev_mul, ev_var, ev_lit]
      simp [Nat.mod_eq_of_lt h],
    chk := fun σl => match σl with
      | t :: _ => isByte t
      | [] => false,
    chk_ok := by
      intro σl h ρ _
      split at h
      next _ t _ => simpa [Th, sub] using isByte_lt t h ρ
      next => simp at h }

/-- ite (literal zero) a b = b -/
def iteZero : Rule Th :=
  { lhs := tite (tv 0) (tv 1) (tv 2), rhs := tv 2,
    pre := fun ρ => ρ 0 = 0,
    sound := fun ρ h => by
      change eval I ρ (tite (tv 0) (tv 1) (tv 2)) = eval I ρ (tv 2)
      simp only [ev_ite, ev_var]; simp [h],
    chk := fun σl => match σl with
      | .app (.lit n) [] :: _ => decide (n % 256 = 0)
      | .app (.raw n) [] :: _ => decide (n = 0)
      | _ => false,
    chk_ok := by
      intro σl h ρ _
      split at h
      next _ n _ => have : n % 256 = 0 := by simpa using h
                    simp [Th, sub, eval, I, this]
      next _ n _ => have : n = 0 := by simpa using h
                    simp [Th, sub, eval, I, this]
      next => simp at h }

/-- ite (literal nonzero) a b = a -/
def iteNonzero : Rule Th :=
  { lhs := tite (tv 0) (tv 1) (tv 2), rhs := tv 1,
    pre := fun ρ => ρ 0 ≠ 0,
    sound := fun ρ h => by
      change eval I ρ (tite (tv 0) (tv 1) (tv 2)) = eval I ρ (tv 1)
      simp only [ev_ite, ev_var]; simp [h],
    chk := fun σl => match σl with
      | .app (.lit n) [] :: _ => decide (n % 256 ≠ 0)
      | .app (.raw n) [] :: _ => decide (n ≠ 0)
      | _ => false,
    chk_ok := by
      intro σl h ρ _
      split at h
      next _ n _ => have : n % 256 ≠ 0 := by simpa using h
                    simp [Th, sub, eval, I, this]
      next _ n _ => have : n ≠ 0 := by simpa using h
                    simp [Th, sub, eval, I, this]
      next => simp at h }

/-- constant folding: three literals a b d with d = a + b (wrapped) -/
def foldAdd : Rule Th :=
  { lhs := tadd (tv 0) (tv 1), rhs := tv 2,
    pre := fun ρ => ρ 2 = (ρ 0 + ρ 1) % 256,
    sound := fun ρ h => by
      change eval I ρ (tadd (tv 0) (tv 1)) = eval I ρ (tv 2)
      simp only [ev_add, ev_var]; exact h.symm,
    chk := fun σl => match σl with
      | [.app (.lit a) [], .app (.lit b) [], .app (.lit d) []] => decide (d % 256 = (a % 256 + b % 256) % 256)
      | _ => false,
    chk_ok := by
      intro σl h ρ _
      split at h
      next _ a b d =>
        have h' : d % 256 = (a % 256 + b % 256) % 256 := by simpa using h
        simp [Th, sub, eval, I, h']
      next => simp at h }

def foldMul : Rule Th :=
  { lhs := tmul (tv 0) (tv 1), rhs := tv 2,
    pre := fun ρ => ρ 2 = (ρ 0 * ρ 1) % 256,
    sound := fun ρ h => by
      change eval I ρ (tmul (tv 0) (tv 1)) = eval I ρ (tv 2)
      simp only [ev_mul, ev_var]; exact h.symm,
    chk := fun σl => match σl with
      | [.app (.lit a) [], .app (.lit b) [], .app (.lit d) []] => decide (d % 256 = ((a % 256) * (b % 256)) % 256)
      | _ => false,
    chk_ok := by
      intro σl h ρ _
      split at h
      next _ a b d =>
        have h' : d % 256 = ((a % 256) * (b % 256)) % 256 := by simpa using h
        simp [Th, sub, eval, I, h']
      next => simp at h }

def foldLt : Rule Th :=
  { lhs := tlt (tv 0) (tv 1), rhs := tv 2,
    pre := fun ρ => ρ 2 = (if ρ 0 < ρ 1 then 1 else 0),
    sound := fun ρ h => by
      change eval I ρ (tlt (tv 0) (tv 1)) = eval I ρ (tv 2)
      simp only [ev_lt, ev_var]; exact h.symm,
    chk := fun σl => match σl with
      | [.app (.lit a) [], .app (.lit b) [], .app (.lit d) []] =>
          decide (d % 256 = (if a % 256 < b % 256 then 1 else 0))
      | _ => false,
    chk_ok := by
      intro σl h ρ _
      split at h
      next _ a b d =>
        have h' : d % 256 = (if a % 256 < b % 256 then 1 else 0) := by simpa using h
        simp [Th, sub, eval, I, h']
      next => simp at h }

def rules : Array (Rule Th) :=
  #[addComm, addAssoc, mulComm, mulAssoc, distrib, mulZero, addZero, mulOne,
    iteSame, iteZero, iteNonzero, foldAdd, foldMul, foldLt,
    iteAddL, iteAddR, iteMulL, iteMulR, iteIte, iteIteElse]

def check (t1 t2 : T) (sts : List (Step Op)) : Bool := checkEq Th rules t1 t2 sts

theorem check_sound (t1 t2 : T) (sts : List (Step Op)) (h : check t1 t2 sts = true) :
    ∀ ρ : Nat → Nat, eval I ρ t1 = eval I ρ t2 :=
  fun ρ => checkEq_sound Th rules t1 t2 sts h ρ trivial

end M8

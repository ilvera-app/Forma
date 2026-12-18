import Obj3
open Kernel World3 Loose TmLang Bridge3 Obj3

/-! SECURITY AS A WISH: "this output does not depend on that secret".
    Decided by reading the symbolic result of the program: the secret must not occur in the term for the output cell.
    This covers values that flow directly AND choices made by looking at the secret (the condition is part of the term).
    PROVEN meaning: two starting stores that differ ONLY in the secret give the same output cell, for every program that passes. -/
namespace Sec3

variable {Op V : Type} [BEq Op] [LawfulBEq Op]
variable (K : Calc Op V)

/-- Yes/no: the secret cell does not occur in the symbolic result for the output cell. -/
def noDep (p : Cmd K.G) (out secret : Nat) : Bool := !((vars (sym K p init out)).contains secret)

theorem den_eq_eval (p : Cmd K.G) (out : Nat) (s : Store K.G) : den p s out = eval K.I s (sym K p init out) := by
  have := sym_sound K s p init out
  rw [eval_init] at this
  exact this.symm

theorem noDep_sound {p : Cmd K.G} {out secret : Nat} (h : noDep K p out secret = true) (s s' : Store K.G)
    (hs : ∀ k, k ≠ secret → s k = s' k) : den p s out = den p s' out := by
  rw [den_eq_eval, den_eq_eval]
  apply eval_local
  intro k hk
  apply hs
  intro hk'
  subst hk'
  simp [noDep] at h
  exact h hk

/-- A sharper version: the kernel may first REWRITE the result (for example `x * 0` becomes `0`); the secret must be gone from the rewritten term. -/
def noDepCert (p : Cmd K.G) (out secret : Nat) (t' : Tm Op) (cert : List (Step Op)) : Bool :=
  K.check (sym K p init out) t' cert && !((vars t').contains secret)

theorem noDepCert_sound {p : Cmd K.G} {out secret : Nat} {t' : Tm Op} {cert : List (Step Op)}
    (h : noDepCert K p out secret t' cert = true) (s s' : Store K.G)
    (hs : ∀ k, k ≠ secret → s k = s' k) : den p s out = den p s' out := by
  simp only [noDepCert, Bool.and_eq_true] at h
  rw [den_eq_eval, den_eq_eval, K.check_sound _ _ _ h.1 s, K.check_sound _ _ _ h.1 s']
  apply eval_local
  intro k hk
  apply hs
  intro hk'
  subst hk'
  have h2 := h.2
  simp at h2
  exact h2 hk

/-- EVERY RUN, in every order the parts take their steps, of a race-free program that passes: the output cell is the same
    whatever the secret was. -/
theorem every_run_secret_free {p : Cmd K.G} {out secret : Nat} (hrf : RaceFree p) (h : noDep K p out secret = true)
    {s s' r r' : Store K.G} (hs : ∀ k, k ≠ secret → s k = s' k)
    (h1 : Steps p s .skip r) (h2 : Steps p s' .skip r') : r out = r' out := by
  rw [run_result hrf h1, run_result hrf h2]
  exact noDep_sound K h s s' hs

end Sec3

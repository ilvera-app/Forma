import Kernel
import World3
open Kernel World3

/-! Any term language of the kernel is a LANGUAGE for the program layer:
    an expression is a kernel term, a cell is a variable, the cells read are the variables.
    So a program's expressions and the kernel's terms are the SAME objects: no translation step. -/
namespace TmLang

mutual
def vars {Op : Type} : Tm Op → List Nat
  | .var i => [i]
  | .app _ as => varsL as
def varsL {Op : Type} : List (Tm Op) → List Nat
  | [] => []
  | t :: ts => vars t ++ varsL ts
end

mutual
theorem eval_local {Op V : Type} (I : Op → List V → V) :
    ∀ (t : Tm Op) (s r : Nat → V), (∀ k, k ∈ vars t → s k = r k) → eval I s t = eval I r t
  | .var i, s, r, h => by simp only [eval]; exact h i (by simp [vars])
  | .app f as, s, r, h => by
      simp only [eval]
      rw [evalL_local I as s r (fun k hk => h k (by simpa [vars] using hk))]
theorem evalL_local {Op V : Type} (I : Op → List V → V) :
    ∀ (ts : List (Tm Op)) (s r : Nat → V), (∀ k, k ∈ varsL ts → s k = r k) → evalL I s ts = evalL I r ts
  | [], s, r, h => by simp [evalL]
  | t :: ts, s, r, h => by
      simp only [evalL]
      rw [eval_local I t s r (fun k hk => h k (by simp [varsL, hk])),
          evalL_local I ts s r (fun k hk => h k (by simp [varsL, hk]))]
end

/-- The language of a term theory.  `isZero` says which values are "false". -/
@[reducible] def lang {Op V : Type} (I : Op → List V → V) (isZero : V → Bool) : Lang :=
  { V := V, Ex := Tm Op, ev := fun e s => eval I s e, rdE := vars,
    ev_local := fun e s t h => eval_local I e s t h, isZero := isZero }

end TmLang

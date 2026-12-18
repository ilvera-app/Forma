import Inst8
open Kernel World3 TmLang Bridge3 M8 Inst8 Obj3 Loose

namespace CtlO3
abbrev C := Cmd G8
def p1 : C := .seq (.assign 5 (tadd (tv 0) (tv 1))) (.assign 6 (tv 2))
def q1 : C := .seq (.assign 5 (tadd (tv 1) (tv 0))) (.assign 6 (tv 2))
def comm01 : Step M8.Op := ⟨0, true, [tv 0, tv 1], []⟩
def cs1 : List (List (Step M8.Op)) := [[comm01]]
def maxWish : List (WAtom M8.Op) := [.eqT 2 (tite (tlt (tv 0) (tv 1)) (tv 1) (tv 0)), .frame [2]]
def maxProg : C := .ite (tlt (tv 0) (tv 1)) (.assign 2 (tv 1)) (.assign 2 (tv 0))
def wrongProg : C := .ite (tlt (tv 0) (tv 1)) (.assign 2 (tv 0)) (.assign 2 (tv 1))
def sideEffect : C := .seq maxProg (.assign 7 (tlit 1))
def tag : Verdict m8 → Nat
  | .built _ => 0
  | .noProposal => 1
  | .outOfFuel => 2
def goalQ1 : Object m8 → Bool := fun o => cmdBeq m8 o.prog q1
def garbage : Proposer m8 := fun _ _ => some (.assign 5 (tlit 9), [[comm01]])
def o1 : Object m8 := ⟨holdsD m8 [], p1⟩
def h1 : Hist m8 := ⟨[], o1, []⟩
def racyP : C := .par (.assign 2 (tadd (tv 2) (tlit 1))) (.assign 2 (tadd (tv 2) (tlit 1)))

-- K1: a wrong program is accepted for the wish
example : validD m8 maxWish wrongProg [] = true := by decide
-- K2: a program with a side effect is accepted for "nothing else changes"
example : validD m8 maxWish sideEffect [] = true := by decide
-- K3: a behavior-changing move is accepted
example : moveOKS m8 (.assign 5 (tlit 1) : C) (.assign 5 (tlit 2)) [[comm01]] = true := by decide
-- K4: a race is accepted
example : moveOKS m8 racyP racyP [] = true := by decide
-- K5: the search says "built" when every proposal was bad
example : tag (search m8 garbage goalQ1 3 o1) = 0 := by decide
-- K6: undo gives back something else than the old program
example : ((h1.step m8 q1 cs1).map (fun h => cmdBeq m8 (h.undo m8).now.prog q1)) = some true := by decide
-- K7: a move with no derivation is accepted
example : moveOKS m8 p1 q1 [] = true := by decide
-- K8: an unchanged part is claimed to need a certificate
example : moveRecS m8 p1 p1 [] = none := by decide
-- K9: a proof that skips the race guard
example : ∀ (L : Wish G8) (p q : C) (cs : List (List (Step M8.Op))), BuiltL L p → (moveRecS m8 p q cs).isSome = true → BuiltL L q :=
  fun L p q cs hb h => by
    obtain ⟨rest, hr⟩ := Option.isSome_iff_exists.mp h
    have hden := moveRecS_sound m8 p q cs rest hr
    rw [builtL_iff] at hb ⊢
    exact ⟨hb.1, fun s => by rw [← hden s]; exact hb.2 s⟩
-- K10: the search proof, with the move check removed
example (o : Object m8) (hv : o.valid m8) :
    ∀ (q : C) (cs : List (List (Step M8.Op))), (Object.mk o.wish q : Object m8).valid m8 := fun q cs => by
  have := hv; exact this
end CtlO3

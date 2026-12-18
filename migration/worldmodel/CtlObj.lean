import Obj
open Kernel World2 Loose M8 Bridge Obj

namespace CtlO
def p1 : Cmd := .seq (.assign 5 (.add (.cell 0) (.cell 1))) (.assign 6 (.cell 2))
def q1 : Cmd := .seq (.assign 5 (.add (.cell 1) (.cell 0))) (.assign 6 (.cell 2))
def comm01 : Step Op := ⟨0, true, [tv 0, tv 1], []⟩
def cs1 : List Cert := [[comm01]]
def tag : Verdict → Nat
  | .built _ => 0
  | .noProposal => 1
  | .outOfFuel => 2
def goalQ1 : Object → Bool := fun o => decide (o.prog = q1)
def garbage : Proposer := fun _ _ => some (.assign 5 (.lit 9), [[comm01]])
def o1 : Object := ⟨holdsD [], p1⟩
def h1 : Hist := ⟨[], o1, []⟩
def racyP : Cmd := .par (.assign 2 (.add (.cell 2) (.lit 1))) (.assign 2 (.add (.cell 2) (.lit 1)))

-- K1: a wrong program is accepted for the wish
example : validD maxWish wrongProg [] = true := by decide
-- K2: a program with a side effect is accepted for "nothing else changes"
example : validD maxWish sideEffect [] = true := by decide
-- K3: a behavior-changing move is accepted
example : moveOKS (.assign 5 (.lit 1)) (.assign 5 (.lit 2)) [[comm01]] = true := by decide
-- K4: a race is accepted
example : moveOKS racyP racyP [] = true := by decide
-- K5: the search says "built" when every proposal was bad
example : tag (search garbage goalQ1 3 o1) = 0 := by decide
-- K6: undo gives back something else than the old program
example : ((h1.step q1 cs1).map (fun h => h.undo.now.prog)) = some q1 := by decide
-- K7: a move with no derivation is accepted
example : moveOKS p1 q1 [] = true := by decide
-- K8: an unchanged part is claimed to need a certificate
example : moveRecS p1 p1 [] = none := by decide
-- K9: a proof that skips the race guard
example : ∀ (L : Wish) (p q : Cmd) (cs : List Cert), BuiltL L p → (moveRecS p q cs).isSome = true → BuiltL L q :=
  fun L p q cs hb h => by
    obtain ⟨rest, hr⟩ := Option.isSome_iff_exists.mp h
    have hden := moveRecS_sound p q cs rest hr
    rw [builtL_iff] at hb ⊢
    exact ⟨hb.1, fun s => by rw [← hden s]; exact hb.2 s⟩
-- K10: the search proof, with the move check removed
example (prop : Proposer) (goal : Object → Bool) (o : Object) (hv : o.valid) :
    ∀ (q : Cmd) (cs : List Cert), (Object.mk o.wish q).valid := fun q cs => by
  have := hv; exact this
end CtlO

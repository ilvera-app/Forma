import Bridge
open Kernel World2 Loose M8 Bridge

-- POSITIVE 1: axioms
#print axioms M8.check_sound
#print axioms M8.rules
#print axioms Bridge.sym_sound
#print axioms Bridge.checkMove_sound
#print axioms Bridge.indepB_sound
#print axioms Bridge.raceFreeB_sound
#print axioms Bridge.move_sound

-- POSITIVE 2: real moves, decided by the running checker (evaluated here by Lean's own kernel)
-- Example A: inline, distribute, drop "+ 0".   cell 5 is "cell 4 + 0" and cell 4 is a product (so certainly below 256).
def pA : Cmd := .seq (.assign 4 (.mul (.cell 0) (.add (.cell 1) (.cell 2)))) (.assign 5 (.add (.cell 4) (.lit 0)))
def qA : Cmd := .seq (.assign 4 (.add (.mul (.cell 0) (.cell 1)) (.mul (.cell 0) (.cell 2)))) (.assign 5 (.cell 4))
def distribStep : Step Op := ⟨4, true, [tv 0, tv 1, tv 2], []⟩
def certsA : List (Nat × List (Step Op)) :=
  [(4, [distribStep]),
   (5, [⟨6, true, [tmul (tv 0) (tadd (tv 1) (tv 2))], []⟩, distribStep])]
example : moveOK pA qA certsA = true := by decide

-- Example B: a branch whose condition is a nonzero literal is replaced by the branch that runs
def pB : Cmd := .ite (.lit 1) (.assign 2 (.cell 0)) (.assign 2 (.cell 1))
def qB : Cmd := .assign 2 (.cell 0)
example : moveOK pB qB [(2, [⟨10, true, [tlit 1, tv 0, tv 1], []⟩])] = true := by decide

-- Example C: the move keeps a built program built, for the SAME wish (here: the wish "Pick" from Loose.lean),
-- and it can also ADD structure: `copy0` becomes "if 1 then copy0 else copy1".
example : BuiltL Pick (.ite (.lit 1) copy0 copy1) :=
  move_sound (L := Pick) (p := copy0) copy0_ok
    (certs := [(2, [⟨10, false, [tlit 1, tv 0, tv 1], []⟩])]) (by decide)

-- POSITIVE 3: the checker REFUSES a rewrite that looks harmless but is wrong.
-- "cell 5 := cell 4 + 0"  to  "cell 5 := cell 4" is wrong when cell 4 holds 300 (the sum wraps at 256).
def pI : Cmd := .assign 5 (.add (.cell 4) (.lit 0))
def qI : Cmd := .assign 5 (.cell 4)
theorem pI_qI_differ : ∃ s, den pI s ≠ den qI s := by
  refine ⟨fun k => if k = 4 then 300 else 0, ?_⟩
  intro h
  have := congrFun h 5
  simp [pI, qI, den, upd, ev] at this
theorem invalid_refused (certs : List (Nat × List (Step Op))) : moveOK pI qI certs = false := by
  cases hm : moveOK pI qI certs
  · rfl
  · exfalso
    simp only [moveOK, Bool.and_eq_true] at hm
    obtain ⟨s, hs⟩ := pI_qI_differ
    exact hs (checkMove_sound hm.2 s)

-- a real race is refused by the running race check
def racyInc : Cmd := .par (.assign 2 (.add (.cell 2) (.lit 1))) (.assign 2 (.add (.cell 2) (.lit 1)))
example : raceFreeB racyInc = false := by decide

-- POSITIVE 4: each check in `moveOK` is NEEDED.
-- (a) without the race check:  "built" would be claimed for a racyInc program.
def seq2 : Cmd := .seq (.assign 2 (.add (.cell 2) (.lit 1))) (.assign 2 (.add (.cell 2) (.lit 1)))
theorem noRaceCheck_unsound :
    ¬ (∀ (L : Wish) (p q : Cmd) (certs : List (Nat × List (Step Op))),
        BuiltL L p → checkMove p q certs = true → BuiltL L q) := by
  intro h
  -- p = two increments in a row (race-free);  q = the same two increments at the same time (a race)
  have hp : BuiltL (fun s s' => s' = den seq2 s) seq2 := by
    rw [builtL_iff]
    refine ⟨by simp [seq2, RaceFree], fun s => rfl⟩
  have hq := h _ seq2 racyInc [] hp (by decide)
  have := builtL_rf hq
  simp [racyInc, RaceFree, Indep, wr, rd] at this

-- (b) without the kernel's proof the move is simply false
theorem noKernel_unsound :
    ¬ (∀ (L : Wish) (p q : Cmd), BuiltL L p → raceFreeB q = true → BuiltL L q) := by
  intro h
  have hp : BuiltL (fun s s' => s' = den pI s) pI := by
    rw [builtL_iff]
    exact ⟨by simp [pI, RaceFree], fun s => rfl⟩
  have hq := h _ pI qI hp (by decide)
  have := soundL hq
  obtain ⟨s, hs⟩ := pI_qI_differ
  exact hs (this s).symm

theorem addZero_not_unconditional :
    ¬ ∀ ρ : Nat → Nat, eval I ρ (tadd (tv 0) (tlit 0)) = eval I ρ (tv 0) := by
  intro h
  have := h (fun _ => 300)
  simp [ev_add, ev_var, ev_lit] at this

#print axioms invalid_refused
#print axioms noRaceCheck_unsound
#print axioms noKernel_unsound
#print axioms addZero_not_unconditional

-- NEGATIVE CONTROLS.  Each of the six blocks below must make Lean report an error.
namespace Ctl

-- C1: claim a move needs no race check
example : ∀ (L : Wish) (p q : Cmd) (certs : List (Nat × List (Step Op))),
    BuiltL L p → checkMove p q certs = true → BuiltL L q :=
  fun L p q certs hb h => move_sound hb (by simp [moveOK, h, raceFreeB])

-- C2: claim a move needs no kernel proof
example : ∀ (L : Wish) (p q : Cmd), BuiltL L p → raceFreeB q = true → BuiltL L q :=
  fun L p q hb hq => move_sound (certs := []) hb (by simp [moveOK, hq])

-- C3: the checker answering yes to the wrong rewrite  "x + 0  ->  x"
example : moveOK pI qI [] = true := by decide

-- C4: the kernel answering yes to a false claim  x * 0 = x
example : M8.check (tmul (tv 0) (tlit 0)) (tv 0) [] = true := by decide

-- C5: the rule "x + 0 = x" built WITHOUT its byte check
example : Rule Th := eqRule (tadd (tv 0) (tlit 0)) (tv 0) (by
  intro ρ; simp only [ev_add, ev_var, ev_lit]; omega)

-- C6: the race check answering yes to a race
example : raceFreeB racyInc = true := by decide

end Ctl

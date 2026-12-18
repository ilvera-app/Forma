import Inst8
open Kernel World3 TmLang Bridge3 M8 Inst8 Obj3 Loose

#print axioms Obj3.wishOK_sound
#print axioms Obj3.validD_sound
#print axioms Obj3.moveRecS_sound
#print axioms Obj3.moveS_sound
#print axioms Obj3.unchanged_free
#print axioms Obj3.seq_left_unchanged
#print axioms Obj3.seq_right_unchanged
#print axioms Obj3.move_valid
#print axioms Obj3.reach_valid
#print axioms Obj3.step_valid
#print axioms Obj3.undo_valid
#print axioms Obj3.redo_valid
#print axioms Obj3.undo_step
#print axioms Obj3.redo_undo_step
#print axioms Obj3.search_built_valid
#print axioms Obj3.no_built_when_impossible
#print axioms Obj3.session_move
#print axioms Obj3.session_move_last
#print axioms Obj3.same_behavior
#print axioms Obj3.every_run_same
#print axioms Bridge3.sym_sound
#print axioms Bridge3.checkMove_sound
#print axioms Bridge3.moveRec_sound
#print axioms Bridge3.move_sound
#print axioms Bridge3.move2_sound
#print axioms Bridge3.raceFreeB_sound

namespace CO3
abbrev C := Cmd G8
def p1 : C := .seq (.assign 5 (tadd (tv 0) (tv 1))) (.assign 6 (tv 2))
def q1 : C := .seq (.assign 5 (tadd (tv 1) (tv 0))) (.assign 6 (tv 2))
def comm01 : Step M8.Op := ⟨0, true, [tv 0, tv 1], []⟩
def cs1 : List (List (Step M8.Op)) := [[comm01]]

-- accepted moves
example : moveOKS m8 p1 q1 cs1 = true := by decide
example : moveOKS m8 p1 p1 [] = true := by decide
example : (moveRecS m8 p1 q1 cs1).map List.length = some 0 := by decide
example : (moveRecS m8 p1 p1 []).map List.length = some 0 := by decide

-- refused moves
example : moveOKS m8 p1 q1 [] = false := by decide
example : moveOKS m8 (.assign 5 (tlit 1) : C) (.assign 5 (tlit 2)) [[comm01]] = false := by decide
def racyP : C := .par (.assign 2 (tadd (tv 2) (tlit 1))) (.assign 2 (tadd (tv 2) (tlit 1)))
example : (moveRecS m8 racyP racyP []).isSome = true := by decide
example : moveOKS m8 racyP racyP [] = false := by decide

-- wishes decided inside
def maxWish : List (WAtom M8.Op) := [.eqT 2 (tite (tlt (tv 0) (tv 1)) (tv 1) (tv 0)), .frame [2]]
def maxProg : C := .ite (tlt (tv 0) (tv 1)) (.assign 2 (tv 1)) (.assign 2 (tv 0))
def wrongProg : C := .ite (tlt (tv 0) (tv 1)) (.assign 2 (tv 0)) (.assign 2 (tv 1))
def sideEffect : C := .seq maxProg (.assign 7 (tlit 1))
example : validD m8 maxWish maxProg [] = true := by decide
example : validD m8 maxWish wrongProg [] = false := by decide
example : validD m8 maxWish sideEffect [] = false := by decide
theorem v0 : (Object.mk (holdsD m8 maxWish) maxProg : Object m8).valid m8 := validD_sound m8 (certs := []) (by decide)

-- history
def o1 : Object m8 := ⟨holdsD m8 [], p1⟩
def h1 : Hist m8 := ⟨[], o1, []⟩
example : ((h1.step m8 q1 cs1).map (fun h => cmdBeq m8 h.now.prog q1)) = some true := by decide
example : ((h1.step m8 q1 cs1).map (fun h => cmdBeq m8 (h.undo m8).now.prog p1)) = some true := by decide
example : ((h1.step m8 q1 cs1).map (fun h => cmdBeq m8 ((h.undo m8).redo m8).now.prog q1)) = some true := by decide
example : (h1.step m8 q1 []).isNone = true := by decide

-- fuel, untrusted proposers, honest "can't"
def tag : Verdict m8 → Nat
  | .built _ => 0
  | .noProposal => 1
  | .outOfFuel => 2
def goalQ1 : Object m8 → Bool := fun o => cmdBeq m8 o.prog q1
def goodProp : Proposer m8 := fun _ _ => some (q1, cs1)
def garbage : Proposer m8 := fun _ _ => some (.assign 5 (tlit 9), [[comm01]])
def silent : Proposer m8 := fun _ _ => none
example : tag (search m8 goodProp goalQ1 3 o1) = 0 := by decide
example : tag (search m8 garbage goalQ1 3 o1) = 2 := by decide
example : tag (search m8 silent goalQ1 3 o1) = 1 := by decide
example : tag (search m8 goodProp goalQ1 0 o1) = 2 := by decide
example : tag (search m8 goodProp (fun _ => true) 0 o1) = 0 := by decide

-- an invalid move is refused for EVERY certificate list (a proof, not a test)
def pI : C := .assign 5 (tadd (tv 4) (tlit 0))
def qI : C := .assign 5 (tv 4)
theorem pI_qI_differ : ∃ s, den pI s ≠ den qI s := by
  refine ⟨fun k => if k = 4 then 300 else 0, ?_⟩
  intro h
  have := congrFun h 5
  simp [pI, qI, den, upd, M8.ev_add, M8.ev_var, M8.ev_lit] at this
theorem obj_invalid_refused (certs : List (List (Step M8.Op))) : moveOKS m8 pI qI certs = false := by
  cases hm : moveOKS m8 pI qI certs
  · rfl
  · exfalso
    simp only [moveOKS, Bool.and_eq_true] at hm
    obtain ⟨rest, hr⟩ := Option.isSome_iff_exists.mp hm.2
    obtain ⟨s, hs⟩ := pI_qI_differ
    exact hs (moveRecS_sound m8 _ _ _ _ hr s)
end CO3
#print axioms CO3.v0
#print axioms CO3.obj_invalid_refused

namespace NEC
open CO3

def pRF : Cmd G8 := .par (.assign 1 (tv 0)) (.assign 2 (tv 0))
def qRacy : Cmd G8 := .par (.assign 1 (tv 0)) (.assign 2 (tv 1))

/-- GUARD NECESSITY 1: without the race guard a kernel-approved move can break the program.
    p copies cell 0 into cells 1 and 2 at the same time (independent).  q copies cell 0 into cell 1 while
    copying cell 1 into cell 2 at the same time (a race).  The kernel proves the two do the same thing
    in the plain reading, but q is racy, so it is NOT built. -/
theorem noRaceGuard_unsound :
    ∃ (L : Wish G8) (p q : Cmd G8) (cs : List (Nat × List (Step M8.Op))),
      BuiltL L p ∧ checkMove m8 p q cs = true ∧ ¬ BuiltL L q := by
  refine ⟨exactly (den pRF), pRF, qRacy, [], ?_, by decide, ?_⟩
  · exact completeL _ _ (raceFreeB_sound m8 _ (by decide)) (fun s => rfl)
  · intro h
    have hr := builtL_rf h
    simp only [qRacy, RaceFree, Indep] at hr
    have := hr.2.2.1 1 (by simp [wr])
    simp [rd, wr, m8_rdE, vars, varsL, M8.tv] at this

/-- GUARD NECESSITY 2: without the kernel's proof, a race-free replacement can still change what the program does. -/
theorem noKernel_unsound :
    ∃ (L : Wish G8) (p q : Cmd G8), BuiltL L p ∧ raceFreeB m8 q = true ∧ ¬ BuiltL L q := by
  refine ⟨exactly (den pI), pI, qI, ?_, by decide, ?_⟩
  · exact completeL _ _ (by simp [RaceFree, pI]) (fun s => rfl)
  · intro h
    obtain ⟨s, hs⟩ := pI_qI_differ
    exact hs (soundL h s).symm

/-- The "x + 0 = x" rule is false without its check (a number can be 300 in a raw cell). -/
theorem addZero_not_unconditional : ¬ (∀ ρ : Nat → Nat, eval M8.I ρ (tadd (tv 0) (tlit 0)) = eval M8.I ρ (tv 0)) := by
  intro h
  have := h (fun _ => 300)
  simp [M8.ev_add, M8.ev_var, M8.ev_lit] at this
end NEC
#print axioms NEC.noRaceGuard_unsound
#print axioms NEC.noKernel_unsound
#print axioms NEC.addZero_not_unconditional

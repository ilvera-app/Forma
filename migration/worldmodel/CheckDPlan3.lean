import InstPlanD
open Kernel World3 Loose TmLang Bridge3 M8 Inst8 Obj3 Plan3 DPlan3 DPlan3.PlanD InstPlanD

#print axioms DPlan3.PlanD.okD_sound
#print axioms DPlan3.splitSeqD_sound
#print axioms DPlan3.splitIteD_sound
#print axioms DPlan3.sumW_sound
#print axioms DPlan3.PlanD.zoomInD_sound
#print axioms DPlan3.PlanD.zoomOutD_sound
#print axioms DPlan3.PlanD.final_built
#print axioms DPlan3.PlanD.toP_fillAt
#print axioms DPlan3.PlanD.refineD_sound
#print axioms DPlan3.PlanD.OkPlan.final
#print axioms DPlan3.PlanD.OkPlan.refine_wish
#print axioms DPlan3.PlanD.OkPlan.zoomIn_wish
#print axioms DPlan3.PlanD.OkPlan.zoomOut_wish
#print axioms InstPlanD.chain_correct
#print axioms InstPlanD.chain_all_accepted
#print axioms InstPlanD.refine_wrong_wish_refused
#print axioms InstPlanD.refine_too_many_cells_refused
#print axioms InstPlanD.refine_bad_node_refused
#print axioms InstPlanD.refine_ok_twin
#print axioms InstPlanD.top_ok
#print axioms InstPlanD.both_ok
#print axioms InstPlanD.final_meets_wish
#print axioms InstPlanD.flow_ok
#print axioms InstPlanD.flow2_ok
#print axioms InstPlanD.flow2_nocert_refused
#print axioms InstPlanD.flowBad_refused
#print axioms InstPlanD.choice_ok
#print axioms InstPlanD.choiceBad_refused
#print axioms InstPlanD.overlapping_parts_refused

namespace NEC
/-! Each part of the running split check is NECESSARY: a copy of the check with that part removed accepts a parent wish that is FALSE. -/

abbrev WA := WAtom M8.Op

/-- The check without "the cells the parts leave open must not be trusted". -/
def sumW_noBad (w : List WA) (S : Nat → Tm M8.Op) : Nat → Tm M8.Op :=
  fun k => match defOf w k with | some t => subst S t | none => S k
def splitNoBad (L A B : List WA) : Bool :=
  let S1 := sumW_noBad A (fun i => .var i)
  let S2 := sumW_noBad B S1
  L.all (fun a => match a with
    | .eqT k t => m8.check (S2 k) t []
    | .frame ks => frameWithin A ks && frameWithin B ks)

abbrev nA : List WA := [.frame [5]]                       -- part 1 may change cell 5 arbitrarily
abbrev nB : List WA := [.eqT 3 (tv 5), .frame [3]]        -- part 2 copies cell 5 into cell 3
abbrev nL : List WA := [.eqT 3 (tv 5), .frame [3, 5]]     -- the (FALSE) parent claim: cell 3 = the ORIGINAL cell 5

theorem noBad_accepts_false : splitNoBad nL nA nB = true := by decide
theorem real_check_refuses : splitSeqD m8 nL nA nB [] = false := by decide

theorem nL_is_false : ∃ s s1 s2 : Store G8, holdsD m8 nA s s1 ∧ holdsD m8 nB s1 s2 ∧ ¬ holdsD m8 nL s s2 := by
  refine ⟨fun _ => 0, fun k => if k = 5 then 7 else 0, fun k => if k = 5 then 7 else if k = 3 then 7 else 0, ?_, ?_, ?_⟩
  · simp [holdsD, WAtom.holds]
  · simp [holdsD, WAtom.holds, m8_I, M8.ev_var]
    intro k hk; simp [hk]
  · simp [holdsD, WAtom.holds, m8_I, M8.ev_var]

/-- The check without the frame test. -/
def splitNoFrame (L A B : List WA) : Bool :=
  let r := sumSeq A B
  L.all (fun a => match a with
    | .eqT k t => !(r.2 k) && m8.check (r.1 k) t []
    | .frame _ => true)

abbrev fA : List WA := [.eqT 2 (tv 0), .frame [2, 4]]      -- part 1 also may change cell 4
abbrev fB : List WA := [.eqT 3 (tv 1), .frame [3]]
abbrev fL : List WA := [.eqT 2 (tv 0), .frame [2, 3]]      -- (FALSE) parent claim: nothing but cells 2 and 3 changes

theorem noFrame_accepts_false : splitNoFrame fL fA fB = true := by decide
theorem real_check_refuses_frame : splitSeqD m8 fL fA fB [] = false := by decide

theorem fL_is_false : ∃ s s1 s2 : Store G8, holdsD m8 fA s s1 ∧ holdsD m8 fB s1 s2 ∧ ¬ holdsD m8 fL s s2 := by
  refine ⟨fun _ => 0, fun k => if k = 4 then 9 else 0, fun k => if k = 4 then 9 else 0, ?_, ?_, ?_⟩
  · simp [holdsD, WAtom.holds, m8_I, M8.ev_var]
  · simp [holdsD, WAtom.holds, m8_I, M8.ev_var]
  · simp [holdsD, WAtom.holds, m8_I, M8.ev_var]

end NEC

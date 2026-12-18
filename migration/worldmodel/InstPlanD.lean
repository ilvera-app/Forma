import DPlan3
import Inst8
open Kernel World3 Loose TmLang Bridge3 M8 Inst8 Obj3 Plan3 DPlan3 DPlan3.PlanD

namespace InstPlanD

def st (r : Nat) (σ : List M8.T) (path : List Nat := []) : Step M8.Op := ⟨r, true, σ, path⟩

abbrev WA := WAtom M8.Op
abbrev P := PlanD m8

/-! ### Independent parts at the same time -/
def rootW : List WA := [.eqT 2 (tv 0), .eqT 3 (tv 1), .frame [2, 3]]
def aW : List WA := [.eqT 2 (tv 0), .frame [2]]
def bW : List WA := [.eqT 3 (tv 1), .frame [3]]

def top : P := .par rootW aW bW (.hole aW [0] [2]) (.hole bW [1] [3]) []

theorem top_ok : top.okD = true := by decide

def c1 : Cmd G8 := .assign 2 (tv 0)
def c2 : Cmd G8 := .assign 3 (tv 1)

def left_in : P := (zoomInD top [false] c1 []).getD top
def both_in : P := (zoomInD left_in [true] c2 []).getD left_in

theorem left_isSome : (zoomInD top [false] c1 []).isSome = true := by decide
theorem right_isSome : (zoomInD left_in [true] c2 []).isSome = true := by decide
theorem both_ok : both_in.okD = true := by decide
theorem both_has_code : both_in.toP.toCmd.isSome = true := by decide
theorem top_has_no_code : top.toP.toCmd.isNone = true := by decide

/-- A program built through two running zoom-ins meets the whole wish: the statement, not the test. -/
theorem final_meets_wish : ∀ c, both_in.toP.toCmd = some c → BuiltL (holdsD m8 rootW) c :=
  fun c hc => final_built both_in c (okD_sound _ both_ok) hc

/-- Zoom out again: always accepted, nothing re-checked. -/
theorem zoom_out_isSome : (zoomOutD both_in [false]).isSome = true := by decide

/-! ### Building the same thing from ONE hole, only with local moves, and keeping the proof along -/
def start : OkPlan m8 := OkPlan.start rootW [0, 1] [2, 3]
def s1 : Option (OkPlan m8) := start.refine [] top
def s2 : Option (OkPlan m8) := s1.bind (fun o => o.zoomIn [false] c1 [])
def s3 : Option (OkPlan m8) := s2.bind (fun o => o.zoomIn [true] c2 [])
theorem chain_all_accepted : s3.isSome = true := by decide

/-- Whatever program comes out at the end of the chain is correct for the ORIGINAL wish, with no whole-plan check ever run. -/
theorem chain_correct : ∀ o, s3 = some o → ∀ c, o.p.toP.toCmd = some c → BuiltL (holdsD m8 rootW) c := by
  intro o ho c hc
  have h := o.final c hc
  have w3 : o.p.toP.wish = holdsD m8 rootW := by
    simp only [s3, s2, s1, Option.bind_eq_some_iff] at ho
    obtain ⟨o2, ⟨o1, h1, h2⟩, h3⟩ := ho
    rw [OkPlan.zoomIn_wish h3, OkPlan.zoomIn_wish h2, OkPlan.refine_wish h1]
    rfl
  rw [w3] at h
  exact h

/-! ### Refusals (as yes/no, no proof needed) -/
theorem wrong_code_refused : (zoomInD top [false] (.assign 2 (tlit 7)) []).isNone = true := by decide
theorem outside_cells_refused : (zoomInD top [false] (.assign 3 (tv 0)) []).isNone = true := by decide
theorem not_a_hole_refused : (zoomInD left_in [false] c1 []).isNone = true := by decide
theorem no_such_place_refused : (zoomInD top [false, false] c1 []).isNone = true := by decide
theorem wrong_root_wish_refused :
    (PlanD.par [.eqT 2 (tv 1), .eqT 3 (tv 1), .frame [2, 3]] aW bW (.hole aW [0] [2]) (.hole bW [1] [3]) [] : P).okD = false := by decide
theorem overlapping_parts_refused :
    (PlanD.par [.eqT 2 (tv 0), .frame [2]] aW aW (.hole aW [0] [2]) (.hole aW [1] [2]) [] : P).okD = false := by decide

/-- Same two parts one after the other are fine: so the refusal above is about the overlap alone. -/
theorem overlap_as_seq_ok :
    (PlanD.seq [.eqT 2 (tv 0), .frame [2]] aW aW (.hole aW [0] [2]) (.hole aW [1] [2]) [] : P).okD = true := by decide

/-! ### Data flows from one part to the next: the check pushes the first part's result through the second -/
def fA : List WA := [.eqT 2 (tadd (tv 0) (tlit 1)), .frame [2]]
def fB : List WA := [.eqT 3 (tmul (tv 2) (tlit 2)), .frame [3]]
def fRoot : List WA := [.eqT 2 (tadd (tv 0) (tlit 1)), .eqT 3 (tmul (tadd (tv 0) (tlit 1)) (tlit 2)), .frame [2, 3]]
def flow : P := .seq fRoot fA fB (.hole fA [0] [2]) (.hole fB [2] [3]) []
theorem flow_ok : flow.okD = true := by decide

/-- The parent wants it written another way: the kernel needs ONE rewrite step (2 * x = x * 2), supplied as a certificate. -/
def fRoot2 : List WA := [.eqT 2 (tadd (tv 0) (tlit 1)), .eqT 3 (tmul (tlit 2) (tadd (tv 0) (tlit 1))), .frame [2, 3]]
def flow2 : P := .seq fRoot2 fA fB (.hole fA [0] [2]) (.hole fB [2] [3]) [(3, [st 2 [tadd (tv 0) (tlit 1), tlit 2]])]
theorem flow2_ok : flow2.okD = true := by decide
/-- ... and with no certificate it is refused. -/
def flow2_nocert : P := .seq fRoot2 fA fB (.hole fA [0] [2]) (.hole fB [2] [3]) []
theorem flow2_nocert_refused : flow2_nocert.okD = false := by decide
/-- A wrong root wish (the first part's result is forgotten: cell 3 = (x) * 2) is refused. -/
def fRootBad : List WA := [.eqT 2 (tadd (tv 0) (tlit 1)), .eqT 3 (tmul (tv 0) (tlit 2)), .frame [2, 3]]
def flowBad : P := .seq fRootBad fA fB (.hole fA [0] [2]) (.hole fB [2] [3]) []
theorem flowBad_refused : flowBad.okD = false := by decide
/-- Writing the parent's frame too small (cell 3 left out) is refused. -/
def fRootSmall : List WA := [.eqT 2 (tadd (tv 0) (tlit 1)), .eqT 3 (tmul (tadd (tv 0) (tlit 1)) (tlit 2)), .frame [2]]
def flowSmall : P := .seq fRootSmall fA fB (.hole fA [0] [2]) (.hole fB [2] [3]) []
theorem flowSmall_refused : flowSmall.okD = false := by decide

/-- Refining a hole with a sub-plan: three ways to be refused, each alone. -/
theorem refine_wrong_wish_refused :
    ((OkPlan.start [.eqT 2 (tv 0), .frame [2, 3]] [0, 1] [2, 3] : OkPlan m8).refine [] top).isNone = true := by decide
theorem refine_too_many_cells_refused :
    ((OkPlan.start rootW [0, 1] [2] : OkPlan m8).refine [] top).isNone = true := by decide
theorem refine_bad_node_refused :
    ((OkPlan.start fRootBad [0] [2, 3] : OkPlan m8).refine [] flowBad).isNone = true := by decide
/-- ... and the same refinements pass when the hole's wish and cells are right. -/
theorem refine_ok_twin : ((OkPlan.start rootW [0, 1] [2, 3] : OkPlan m8).refine [] top).isSome = true := by decide

/-! ### A choice: cell 2 = (if cell 0 then cell 1 else 5) -/
def iRoot : List WA := [.eqT 2 (tite (tv 0) (tv 1) (tlit 5)), .frame [2]]
def iA : List WA := [.eqT 2 (tv 1), .frame [2]]
def iB : List WA := [.eqT 2 (tlit 5), .frame [2]]
def choice : P := .ite iRoot iA iB (tv 0) (.hole iA [1] [2]) (.hole iB [] [2]) []
theorem choice_ok : choice.okD = true := by decide
def choiceBad : P := .ite iRoot iB iA (tv 0) (.hole iB [] [2]) (.hole iA [1] [2]) []
theorem choiceBad_refused : choiceBad.okD = false := by decide

end InstPlanD

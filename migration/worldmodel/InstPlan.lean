import Plan3
import Inst8L
open Kernel World3 TmLang Bridge3 M8 Inst8 Loose Plan3 Inst8L

namespace InstPlan
attribute [local simp] G_ev M8.ev_var M8.ev_lit M8.ev_add M8.ev_mul M8.ev_lt M8.ev_ite m8_I m8_isZero

/-- THE SPLIT CHECK OF THE ROOT: the two parts run at the same time, their loose wishes put together stay inside the whole wish. -/
theorem split23 : ∀ s s1 s2 : Store G8, W2 s s1 → W3 s1 s2 → W23 s s2 := by
  intro s s1 s2 ha hb
  obtain ⟨a1, a2⟩ := ha
  obtain ⟨b1, b2⟩ := hb
  refine ⟨?_, ?_, ?_⟩
  · rw [b2 2 (by decide)]; exact a1
  · have e0 := a2 0 (by decide)
    have e1 := a2 1 (by decide)
    rcases b1 with h | h
    · left; rw [h, e0]
    · right; rw [h, e1]
  · intro k hk2 hk3
    rw [b2 k hk3, a2 k hk2]

/-- Zoomed OUT: the root knows the two parts only as holes (wish + cells). -/
def top : Plan G8 := .par W23 W2 W3 (.hole W2 [0] [2]) (.hole W3 [1] [3])

theorem top_ok : top.ok := by
  refine ⟨rfl, rfl, trivial, trivial, ?_, split23⟩
  refine ⟨fun k hk => ?_, fun k hk => ?_⟩
  · simp [Plan.wrP, Plan.rdP] at hk ⊢; subst hk; decide
  · simp [Plan.wrP, Plan.rdP] at hk ⊢; subst hk; decide

/-- There is no program yet: zoomed out means holes. -/
theorem top_no_code : top.toCmd = none := by simp [top, Plan.toCmd]

/-- ZOOM IN on the left hole.  Only `assign 2 (tv 0)` is checked (against its own small wish). -/
def left_in : Plan G8 := top.fillAt [false] (.leaf W2 (.assign 2 (tv 0)))

theorem left_in_ok : left_in.ok ∧ left_in.wish = W23 :=
  zoom_in_ok [false] top W2 [0] [2] (.assign 2 (tv 0)) top_ok rfl part2_ok
    (by intro k hk; simp [rd, m8_rdE, vars, M8.tv] at hk ⊢; exact hk)
    (by intro k hk; simp [wr] at hk ⊢; exact hk)

/-- ZOOM IN on the right hole as well. -/
def both_in : Plan G8 := left_in.fillAt [true] (.leaf W3 (.assign 3 (tv 1)))

theorem both_in_ok : both_in.ok ∧ both_in.wish = W23 :=
  zoom_in_ok [true] left_in W3 [1] [3] (.assign 3 (tv 1)) left_in_ok.1 rfl part3_ok
    (by intro k hk; simp [rd, m8_rdE, vars, M8.tv] at hk ⊢; exact hk)
    (by intro k hk; simp [wr] at hk ⊢; exact hk)

/-- No holes left: a real program comes out, and it IS built for the whole wish (and so races-free and correct). -/
theorem both_in_program : both_in.toCmd = some (.par (.assign 2 (tv 0)) (.assign 3 (tv 1))) := by
  simp [both_in, left_in, top, Plan.fillAt, Plan.toCmd]

theorem final_built : BuiltL W23 (.par (.assign 2 (tv 0)) (.assign 3 (tv 1))) := by
  have := ok_sound both_in (.par (.assign 2 (tv 0)) (.assign 3 (tv 1))) both_in_ok.1 both_in_program
  rw [both_in_ok.2] at this
  exact this

/-- ZOOM OUT again at the left: the code goes away, the wish and cells stay, nothing is re-checked. -/
theorem zoom_out_again : (both_in.fillAt [false] (.hole W2 [0] [2])).ok ∧
    (both_in.fillAt [false] (.hole W2 [0] [2])).wish = W23 :=
  zoom_out_ok [false] both_in (.leaf W2 (.assign 2 (tv 0))) both_in_ok.1 rfl

/-! ### Refusals: the only ways to get a wrong zoom-in -/

/-- Code that does not meet the hole's wish cannot go in (the hole's own wish is the only thing that is checked, and it fails). -/
theorem wrong_code_refused : ¬ BuiltL W2 (.assign 2 (tlit 7) : Cmd G8) := fun h => by
  have := soundL h (fun _ => 0)
  obtain ⟨h1, _⟩ := this
  simp [den, upd] at h1

/-- Code that reaches OUTSIDE the cells the hole promised cannot go in: writing cell 3 into the left hole
    would race with the right part.  The promise (`Sub (wr c) W`) fails ... -/
theorem outside_cells_refused : ¬ (Sub (wr (Cmd.assign 3 (tv 0) : Cmd G8)) [2]) := by
  intro h
  have := h 3 (by simp [wr])
  simp at this

/-- ... and if it went in anyway, the parent's independence check would be false. -/
theorem clash_if_it_went_in :
    ¬ IndepP (Plan.leaf W2 (Cmd.assign 3 (tv 0) : Cmd G8)) (Plan.leaf W3 (Cmd.assign 3 (tv 1) : Cmd G8)) := by
  intro h
  have := (h.1 3 (by simp [Plan.wrP, wr])).2
  simp [Plan.wrP, wr] at this

end InstPlan

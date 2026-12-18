import InstPlan
open Kernel World3 TmLang Bridge3 M8 Inst8 Loose Plan3 Inst8L InstPlan

/-! Axiom prints: only the 3 standard ones, nothing unfinished. -/
#print axioms Plan3.ok_sound
#print axioms Plan3.toCmd_fp
#print axioms Plan3.fillAt_ok
#print axioms Plan3.zoom_out_ok
#print axioms Plan3.zoom_in_ok
#print axioms InstPlan.top_ok
#print axioms InstPlan.left_in_ok
#print axioms InstPlan.both_in_ok
#print axioms InstPlan.both_in_program
#print axioms InstPlan.final_built
#print axioms InstPlan.zoom_out_again
#print axioms InstPlan.wrong_code_refused
#print axioms InstPlan.outside_cells_refused
#print axioms InstPlan.clash_if_it_went_in

namespace NEC
open Plan3

/-- Loose wishes with no "nothing else changed" part: the plan is fine, and a child that
    secretly also writes cell 3 still meets its own wish.  -/
abbrev LP2 : Wish G8 := fun s s' => s' 2 = s 0
abbrev LP3 : Wish G8 := fun s s' => s' 3 = s 1
abbrev Wany : Wish G8 := fun _ _ => True

def pTop : Plan G8 := .par Wany LP2 LP3 (.hole LP2 [0] [2]) (.hole LP3 [1] [3])
def sneaky : Plan G8 := .leaf LP2 (.seq (.assign 3 (tlit 7)) (.assign 2 (tv 0)))

theorem pTop_ok : pTop.ok := by
  refine ⟨rfl, rfl, trivial, trivial, ?_, fun _ _ _ _ _ => trivial⟩
  refine ⟨fun k hk => ?_, fun k hk => ?_⟩
  · simp [Plan.wrP, Plan.rdP, pTop] at hk ⊢; subst hk; decide
  · simp [Plan.wrP, Plan.rdP, pTop] at hk ⊢; subst hk; decide

theorem sneaky_ok : sneaky.ok := by
  show BuiltL LP2 _
  rw [builtL_iff]
  refine ⟨⟨trivial, trivial⟩, fun s => ?_⟩
  simp [LP2, den, upd, M8.ev_var, M8.ev_lit, m8_I]

/-- WITHOUT the cell promise (`Sub r.wrP old.wrP`) the zoom-in is WRONG: all other conditions hold, and the whole plan is not ok. -/
theorem footprint_needed :
    ∃ (p old r : Plan G8) (t : List Bool), p.ok ∧ p.getAt t = some old ∧ r.ok ∧ r.wish = old.wish ∧ ¬ (p.fillAt t r).ok := by
  refine ⟨pTop, .hole LP2 [0] [2], sneaky, [false], pTop_ok, rfl, sneaky_ok, rfl, ?_⟩
  intro h
  obtain ⟨_, _, _, _, hI, _⟩ := h
  have := (hI.1 3 (by simp [pTop, sneaky, Plan.fillAt, Plan.wrP, wr])).2
  simp [pTop, sneaky, Plan.fillAt, Plan.wrP, wr] at this

/-- WITHOUT the same-wish condition the zoom-in is WRONG too: a child with another wish passes its own check
    but the parent's split check no longer says anything about it. -/
theorem same_wish_needed :
    ∃ (p old r : Plan G8) (t : List Bool), p.ok ∧ p.getAt t = some old ∧ r.ok ∧ ¬ (p.fillAt t r).ok := by
  refine ⟨pTop, .hole LP2 [0] [2], .leaf Wany .skip, [false], pTop_ok, rfl, ?_, ?_⟩
  · exact BuiltL.skip (fun _ => trivial)
  · intro h
    have h1 : (Wany : Wish G8) = LP2 := h.1
    have := congrFun (congrFun h1 (fun _ => 0)) (fun k => if k = 2 then 1 else 0)
    simp at this

end NEC

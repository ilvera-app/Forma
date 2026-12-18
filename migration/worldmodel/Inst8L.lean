import Obj3
import Outside3
import M8
import Inst8
open Kernel World3 TmLang Bridge3 M8 Inst8 Loose

namespace Inst8L
attribute [local simp] G_ev M8.ev_var M8.ev_lit M8.ev_add M8.ev_mul M8.ev_lt M8.ev_ite m8_I m8_isZero

/-! ### A wish with several right answers -/

/-- "Cell 2 ends as a copy of cell 0 or of cell 1."  Either is fine. -/
abbrev Pick : Wish G8 := fun s s' => s' 2 = s 0 ∨ s' 2 = s 1

abbrev copy0 : Cmd G8 := .assign 2 (tv 0)
abbrev copy1 : Cmd G8 := .assign 2 (tv 1)
abbrev junk  : Cmd G8 := .assign 2 (tlit 7)

theorem copy0_ok : BuiltL Pick copy0 :=
  BuiltL.assign (G := G8) 2 (tv 0) (fun s => Or.inl (by simp [upd]))

theorem copy1_ok : BuiltL Pick copy1 :=
  BuiltL.assign (G := G8) 2 (tv 1) (fun s => Or.inr (by simp [upd]))

/-- Both answers are correct AND they really are different answers. -/
theorem two_right_answers : ∃ s, den copy0 s ≠ den copy1 s :=
  ⟨fun k => k, fun h => by
    have := congrFun h 2
    simp [den, upd] at this⟩

/-- A wrong answer is refused: "cell 2 := 7" does not meet the wish
    (start with all cells 0: it gives 7, but the wish needs 0). -/
theorem junk_rejected : ¬ BuiltL Pick junk := fun h => by
  have := soundL h (fun _ => 0)
  simp [den, upd] at this

/-! ### Why the split check needs "what stays the same" -/

/-- Part 1 of a split: sets cell 2 to a copy of cell 0 or 1 AND touches nothing else. -/
abbrev W2 : Wish G8 := fun s s' => (s' 2 = s 0 ∨ s' 2 = s 1) ∧ ∀ k, k ≠ 2 → s' k = s k
/-- Part 2 of a split: the same for cell 3. -/
abbrev W3 : Wish G8 := fun s s' => (s' 3 = s 0 ∨ s' 3 = s 1) ∧ ∀ k, k ≠ 3 → s' k = s k
/-- The whole wish: both cells filled, nothing else changed. -/
abbrev W23 : Wish G8 := fun s s' =>
  (s' 2 = s 0 ∨ s' 2 = s 1) ∧ (s' 3 = s 0 ∨ s' 3 = s 1) ∧ ∀ k, k ≠ 2 → k ≠ 3 → s' k = s k

theorem part2_ok : BuiltL W2 (.assign 2 (tv 0)) :=
  BuiltL.assign (G := G8) 2 (tv 0) (fun s => ⟨Or.inl (by simp [upd]), fun k hk => by simp [upd, hk]⟩)

theorem part3_ok : BuiltL W3 (.assign 3 (tv 1)) :=
  BuiltL.assign (G := G8) 3 (tv 1) (fun s => ⟨Or.inr (by simp [upd]), fun k hk => by simp [upd, hk]⟩)

/-- The two parts run AT THE SAME TIME.  The parent checks once: independent, and the
    two loose wishes put together stay inside the whole wish. -/
theorem parallel_loose :
    BuiltL W23 (.par (.assign 2 (tv 0)) (.assign 3 (tv 1))) :=
  BuiltL.par (G := G8) (A := W2) (B := W3) part2_ok part3_ok
    (by simp [Indep, wr, rd, m8_rdE, vars, varsL, M8.tv, M8.tlit, M8.tadd, M8.tmul, M8.tlt])
    (by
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
        rw [b2 k hk3, a2 k hk2])

/-- Without the "nothing else changed" part, the same split check FAILS:
    part 1 could scribble on cell 0, and then part 2 copies the scribble. -/
theorem no_frame_split_fails :
    ¬ (∀ s s1 s2 : Store G8,
        (s1 2 = s 0 ∨ s1 2 = s 1) → (s2 3 = s1 0 ∨ s2 3 = s1 1) →
        ((s2 2 = s 0 ∨ s2 2 = s 1) ∧ (s2 3 = s 0 ∨ s2 3 = s 1))) := by
  intro h
  have := h (fun k => k) (fun k => if k = 2 then 0 else if k = 0 then 99 else k)
    (fun k => if k = 3 then 99 else if k = 2 then 0 else if k = 0 then 99 else k)
    (by simp) (by simp)
  simp at this


abbrev Pick2 : Wish G8 := fun s s' => s' 2 = s 0 ∧ s' 2 = s 1

theorem pick2_impossible : Impossible Pick2 :=
  ⟨fun k => k, fun s' h => by
    obtain ⟨h1, h2⟩ := h
    have := h1.symm.trans h2
    simp at this⟩

/-- Ask what should happen when they differ: "if they are equal, copy" is solvable. -/
abbrev Pick2' : Wish G8 := fun s s' => s 0 = s 1 → (s' 2 = s 0 ∧ s' 2 = s 1)

theorem pick2'_ok : BuiltL Pick2' copy0 :=
  BuiltL.assign (G := G8) 2 (tv 0) (fun s hE => ⟨by simp [upd], by simp [upd, hE]⟩)

theorem pick_not_impossible : ¬ Impossible Pick := built_not_impossible copy0_ok


end Inst8L

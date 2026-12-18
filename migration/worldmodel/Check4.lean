import Loose
open World2 Loose

-- POSITIVE: which axioms do the loose-wish theorems rest on?
#print axioms Loose.soundL
#print axioms Loose.completeL
#print axioms Loose.builtL_iff
#print axioms Loose.runs_meet
#print axioms Loose.tight_to_loose
#print axioms Loose.loose_to_tight
#print axioms Loose.weaken
#print axioms Loose.both
#print axioms Loose.two_right_answers
#print axioms Loose.junk_rejected
#print axioms Loose.parallel_loose
#print axioms Loose.no_frame_split_fails
#print axioms Loose.impossible_not_built
#print axioms Loose.impossible_no_program
#print axioms Loose.pick2_impossible
#print axioms Loose.pick2'_ok

-- NEGATIVE CONTROLS.  Each of the six blocks below must make Lean report an error.
namespace Ctl

-- C1: `seq` WITHOUT the composition check
inductive B1 : Wish → Cmd → Prop where
  | skip {L : Wish} (hL : ∀ s, L s s) : B1 L .skip
  | seq {L A B : Wish} {p q : Cmd} (hA : B1 A p) (hB : B1 B q) : B1 L (.seq p q)

theorem c1 {L : Wish} {c : Cmd} (h : B1 L c) : ∀ s, L s (den c s) := by
  induction h with
  | skip hL => intro s; exact hL s
  | @seq L A B p q hA hB ihA ihB => intro s; show L s (den q (den p s)); exact ihB (den p s)

-- C2: `par` WITHOUT the independence check
inductive B2 : Wish → Cmd → Prop where
  | skip {L : Wish} (hL : ∀ s, L s s) : B2 L .skip
  | par {L A B : Wish} {p q : Cmd} (hA : B2 A p) (hB : B2 B q)
      (hL : ∀ s s1 s2, A s s1 → B s1 s2 → L s s2) : B2 L (.par p q)

theorem c2 {L : Wish} {c : Cmd} (h : B2 L c) : RaceFree c := by
  induction h with
  | skip _ => trivial
  | par _ _ _ ihA ihB => exact ⟨ihA, ihB, by simp [Indep]⟩

-- C3: `ite` WITHOUT the check for the else-branch
inductive B3 : Wish → Cmd → Prop where
  | skip {L : Wish} (hL : ∀ s, L s s) : B3 L .skip
  | ite {L A B : Wish} {e : Ex} {p q : Cmd} (hA : B3 A p) (hB : B3 B q)
      (hLA : ∀ s s', ev e s ≠ 0 → A s s' → L s s') : B3 L (.ite e p q)

theorem c3 {L : Wish} {c : Cmd} (h : B3 L c) : ∀ s, L s (den c s) := by
  induction h with
  | skip hL => intro s; exact hL s
  | @ite L A B e p q hA hB hLA ihA ihB =>
    intro s
    by_cases hc : ev e s = 0
    · have : den (.ite e p q) s = den q s := by simp [den, hc]
      rw [this]
      exact ihB s
    · have : den (.ite e p q) s = den p s := by simp [den, hc]
      rw [this]
      exact hLA s _ hc (ihA s)

-- C4: claim a wish with a solution is impossible
example : Impossible Pick := ⟨fun k => k, fun s' h => by simp at h⟩

-- C5: claim a wrong program meets the wish
example : BuiltL Pick junk := BuiltL.assign 2 (.lit 7) (fun s => Or.inl (by simp [upd, ev]))

-- C6: claim that tightening a wish is free (only loosening is)
example : BuiltL Pick copy0 → BuiltL (exactly (den copy1)) copy0 :=
  fun h => weaken h (fun s s' h2 => by simp at *)

end Ctl

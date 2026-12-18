/-
  LOOSE WISHES  =  a wish that allows many right answers   (built on WorldModel2.lean)

  The question for this step: a wish is often not "do exactly this".  It is "end up in any of
  these acceptable states".  Can the AI pick one, can the splitting rules stay correct, and can
  the framework say "this wish cannot be met" instead of pretending?

  The model
    * A loose wish `L s s'` says: starting from store `s`, ending in store `s'` is acceptable.
    * `BuiltL L c`: program `c` was made by legal splits of `L`.  Every split has ONE check, done by
      the parent:  seq/par: "what part 1 allows, then what part 2 allows, stays inside L".
      par also needs the independence rule from WorldModel2.  ite: each branch stays inside L.
    * The chosen program is still exact and race-free: one answer, the same in every interleaving.
      The looseness is only in WHICH acceptable answer gets chosen, never in what the program does.

  What Lean's checker establishes if this file compiles:
    1. `soundL`: a program built by legal splits ends inside the wish, from every start.
       `runs_meet`: and so does EVERY interleaving of it.
    2. `completeL`, `builtL_iff`: the splits lose nothing.  A program is built by legal splits
       exactly when it is race-free and ends inside the wish.  So the rules never hide a solution
       (inside this language and this independence rule).
    3. `tight_to_loose`, `loose_to_tight`: the old exact contracts (BuiltC) are the special case
       "exactly T".  Nothing from before is lost.
    4. `weaken`: a program that meets a wish also meets any more generous wish.
       `both`: a program that meets two wishes meets both at once.
    5. Several right answers: `copy0_ok`, `copy1_ok`, `two_right_answers` (both correct, and they
       really differ).  `junk_rejected`: a wrong answer is refused.
    6. A parallel split of a loose wish: `parallel_loose`.  It only works because each part also says
       "nothing else changes".  `no_frame_split_fails` proves that without that part the very same
       split check fails (part 1 could scribble on a cell part 2 reads).
    7. "I can't": `Impossible L` = some start leaves no acceptable result.
       `impossible_not_built`: then no program built by legal splits meets it.
       `impossible_no_program`: and no program of ANY kind does (even racy ones).
       `built_not_impossible`: the framework never calls a solvable wish impossible.
       `pick2_impossible`: "copy cell 0 AND cell 1" cannot be met (they can differ).
       `pick2'_ok`: the same wish with the missing case answered ("if they are equal") can.

  CHECKED by Lean 4.36.0 on 2026-11-22: exit code 0, no errors, no warnings, no `sorry`.
  #print axioms: only Lean's three standard ones (propext, Quot.sound, Classical.choice).
  Negative controls (Check4.lean), all correctly REJECTED by Lean:
    - `seq` split without the composition check: soundness cannot be proved
    - `par` split without the independence check: race-freedom cannot be proved
    - `ite` split without the else-branch check: soundness cannot be proved
    - claiming a solvable wish is impossible
    - claiming a wrong program ("cell 2 := 7") meets the wish
    - claiming that making a wish STRICTER is free (only making it more generous is)

  SCOPE (what this does NOT cover yet):
    - The split checks are proof obligations here.  Nothing in this file DECIDES them inside the AI;
      in the real system they must be checked by the framework itself, for the wishes it can express.
    - No search: this file says which splits are legal.  It does not find programs.
    - A wish says only how the start store relates to the end store.  Nothing about the outside
      world, input/output, failures, or behaviour over time.
    - "Impossible" is certified only by a witness start (one start with no acceptable result).
      Another kind of "can't" is NOT covered: a wish that is fine at every start, but that no program
      in this small language can meet.  Also not covered: the reasoning-time limit.
    - Wishes must name what stays the same (see item 6).  Nothing yet writes that part for you.
    - Same limits as WorldModel2: the independence rule is sufficient, not necessary; steps are
      coarse; no loops or lists here (v1 has them; not merged); numbers are mod 256 in expressions.
-/

import WorldModel2
open World2

namespace Loose

/-! ### A loose wish -/

/-- A LOOSE wish: from the start store `s`, any store `s'` with `L s s'` is an acceptable result. -/
abbrev Wish := Store → Store → Prop

/-- The old tight wish "exactly `T`", written as a loose one. -/
abbrev exactly (T : CC) : Wish := fun s s' => s' = T s

/-- `BuiltL L c`: command `c` was made by LEGAL SPLITS of the loose wish `L`.
    Every split has a check that the parent does ONCE:
      * `seq` / `par`: whatever the first part allows, followed by whatever the second part allows,
        must be inside `L`  (`hL`).   `par` also needs the independence check (`hI`).
      * `ite`: on each branch, what the branch allows must be inside `L` (only where that branch runs). -/
inductive BuiltL : Wish → Cmd → Prop where
  | skip {L : Wish} (hL : ∀ s, L s s) : BuiltL L .skip
  | assign {L : Wish} (c : Nat) (e : Ex) (hL : ∀ s, L s (upd s c (ev e s))) :
      BuiltL L (.assign c e)
  | store {L : Wish} (c v : Nat) (hL : ∀ s, L s (upd s c v)) : BuiltL L (.store c v)
  | seq {L A B : Wish} {p q : Cmd} (hA : BuiltL A p) (hB : BuiltL B q)
      (hL : ∀ s s1 s2, A s s1 → B s1 s2 → L s s2) : BuiltL L (.seq p q)
  | par {L A B : Wish} {p q : Cmd} (hA : BuiltL A p) (hB : BuiltL B q) (hI : Indep p q)
      (hL : ∀ s s1 s2, A s s1 → B s1 s2 → L s s2) : BuiltL L (.par p q)
  | ite {L A B : Wish} {e : Ex} {p q : Cmd} (hA : BuiltL A p) (hB : BuiltL B q)
      (hLA : ∀ s s', ev e s ≠ 0 → A s s' → L s s')
      (hLB : ∀ s s', ev e s = 0 → B s s' → L s s') : BuiltL L (.ite e p q)

/-- SOUNDNESS: what is built by legal splits ends (in the plain reading) INSIDE the wish. -/
theorem soundL {L : Wish} {c : Cmd} (h : BuiltL L c) : ∀ s, L s (den c s) := by
  induction h with
  | skip hL => intro s; exact hL s
  | assign c e hL => intro s; exact hL s
  | store c v hL => intro s; exact hL s
  | @seq L A B p q hA hB hL ihA ihB =>
    intro s
    show L s (den q (den p s))
    exact hL s _ _ (ihA s) (ihB _)
  | @par L A B p q hA hB hI hL ihA ihB =>
    intro s
    show L s (den q (den p s))
    exact hL s _ _ (ihA s) (ihB _)
  | @ite L A B e p q hA hB hLA hLB ihA ihB =>
    intro s
    by_cases hc : ev e s = 0
    · have : den (.ite e p q) s = den q s := by simp [den, hc]
      rw [this]
      exact hLB s _ hc (ihB s)
    · have : den (.ite e p q) s = den p s := by simp [den, hc]
      rw [this]
      exact hLA s _ hc (ihA s)

/-- Whatever is built by legal splits passes the footprint rule. -/
theorem builtL_rf {L : Wish} {c : Cmd} (h : BuiltL L c) : RaceFree c := by
  induction h with
  | skip _ => trivial
  | assign _ _ _ => trivial
  | store _ _ _ => trivial
  | seq _ _ _ ihA ihB => exact ⟨ihA, ihB⟩
  | par _ _ hI _ ihA ihB => exact ⟨ihA, ihB, hI⟩
  | ite _ _ _ _ ihA ihB => exact ⟨ihA, ihB⟩

/-- COMPLETENESS: every legal program that ends inside the wish (from every start)
    can be built by legal splits.  The splits lose nothing. -/
theorem completeL : ∀ (c : Cmd) (L : Wish), RaceFree c → (∀ s, L s (den c s)) → BuiltL L c
  | .skip, _, _, h => BuiltL.skip (fun s => h s)
  | .assign c e, _, _, h => BuiltL.assign c e (fun s => h s)
  | .store c v, _, _, h => BuiltL.store c v (fun s => h s)
  | .seq p q, L, hr, h =>
    BuiltL.seq (A := exactly (den p)) (B := exactly (den q))
      (completeL p _ hr.1 (fun _ => rfl)) (completeL q _ hr.2 (fun _ => rfl))
      (fun s s1 s2 h1 h2 => by
        have h1' : s1 = den p s := h1
        have h2' : s2 = den q s1 := h2
        subst h1'
        subst h2'
        exact h s)
  | .par p q, L, hr, h =>
    BuiltL.par (A := exactly (den p)) (B := exactly (den q))
      (completeL p _ hr.1 (fun _ => rfl)) (completeL q _ hr.2.1 (fun _ => rfl)) hr.2.2
      (fun s s1 s2 h1 h2 => by
        have h1' : s1 = den p s := h1
        have h2' : s2 = den q s1 := h2
        subst h1'
        subst h2'
        exact h s)
  | .ite e p q, L, hr, h =>
    BuiltL.ite (A := exactly (den p)) (B := exactly (den q))
      (completeL p _ hr.1 (fun _ => rfl)) (completeL q _ hr.2 (fun _ => rfl))
      (fun s s' hc h1 => by
        have h1' : s' = den p s := h1
        subst h1'
        have := h s
        simp [den, hc] at this
        exact this)
      (fun s s' hc h1 => by
        have h1' : s' = den q s := h1
        subst h1'
        have := h s
        simp [den, hc] at this
        exact this)

/-- Built by legal splits  <=>  legal and ends inside the wish from every start. -/
theorem builtL_iff {L : Wish} {c : Cmd} :
    BuiltL L c ↔ RaceFree c ∧ ∀ s, L s (den c s) :=
  ⟨fun h => ⟨builtL_rf h, soundL h⟩, fun h => completeL c L h.1 h.2⟩

/-- THE PAYOFF: EVERY interleaving of a program built by legal splits ends inside the wish. -/
theorem runs_meet {L : Wish} {c : Cmd} (h : BuiltL L c) {s s' : Store}
    (hr : Steps c s .skip s') : L s s' := by
  have e := run_result (builtL_rf h) hr
  rw [e]
  exact soundL h s

/-! ### How loose wishes relate to the tight ones, and to each other -/

/-- A tight contract is the special case "exactly T". -/
theorem tight_to_loose {T : CC} {c : Cmd} (h : BuiltC T c) : BuiltL (exactly T) c :=
  completeL c _ (builtC_rf h) (fun s => soundC h s)

theorem loose_to_tight {T : CC} {c : Cmd} (h : BuiltL (exactly T) c) : BuiltC T c := by
  have h1 : ∀ s, den c s = T s := soundL h
  have h2 : den c = T := funext h1
  rw [← h2]
  exact completeC c (builtL_rf h)

/-- A program built for a wish is also built for any WEAKER (more generous) wish. -/
theorem weaken {A L : Wish} {c : Cmd} (h : BuiltL A c) (hAL : ∀ s s', A s s' → L s s') :
    BuiltL L c :=
  completeL c L (builtL_rf h) (fun s => hAL s _ (soundL h s))

/-- Two wishes at once: a program that meets both meets "both". -/
theorem both {L1 L2 : Wish} {c : Cmd} (h1 : BuiltL L1 c) (h2 : BuiltL L2 c) :
    BuiltL (fun s s' => L1 s s' ∧ L2 s s') c :=
  completeL c _ (builtL_rf h1) (fun s => ⟨soundL h1 s, soundL h2 s⟩)

/-! ### A wish with several right answers -/

/-- "Cell 2 ends as a copy of cell 0 or of cell 1."  Either is fine. -/
abbrev Pick : Wish := fun s s' => s' 2 = s 0 ∨ s' 2 = s 1

abbrev copy0 : Cmd := .assign 2 (.cell 0)
abbrev copy1 : Cmd := .assign 2 (.cell 1)
abbrev junk  : Cmd := .assign 2 (.lit 7)

theorem copy0_ok : BuiltL Pick copy0 :=
  BuiltL.assign 2 (.cell 0) (fun s => Or.inl (by simp [upd, ev]))

theorem copy1_ok : BuiltL Pick copy1 :=
  BuiltL.assign 2 (.cell 1) (fun s => Or.inr (by simp [upd, ev]))

/-- Both answers are correct AND they really are different answers. -/
theorem two_right_answers : ∃ s, den copy0 s ≠ den copy1 s :=
  ⟨fun k => k, fun h => by
    have := congrFun h 2
    simp [den, upd, ev] at this⟩

/-- A wrong answer is refused: "cell 2 := 7" does not meet the wish
    (start with all cells 0: it gives 7, but the wish needs 0). -/
theorem junk_rejected : ¬ BuiltL Pick junk := fun h => by
  have := soundL h (fun _ => 0)
  simp [den, upd, ev] at this

/-! ### Why the split check needs "what stays the same" -/

/-- Part 1 of a split: sets cell 2 to a copy of cell 0 or 1 AND touches nothing else. -/
abbrev W2 : Wish := fun s s' => (s' 2 = s 0 ∨ s' 2 = s 1) ∧ ∀ k, k ≠ 2 → s' k = s k
/-- Part 2 of a split: the same for cell 3. -/
abbrev W3 : Wish := fun s s' => (s' 3 = s 0 ∨ s' 3 = s 1) ∧ ∀ k, k ≠ 3 → s' k = s k
/-- The whole wish: both cells filled, nothing else changed. -/
abbrev W23 : Wish := fun s s' =>
  (s' 2 = s 0 ∨ s' 2 = s 1) ∧ (s' 3 = s 0 ∨ s' 3 = s 1) ∧ ∀ k, k ≠ 2 → k ≠ 3 → s' k = s k

theorem part2_ok : BuiltL W2 (.assign 2 (.cell 0)) :=
  BuiltL.assign 2 (.cell 0) (fun s => ⟨Or.inl (by simp [upd, ev]), fun k hk => by simp [upd, hk]⟩)

theorem part3_ok : BuiltL W3 (.assign 3 (.cell 1)) :=
  BuiltL.assign 3 (.cell 1) (fun s => ⟨Or.inr (by simp [upd, ev]), fun k hk => by simp [upd, hk]⟩)

/-- The two parts run AT THE SAME TIME.  The parent checks once: independent, and the
    two loose wishes put together stay inside the whole wish. -/
theorem parallel_loose :
    BuiltL W23 (.par (.assign 2 (.cell 0)) (.assign 3 (.cell 1))) :=
  BuiltL.par (A := W2) (B := W3) part2_ok part3_ok
    (by simp [Indep, wr, rd, rdE])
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
    ¬ (∀ s s1 s2 : Store,
        (s1 2 = s 0 ∨ s1 2 = s 1) → (s2 3 = s1 0 ∨ s2 3 = s1 1) →
        ((s2 2 = s 0 ∨ s2 2 = s 1) ∧ (s2 3 = s 0 ∨ s2 3 = s 1))) := by
  intro h
  have := h (fun k => k) (fun k => if k = 2 then 0 else if k = 0 then 99 else k)
    (fun k => if k = 3 then 99 else if k = 2 then 0 else if k = 0 then 99 else k)
    (by simp) (by simp)
  simp at this

/-! ### "I can't": a wish with no solution -/

/-- Some start leaves NO acceptable result. -/
def Impossible (L : Wish) : Prop := ∃ s, ∀ s', ¬ L s s'

/-- If a wish is impossible, no program built by legal splits meets it. -/
theorem impossible_not_built {L : Wish} (hi : Impossible L) (c : Cmd) : ¬ BuiltL L c := by
  intro h
  obtain ⟨s, hs⟩ := hi
  exact hs _ (soundL h s)

/-- And more: if a wish is impossible, NO program of ANY kind meets it, even racy ones:
    from the bad start, every program finishes somewhere outside the wish. -/
theorem impossible_no_program {L : Wish} (hi : Impossible L) (c : Cmd) :
    ∃ s s', Steps c s .skip s' ∧ ¬ L s s' := by
  obtain ⟨s, hs⟩ := hi
  obtain ⟨s', hs'⟩ := finishes c s
  exact ⟨s, s', hs', hs s'⟩

/-- The framework never says "impossible" about a wish that has a solution. -/
theorem built_not_impossible {L : Wish} {c : Cmd} (h : BuiltL L c) : ¬ Impossible L :=
  fun hi => impossible_not_built hi c h

/-- "Cell 2 is a copy of cell 0 AND of cell 1."  Sounds fine, but fails when they differ. -/
abbrev Pick2 : Wish := fun s s' => s' 2 = s 0 ∧ s' 2 = s 1

theorem pick2_impossible : Impossible Pick2 :=
  ⟨fun k => k, fun s' h => by
    obtain ⟨h1, h2⟩ := h
    have := h1.symm.trans h2
    simp at this⟩

/-- Ask what should happen when they differ: "if they are equal, copy" is solvable. -/
abbrev Pick2' : Wish := fun s s' => s 0 = s 1 → (s' 2 = s 0 ∧ s' 2 = s 1)

theorem pick2'_ok : BuiltL Pick2' copy0 :=
  BuiltL.assign 2 (.cell 0) (fun s hE => ⟨by simp [upd, ev], by simp [upd, ev, hE]⟩)

theorem pick_not_impossible : ¬ Impossible Pick := built_not_impossible copy0_ok

end Loose

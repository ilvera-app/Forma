/-
  FROM WORDS TO A WISH (first piece)  =  keep every wish that fits, ask only until the safe wish works
                                          (built on Intent.lean and Loose.lean)

  The question for this step: turning the person's words into a wish is partly a guess (a learned
  part reads the words).  A guess cannot be proven.  So what CAN be proven around it, so that the
  guess can only cost time and never correctness?

  The model
    * Candidates `V`: every wish that fits what the person said, each as a yes/no judgement on one
      example (a start store and an end store).  The person's true intent `t` should be one of them.
    * Questions are concrete examples.  The person answers truthfully about `t`.  Every candidate
      that disagrees with the answer is dropped.  This is the ONLY way a candidate ever leaves.
      (Whoever picks the questions, the learned part included, cannot remove anything.)
    * THE SAFE WISH `meet V`: only what ALL remaining candidates allow.  A program that meets it
      meets every candidate, so it meets what the person meant, even while candidates still disagree.

  What Lean's checker establishes if this file compiles:
    1. `robust_correct`: if `t` is among the candidates and a program meets the safe wish, it meets
       `t`.  `run_robust_correct`: this holds after ANY questions, in ANY order, chosen by anyone.
    2. Asking only helps: `run_keeps_solution` (a program that works now still works after more
       answers).  `more_candidates_stricter`, `more_candidates_safe`: extra candidates only make the
       safe wish stricter, never wrong.  An over-careful draft costs solvability, not correctness.
    3. `settled_meet_iff`, `settled_built_iff`: when the leftovers agree on every example, the safe wish
       IS the true intent.  `settled_impossible`: then a certified-impossible safe wish means what the
       person wants is impossible: the visible "I can't".
    4. `pipeline_correct`: a run of useful questions exists, it asks fewer questions than there are
       candidates, keeps the true intent, and at its end the safe wish equals the true intent.
    5. The trap: `meet_nil`, `anything_meets_empty`: with NO candidates left, every legal program
       passes the safe wish.  The guard: `empty_uncovered`: if the questions leave no candidates, the
       true intent was never among them.  Then the system must say "I misunderstood", not build.
    6. Example, "put one of the two numbers in cell 2": `early_stop` (the person said "one of them" or
       "the larger"; the candidates disagree, yet the safe wish is already solved by the program for
       "the larger", so NO question is needed: `early_stop_correct`).  With four candidates the safe
       wish is impossible (`v0_impossible`, `v0_not_built`), still impossible after question 1
       (`v1_impossible`), and solved after question 2 (`after_q2_solved`, `after_q2_correct`).
       The questions asked until the safe wish worked, and not one more.

  CHECKED by Lean 4.36.0 on 2026-11-22: exit code 0, no errors, no warnings, no `sorry`.
  #print axioms: Lean's three standard ones (propext, Quot.sound, Classical.choice).
  Negative controls (Check6.lean), all correctly REJECTED by Lean:
    - stopping early without "the true intent is among the candidates"
    - extra candidates making the safe wish more generous (it is stricter)
    - "the safe wish is the true intent" without the leftovers agreeing
    - claiming an empty leftover list still contains the true intent
    - claiming the safe wish of all four candidates is solved by the program for "the larger"
    - "what SOME candidate allows" in place of "what ALL candidates allow"

  SCOPE (what this does NOT cover, and the part that cannot be proven):
    - WORDS TO CANDIDATES IS NOT PROVEN, and it cannot be: reading words is a guess.  Everything here
      rests on two assumptions: the true intent is among the candidates, and the person answers
      truthfully.  If the candidates are built too narrowly, the true intent is missing.
    - Missing intent is only partly visible.  An empty list is caught (`empty_uncovered`).  A wrong
      candidate that agrees with every answer the person gave is NOT caught: the run ends with it.
      The only guard against that is to ask more or to build the candidates wide.
    - The candidates are built by hand here.  Building them logically from a draft (a sketch with
      slots for every ambiguity) is the next piece and is not done.
    - Candidates are yes/no judgements on (start, end) examples.  The world assumption and the
      "nothing else changes" part of a wish are not yet candidates; the same method should apply.
    - The person can only answer yes or no here.  "I don't care" and "I don't know" are not modelled.
    - Putting an example into words, and reading the answer, is language work: not covered.
    - "Settled" (the leftovers agree on every example) is not computed here, and finding an example
      where two candidates differ is not done inside the AI yet.  The candidate list is finite.
    - Same limits as the earlier files (independence rule sufficient, not necessary; coarse steps; no
      loops or lists in programs; numbers mod 256).
-/

import Loose
import Intent
open World2 Loose Intent

namespace Intent2

/-! ### Candidates and the safe wish -/

/-- A candidate wish, as a yes/no judgement on ONE example: (start store, end store). -/
abbrev Cand := Store × Store → Bool

/-- The wish a candidate stands for. -/
abbrev toWish (c : Cand) : Wish := fun s s' => c (s, s') = true

/-- THE SAFE WISH for a set of candidates: only what ALL of them allow.
    Whatever the person really meant (if it is among the candidates), the safe wish asks for at
    least as much, so a program that meets the safe wish meets what the person meant. -/
def meet (V : List Cand) : Wish := fun s s' => ∀ c ∈ V, c (s, s') = true

/-- STOPPING EARLY IS SAFE: the true intent is among the candidates, and a program meets the safe
    wish.  Then it meets the true intent.  (No need to settle every disagreement.) -/
theorem robust_correct {V : List Cand} {t : Cand} {p : Cmd} (ht : t ∈ V)
    (h : BuiltL (meet V) p) : BuiltL (toWish t) p :=
  weaken h (fun _ _ hm => hm t ht)

/-- Dropping candidates only makes the safe wish MORE generous. -/
theorem meet_ask {V : List Cand} {c : Store × Store} {a : Bool} {s s' : Store}
    (h : meet V s s') : meet (ask V c a) s s' :=
  fun x hx => h x (mem_ask.mp hx).1

theorem meet_run {t : Cand} : ∀ (cs : List (Store × Store)) {V : List Cand} {s s' : Store},
    meet V s s' → meet (run t V cs) s s'
  | [], _, _, _, h => by simpa [run] using h
  | c :: cs, _, _, _, h => by
    simp only [run]
    exact meet_run cs (meet_ask h)

/-- ANY questions, in ANY order, chosen by anyone (the learned part included): if a program meets the
    safe wish afterwards, it meets the true intent.  The choice of questions cannot hurt correctness. -/
theorem run_robust_correct {V : List Cand} {t : Cand} {cs : List (Store × Store)} {p : Cmd}
    (ht : t ∈ V) (h : BuiltL (meet (run t V cs)) p) : BuiltL (toWish t) p :=
  robust_correct (run_keeps_truth cs ht) h

/-- Asking only helps: a program that meets the safe wish now still meets it after more answers. -/
theorem run_keeps_solution {V : List Cand} {t : Cand} {cs : List (Store × Store)} {p : Cmd}
    (h : BuiltL (meet V) p) : BuiltL (meet (run t V cs)) p :=
  weaken h (fun _ _ hm => meet_run cs hm)

/-- More candidates only make the safe wish STRICTER.  An over-careful draft costs solvability,
    never correctness. -/
theorem more_candidates_stricter {V V' : List Cand} (hV : ∀ c ∈ V, c ∈ V') {s s' : Store}
    (h : meet V' s s') : meet V s s' :=
  fun c hc => h c (hV c hc)

theorem more_candidates_safe {V V' : List Cand} {t : Cand} {p : Cmd} (hV : ∀ c ∈ V, c ∈ V')
    (ht : t ∈ V) (h : BuiltL (meet V') p) : BuiltL (toWish t) p :=
  robust_correct (hV t ht) h

/-! ### When the leftover candidates agree -/

/-- If all leftovers agree on every example, the safe wish IS the true intent. -/
theorem settled_meet_iff {V : List Cand} {t : Cand} (ht : t ∈ V)
    (hA : Agree V (fun _ => True)) (s s' : Store) : meet V s s' ↔ toWish t s s' :=
  ⟨fun h => h t ht, fun h c hc => by
    have e := stop_correct ht hA c hc (s, s') trivial
    rw [e]
    exact h⟩

theorem settled_built_iff {V : List Cand} {t : Cand} {p : Cmd} (ht : t ∈ V)
    (hA : Agree V (fun _ => True)) : BuiltL (meet V) p ↔ BuiltL (toWish t) p :=
  ⟨fun h => weaken h (fun s s' hm => (settled_meet_iff ht hA s s').mp hm),
   fun h => weaken h (fun s s' hm => (settled_meet_iff ht hA s s').mpr hm)⟩

/-- THE VISIBLE "I CAN'T": when the leftovers agree and the safe wish is certified impossible,
    then what the person really wants is impossible. -/
theorem settled_impossible {V : List Cand} {t : Cand} (ht : t ∈ V)
    (hA : Agree V (fun _ => True)) (hi : Impossible (meet V)) : Impossible (toWish t) := by
  obtain ⟨s, hs⟩ := hi
  exact ⟨s, fun s' h => hs s' ((settled_meet_iff ht hA s s').mpr h)⟩

/-- THE WHOLE PIPELINE, from the candidates on: a run of useful questions exists, it asks fewer
    questions than there are candidates, it keeps the true intent, and at its end the safe wish
    is exactly the true intent. -/
theorem pipeline_correct {V : List Cand} {t : Cand} (ht : t ∈ V) :
    ∃ cs : List (Store × Store), Effective t (fun _ => True) V cs ∧ cs.length < V.length ∧
      t ∈ run t V cs ∧ ∀ s s', meet (run t V cs) s s' ↔ toWish t s s' := by
  obtain ⟨cs, he, hag⟩ := exists_protocol (t := t) (R := fun _ => True) ht
  have hb := effective_bound he ht
  have htk := run_keeps_truth cs ht
  exact ⟨cs, he, by omega, htk, fun s s' => settled_meet_iff htk hag s s'⟩

/-! ### The trap: no candidates left -/

/-- With NO candidates, "what all of them allow" is everything. -/
theorem meet_nil (s s' : Store) : meet [] s s' := fun c hc => by simp at hc

/-- So with no candidates left, every legal program passes the safe wish.  Nothing is checked. -/
theorem anything_meets_empty {c : Cmd} (hr : RaceFree c) : BuiltL (meet []) c :=
  completeL c _ hr (fun s => meet_nil s _)

/-- The guard: if the questions leave NO candidates, the true intent was never among them. -/
theorem empty_uncovered {V : List Cand} {t : Cand} {cs : List (Store × Store)}
    (h : run t V cs = []) : t ∉ V := fun ht => by
  have := run_keeps_truth cs ht
  rw [h] at this
  simp at this

/-! ### Example: "put one of the two numbers in cell 2" -/

/-- "cell 2 is both of them" -/
abbrev cBoth : Cand := fun p => decide (p.2 2 = p.1 0 ∧ p.2 2 = p.1 1)
/-- "cell 2 is one of them" -/
abbrev cPick : Cand := fun p => decide (p.2 2 = p.1 0 ∨ p.2 2 = p.1 1)
/-- "cell 2 is the smaller" -/
abbrev cMin : Cand := fun p => decide (p.2 2 = min (p.1 0) (p.1 1))
/-- "cell 2 is the larger" -/
abbrev cMax : Cand := fun p => decide (p.2 2 = max (p.1 0) (p.1 1))

/-- A program for "the larger". -/
abbrev maxProg : Cmd :=
  .ite (.lt (.cell 0) (.cell 1)) (.assign 2 (.cell 1)) (.assign 2 (.cell 0))

theorem maxProg_ok : BuiltL (toWish cMax) maxProg :=
  completeL maxProg _ (by simp [RaceFree]) (fun s => by
    by_cases h : s 0 < s 1
    · simp [den, ev, upd, h]
      omega
    · simp [den, ev, upd, h]
      omega)

/-- The person said "one of them" (or maybe "the larger").  The two candidates DISAGREE... -/
abbrev V3 : List Cand := [cPick, cMax]

abbrev sA : Store := fun k => if k = 0 then 3 else if k = 1 then 5 else 0
abbrev sB : Store := fun k => if k = 2 then 3 else sA k
abbrev sC : Store := fun k => if k = 2 then 5 else sA k

theorem v3_disagree : Disagree V3 (sA, sB) :=
  ⟨cPick, by simp, cMax, by simp, by decide⟩

/-- ... yet the safe wish is already solvable, so NO question is needed, and the program is right
    whichever of the two the person meant. -/
theorem early_stop : BuiltL (meet V3) maxProg :=
  completeL maxProg _ (by simp [RaceFree]) (fun s c hc => by
    have hm := soundL maxProg_ok s
    simp at hc
    rcases hc with rfl | rfl
    · simp [cPick] at hm ⊢
      omega
    · exact hm)

theorem early_stop_correct :
    BuiltL (toWish cMax) maxProg ∧ BuiltL (toWish cPick) maxProg :=
  ⟨robust_correct (t := cMax) (by simp) early_stop,
   robust_correct (t := cPick) (by simp) early_stop⟩

/-- Now the person said only "something about the two numbers": four candidates. -/
abbrev V0 : List Cand := [cBoth, cPick, cMin, cMax]

/-- The safe wish of all four is impossible ("both" fails when the numbers differ)... -/
theorem v0_impossible : Impossible (meet V0) :=
  ⟨fun k => k, fun s' h => by
    have h1 := h cBoth (by simp)
    simp [cBoth] at h1
    omega⟩

/-- ... so no program built by legal splits meets it.  The system must ask. -/
theorem v0_not_built (p : Cmd) : ¬ BuiltL (meet V0) p := impossible_not_built v0_impossible p

/-- Question 1: "start with cells 3 and 5; is ending with cell 2 = 3 acceptable?"
    Question 2: "...and is ending with cell 2 = 5 acceptable?"
    The person means "the larger": the answers are no, then yes. -/
abbrev q1 : Store × Store := (sA, sB)
abbrev q2 : Store × Store := (sA, sC)

/-- After question 1 only "both" and "the larger" are left. -/
theorem after_q1 : ask V0 q1 (cMax q1) = [cBoth, cMax] := by rfl

/-- After question 2 only "the larger" is left. -/
theorem after_q2 : run cMax V0 [q1, q2] = [cMax] := by rfl

/-- After question 1 the safe wish is STILL impossible: keep asking. -/
theorem v1_impossible : Impossible (meet [cBoth, cMax]) :=
  ⟨fun k => k, fun s' h => by
    have h1 := h cBoth (by simp)
    simp [cBoth] at h1
    omega⟩

/-- After question 2 the safe wish is solvable, and the program is right for what the person meant. -/
theorem after_q2_solved : BuiltL (meet (run cMax V0 [q1, q2])) maxProg := by
  rw [after_q2]
  exact completeL maxProg _ (by simp [RaceFree]) (fun s c hc => by
    simp at hc
    subst hc
    exact soundL maxProg_ok s)

theorem after_q2_correct : BuiltL (toWish cMax) maxProg :=
  run_robust_correct (by simp) after_q2_solved

end Intent2

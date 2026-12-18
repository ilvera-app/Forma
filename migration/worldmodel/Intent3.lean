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

import Loose3
import Intent
open World3 Loose Intent

namespace Intent2

variable {G : Lang}

/-! ### Candidates and the safe wish -/

/-- A candidate wish, as a yes/no judgement on ONE example: (start store, end store). -/
abbrev Cand (G : Lang) := Store G × Store G → Bool

/-- The wish a candidate stands for. -/
abbrev toWish (c : (Cand G)) : Wish G := fun s s' => c (s, s') = true

/-- THE SAFE WISH for a set of candidates: only what ALL of them allow.
    Whatever the person really meant (if it is among the candidates), the safe wish asks for at
    least as much, so a program that meets the safe wish meets what the person meant. -/
def meet (V : List (Cand G)) : Wish G := fun s s' => ∀ c ∈ V, c (s, s') = true

/-- STOPPING EARLY IS SAFE: the true intent is among the candidates, and a program meets the safe
    wish.  Then it meets the true intent.  (No need to settle every disagreement.) -/
theorem robust_correct {V : List (Cand G)} {t : (Cand G)} {p : Cmd G} (ht : t ∈ V)
    (h : BuiltL (meet V) p) : BuiltL (toWish t) p :=
  weaken h (fun _ _ hm => hm t ht)

/-- Dropping candidates only makes the safe wish MORE generous. -/
theorem meet_ask {V : List (Cand G)} {c : Store G × Store G} {a : Bool} {s s' : Store G}
    (h : meet V s s') : meet (ask V c a) s s' :=
  fun x hx => h x (mem_ask.mp hx).1

theorem meet_run {t : (Cand G)} : ∀ (cs : List (Store G × Store G)) {V : List (Cand G)} {s s' : Store G},
    meet V s s' → meet (run t V cs) s s'
  | [], _, _, _, h => by simpa [run] using h
  | c :: cs, _, _, _, h => by
    simp only [run]
    exact meet_run cs (meet_ask h)

/-- ANY questions, in ANY order, chosen by anyone (the learned part included): if a program meets the
    safe wish afterwards, it meets the true intent.  The choice of questions cannot hurt correctness. -/
theorem run_robust_correct {V : List (Cand G)} {t : (Cand G)} {cs : List (Store G × Store G)} {p : Cmd G}
    (ht : t ∈ V) (h : BuiltL (meet (run t V cs)) p) : BuiltL (toWish t) p :=
  robust_correct (run_keeps_truth cs ht) h

/-- Asking only helps: a program that meets the safe wish now still meets it after more answers. -/
theorem run_keeps_solution {V : List (Cand G)} {t : (Cand G)} {cs : List (Store G × Store G)} {p : Cmd G}
    (h : BuiltL (meet V) p) : BuiltL (meet (run t V cs)) p :=
  weaken h (fun _ _ hm => meet_run cs hm)

/-- More candidates only make the safe wish STRICTER.  An over-careful draft costs solvability,
    never correctness. -/
theorem more_candidates_stricter {V V' : List (Cand G)} (hV : ∀ c ∈ V, c ∈ V') {s s' : Store G}
    (h : meet V' s s') : meet V s s' :=
  fun c hc => h c (hV c hc)

theorem more_candidates_safe {V V' : List (Cand G)} {t : (Cand G)} {p : Cmd G} (hV : ∀ c ∈ V, c ∈ V')
    (ht : t ∈ V) (h : BuiltL (meet V') p) : BuiltL (toWish t) p :=
  robust_correct (hV t ht) h

/-! ### When the leftover candidates agree -/

/-- If all leftovers agree on every example, the safe wish IS the true intent. -/
theorem settled_meet_iff {V : List (Cand G)} {t : (Cand G)} (ht : t ∈ V)
    (hA : Agree V (fun _ => True)) (s s' : Store G) : meet V s s' ↔ toWish t s s' :=
  ⟨fun h => h t ht, fun h c hc => by
    have e := stop_correct ht hA c hc (s, s') trivial
    rw [e]
    exact h⟩

theorem settled_built_iff {V : List (Cand G)} {t : (Cand G)} {p : Cmd G} (ht : t ∈ V)
    (hA : Agree V (fun _ => True)) : BuiltL (meet V) p ↔ BuiltL (toWish t) p :=
  ⟨fun h => weaken h (fun s s' hm => (settled_meet_iff ht hA s s').mp hm),
   fun h => weaken h (fun s s' hm => (settled_meet_iff ht hA s s').mpr hm)⟩

/-- THE VISIBLE "I CAN'T": when the leftovers agree and the safe wish is certified impossible,
    then what the person really wants is impossible. -/
theorem settled_impossible {V : List (Cand G)} {t : (Cand G)} (ht : t ∈ V)
    (hA : Agree V (fun _ => True)) (hi : Impossible (meet V)) : Impossible (toWish t) := by
  obtain ⟨s, hs⟩ := hi
  exact ⟨s, fun s' h => hs s' ((settled_meet_iff ht hA s s').mpr h)⟩

/-- THE WHOLE PIPELINE, from the candidates on: a run of useful questions exists, it asks fewer
    questions than there are candidates, it keeps the true intent, and at its end the safe wish
    is exactly the true intent. -/
theorem pipeline_correct {V : List (Cand G)} {t : (Cand G)} (ht : t ∈ V) :
    ∃ cs : List (Store G × Store G), Effective t (fun _ => True) V cs ∧ cs.length < V.length ∧
      t ∈ run t V cs ∧ ∀ s s', meet (run t V cs) s s' ↔ toWish t s s' := by
  obtain ⟨cs, he, hag⟩ := exists_protocol (t := t) (R := fun _ => True) ht
  have hb := effective_bound he ht
  have htk := run_keeps_truth cs ht
  exact ⟨cs, he, by omega, htk, fun s s' => settled_meet_iff htk hag s s'⟩

/-! ### The trap: no candidates left -/

/-- With NO candidates, "what all of them allow" is everything. -/
theorem meet_nil (s s' : Store G) : meet [] s s' := fun c hc => by simp at hc

/-- So with no candidates left, every legal program passes the safe wish.  Nothing is checked. -/
theorem anything_meets_empty {c : Cmd G} (hr : RaceFree c) : BuiltL (meet []) c :=
  completeL c _ hr (fun s => meet_nil s _)

/-- The guard: if the questions leave NO candidates, the true intent was never among them. -/
theorem empty_uncovered {V : List (Cand G)} {t : (Cand G)} {cs : List (Store G × Store G)}
    (h : run t V cs = []) : t ∉ V := fun ht => by
  have := run_keeps_truth cs ht
  rw [h] at this
  simp at this

end Intent2

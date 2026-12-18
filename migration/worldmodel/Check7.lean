/-
  CHECK7.lean  --  checks for Slots.lean

  POSITIVE: `#print axioms` for every main theorem of Slots.lean.
            Expected: only propext, Classical.choice, Quot.sound (no unfinished proofs).
  NEGATIVE: six wrong claims that Lean MUST refuse (this file therefore exits with an error,
            exactly six of them, one per control):
    C1  safe wish is enough without "the true meaning is a choice of the draft"
    C2  isolation of one slot used for another slot
    C3  "one slot at a time, fewer questions than readings" without Separable
    C4  "what SOME reading allows" instead of "what ALL readings allow"
    C5  slot-by-slot safe wish = product safe wish when a slot has no reading
    C6  a non-isolating question leaves the readings of the slot intact
  CHECKED: Lean 4.36.0; every control refused; positive axioms as above.
-/
import Slots
open World2 Loose Intent Intent2 Slots

-- POSITIVE: which axioms do the draft-with-slots theorems rest on?
#print axioms Slots.safe_correct
#print axioms Slots.safe_iff_prodMeet
#print axioms Slots.isolated_answer
#print axioms Slots.run_isolated
#print axioms Slots.after_keeps_truth
#print axioms Slots.safe_after_correct
#print axioms Slots.safe_keeps_solution
#print axioms Slots.safe_after_iff
#print axioms Slots.exists_isolated_aux
#print axioms Slots.factored_correct
#print axioms Slots.qa_isolates
#print axioms Slots.qb_isolates
#print axioms Slots.ex_isolating
#print axioms Slots.ex_settled
#print axioms Slots.nonisolating_loses_truth

-- NEGATIVE CONTROLS.  Each of the six blocks below must make Lean report an error.
namespace Ctl

-- C1: the safe wish of a draft is enough for the true meaning WITHOUT the assumption that
--     the true meaning is a choice of the draft
example {ι : Type} (D : Draft ι) (ts : ι → Cand) (p : Cmd) (h : BuiltL (safe D) p) :
    BuiltL (trueW ts) p :=
  weaken h (fun _ _ hm i => hm i (ts i) (by simp))

-- C2: an example that isolates slot `true` is used as if it isolated slot `false`
example : ans ts2 qb = ts2 false qb := isolated_answer chose2 qb_isolates

-- C3: "one slot at a time is enough, with fewer questions than readings" WITHOUT
--     the draft being separable
example {ι : Type} (D : Draft ι) (ts : ι → Cand) (hc : Chose D ts) :
    ∃ cs : ι → List (Store × Store), (∀ i, ∀ q ∈ cs i, Isolates D i q) ∧
      (∀ i, (cs i).length < (D i).length) ∧
      ∀ s s', safe (fun i => run (ans ts) (D i) (cs i)) s s' ↔ trueW ts s s' :=
  factored_correct hc

-- C4: "what SOME reading allows" instead of "what ALL readings allow"
example (D : Draft Bool) (ts : Bool → Cand) (hc : Chose D ts) (p : Cmd)
    (h : BuiltL (fun s s' => ∃ i, ∃ r ∈ D i, r (s, s') = true) p) : BuiltL (trueW ts) p :=
  weaken h (fun _ _ hm => hm)

-- C5: slot-by-slot safe wish equals the product safe wish even when a slot has NO reading
example : ∀ (D : Draft Bool) (s s' : Store), (safe D s s' ↔ prodMeet D s s') :=
  fun D s s' => ⟨fun h ts hc i => h i (ts i) (hc i),
    fun h i r hr => h (fun _ => r) (fun _ => hr) i⟩

-- C6: claim that the question `qb` (not isolating slot `false`) leaves the readings of slot
--     `false` intact
example : ask (D2 false) qb (ans ts2 qb) ≠ [] := nonisolating_loses_truth.2.2.2

end Ctl

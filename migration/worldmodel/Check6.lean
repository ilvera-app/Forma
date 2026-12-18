import Intent2
open World2 Loose Intent Intent2

-- POSITIVE: which axioms do the words-to-wish theorems rest on?
#print axioms Intent2.robust_correct
#print axioms Intent2.meet_run
#print axioms Intent2.run_robust_correct
#print axioms Intent2.run_keeps_solution
#print axioms Intent2.more_candidates_stricter
#print axioms Intent2.more_candidates_safe
#print axioms Intent2.settled_meet_iff
#print axioms Intent2.settled_built_iff
#print axioms Intent2.settled_impossible
#print axioms Intent2.pipeline_correct
#print axioms Intent2.meet_nil
#print axioms Intent2.anything_meets_empty
#print axioms Intent2.empty_uncovered
#print axioms Intent2.maxProg_ok
#print axioms Intent2.v3_disagree
#print axioms Intent2.early_stop
#print axioms Intent2.early_stop_correct
#print axioms Intent2.v0_impossible
#print axioms Intent2.v0_not_built
#print axioms Intent2.after_q1
#print axioms Intent2.after_q2
#print axioms Intent2.v1_impossible
#print axioms Intent2.after_q2_solved
#print axioms Intent2.after_q2_correct

-- NEGATIVE CONTROLS.  Each of the six blocks below must make Lean report an error.
namespace Ctl

-- C1: stopping early WITHOUT the assumption that the true intent is among the candidates
example (V : List Cand) (t : Cand) (p : Cmd) (h : BuiltL (meet V) p) : BuiltL (toWish t) p :=
  weaken h (fun _ _ hm => hm t (by simp))

-- C2: more candidates making the safe wish MORE generous (it is the other way round)
example (V V' : List Cand) (hV : ∀ c ∈ V, c ∈ V') {s s' : Store} (h : meet V s s') :
    meet V' s s' :=
  fun c hc => h c (hV c hc)

-- C3: "the safe wish is the true intent" WITHOUT the leftovers agreeing
example (V : List Cand) (t : Cand) (ht : t ∈ V) (s s' : Store) :
    meet V s s' ↔ toWish t s s' :=
  ⟨fun h => h t ht, fun h _ _ => h⟩

-- C4: claim that an empty leftover list still contains the true intent
example (V : List Cand) (t : Cand) (cs : List (Store × Store)) (h : run t V cs = []) :
    t ∈ V := by
  simp

-- C5: claim the safe wish of all four candidates is solved by the program for "the larger"
example : BuiltL (meet V0) maxProg := early_stop

-- C6: "what SOME candidate allows" instead of "what ALL candidates allow"
example (V : List Cand) (t : Cand) (p : Cmd) (ht : t ∈ V)
    (h : BuiltL (fun s s' => ∃ c ∈ V, c (s, s') = true) p) : BuiltL (toWish t) p :=
  weaken h (fun _ _ hm => hm)

end Ctl

import Outside
open World2 Loose Outside

-- POSITIVE: which axioms do the outside-world theorems rest on?
#print axioms Outside.legal_exists
#print axioms Outside.runS_congr
#print axioms Outside.soundS
#print axioms Outside.builtS_rf
#print axioms Outside.exec_result
#print axioms Outside.exec_meets
#print axioms Outside.completeS
#print axioms Outside.builtS_iff
#print axioms Outside.builtS_meets
#print axioms Outside.ask_check
#print axioms Outside.ask_built
#print axioms Outside.ask_meets
#print axioms Outside.trusting_rejected
#print axioms Outside.no_frame_check_fails
#print axioms Outside.bad_not_realizable
#print axioms Outside.bad_proves_false
#print axioms Outside.bad_blocked
#print axioms Outside.completeness_needs_world

-- NEGATIVE CONTROLS.  Each of the five blocks below must make Lean report an error.
namespace Ctl

-- C1: `next` WITHOUT the check "A, then the world's answer, then B stays inside L"
inductive B1 (Wc : Nat → Prop) (Env : Assume) : Wish → Sess → Nat → Prop where
  | last {L : Wish} {p : Cmd} {n : Nat} (hp : BuiltL L p) : B1 Wc Env L (.last p) n
  | next {L A B : Wish} {p : Cmd} {r : Sess} {n : Nat}
      (hA : BuiltL A p) (hB : B1 Wc Env B r (n + 1)) : B1 Wc Env L (.next p r) n

theorem c1 {Wc : Nat → Prop} {Env : Assume} {m : World} (hm : Legal Wc Env m)
    {L : Wish} {sess : Sess} {n : Nat} (h : B1 Wc Env L sess n) :
    ∀ s, L s (runS sess m n s) := by
  induction h with
  | last hp => intro s; exact soundL hp s
  | @next L A B p r n hA hB ih => intro s; exact ih _

-- C2: claim a world assumption that no world can meet is satisfiable
example : Realizable Wc1 Bad := fun n s => ⟨s, by simp, fun _ _ => rfl⟩

-- C3: claim the plan that trusts the reply is correct (it is not: the world can fail)
example : BuiltS Wc1 Env1 Ask trusting 0 :=
  BuiltS.next (A := A1) (B := fun t s2 => s2 3 = t 2 ∧ s2 4 = 0)
    phase1_ok
    (BuiltS.last (completeL _ _ (by simp [RaceFree]) (fun t => by simp [den, ev, upd])))
    (fun s s1 s1' s2 ha he hf hb => by
      obtain ⟨a0, _⟩ := ha
      exact ⟨by rw [hb.1, a0], by omega⟩)

-- C4: the check WITHOUT the rule "the world cannot touch your cells"
example : ∀ s s1 s1' s2 : Store, A1 s s1 → Env1 0 s1 s1' → B2 s1' s2 → Ask s s2 := by
  intro s s1 s1' s2 ha he hb
  obtain ⟨a0, _⟩ := ha
  obtain ⟨hb1, hb2⟩ := hb
  have f0 : s1' 0 = s1 0 := by simp

-- C5: completeness WITHOUT a world that can exist
example (L : Wish) :
    (∀ m, Legal Wc1 Bad m → ∀ s, L s (runS (.last .skip) m 0 s)) →
      BuiltS Wc1 Bad L (.last .skip) 0 :=
  fun h => completeS (.last .skip) Wc1 Bad L 0 trivial
    ⟨fun _ s => s, fun n s => ⟨by simp, fun k _ => rfl⟩⟩ h

end Ctl

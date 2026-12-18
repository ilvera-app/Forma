/-
  SLOTS.LEAN  --  from a DRAFT WITH SLOTS to a safe wish (words -> candidates, the logical part)

  WHAT IS PROVEN (in Lean, for any number and any kind of slots)
  * A draft = a list of slots; each slot has the readings the draft allows.
    The "safe wish" of a draft is computed slot by slot (what EVERY reading of EVERY slot allows).
    It is exactly the safe wish of the whole product of combinations (safe_iff_prodMeet),
    but no list of combinations is ever built.
  * A program that meets the safe wish meets what the person meant (safe_correct),
    also after stopping early (safe_after_correct), and asking only helps (safe_keeps_solution).
  * An example "isolates" slot i when every reading of every OTHER slot accepts it.
    On such an example the answer about the whole wish IS the answer about slot i (isolated_answer).
    So one answer tells about one slot and nothing else is mixed in.
  * If the person's meaning is a choice of the draft and the draft is Separable (any two different
    readings of a slot can be told apart by an isolating example), then asking about ONE slot at a time
    needs fewer questions than readings in each slot, and at the end the safe wish IS the true
    wish (factored_correct).  Total questions: at most (readings - 1) per slot, added up,
    instead of the product of all slots' readings.
  * A concrete 2-slot example (the larger / equal), settled with 2 questions (ex_settled), and a
    demonstration that a NON-isolating question throws away every reading of a slot, the true one
    included (nonisolating_loses_truth).  That is why isolation is needed.

  CHECKED: Lean 4.36.0, `lean Slots.lean` exit 0, no warnings, no unfinished proofs.
           Axioms: only propext, Classical.choice, Quot.sound (see Check7.lean).
  CONTROLS: Check7.lean holds 6 wrong claims; Lean refuses each one.

  SCOPE (what this does NOT prove)
  * The draft itself (slots and readings) is written by the learned part.  Nothing here proves it
    is right.  We ASSUME the person's meaning is a choice of the draft (Chose) and answers are truthful.
  * Separable is a property of the draft that is assumed here.  Isolation of a concrete example is
    a yes/no check on concrete data, so it can be done inside the AI; finding such examples is not built yet.
  * Slots that depend on each other (entangled) still need questions about them together.
  * Same limits as before: the check of each split is a proof, not yet decided inside the AI;
    the example uses tiny programs, numbers mod 256, no loops or lists in programs.
-/
import Intent2
open World2 Loose Intent Intent2

namespace Slots

/-! ### A draft: slots, each with the readings the draft allows -/

/-- A draft assigns to every slot the list of readings it allows.  (The learned part writes it.) -/
abbrev Draft (ι : Type) := ι → List Cand

variable {ι : Type}

/-- The wish the person means: ONE reading for each slot, all of them required. -/
def trueW (ts : ι → Cand) : Wish := fun s s' => ∀ i, ts i (s, s') = true

/-- `ts` is a possible meaning of the draft: every slot's choice is one of its readings. -/
def Chose (D : Draft ι) (ts : ι → Cand) : Prop := ∀ i, ts i ∈ D i

/-- THE SAFE WISH OF A DRAFT, slot by slot: only what every reading of every slot allows.
    No list of all combinations is ever built. -/
def safe (D : Draft ι) : Wish := fun s s' => ∀ i, ∀ r ∈ D i, r (s, s') = true

/-- A program that meets the safe wish meets what the person meant (if it is a choice of the draft). -/
theorem safe_correct {D : Draft ι} {ts : ι → Cand} (hc : Chose D ts) {p : Cmd}
    (h : BuiltL (safe D) p) : BuiltL (trueW ts) p :=
  weaken h (fun _ _ hm i => hm i (ts i) (hc i))

/-- What ALL full combinations allow. -/
def prodMeet (D : Draft ι) : Wish := fun s s' => ∀ ts, Chose D ts → trueW ts s s'

/-- The slot-by-slot safe wish is exactly the safe wish of the whole product of combinations
    (when every slot has at least one reading). -/
theorem safe_iff_prodMeet {D : Draft ι} (hne : ∀ i, D i ≠ []) (s s' : Store) :
    safe D s s' ↔ prodMeet D s s' := by
  classical
  constructor
  · intro h ts hc i
    exact h i (ts i) (hc i)
  · intro h i r hr
    let ts : ι → Cand := fun j => if j = i then r else (D j).head (hne j)
    have hc : Chose D ts := by
      intro j
      by_cases hj : j = i
      · subst hj
        have e : ts j = r := by simp [ts]
        rw [e]
        exact hr
      · have e : ts j = (D j).head (hne j) := by simp [ts, hj]
        rw [e]
        exact List.head_mem (hne j)
    have := h ts hc i
    simpa [ts] using this

/-! ### Questions that settle one slot at a time -/

/-- Example `q` ISOLATES slot `i`: every reading of every OTHER slot accepts it.
    (A yes/no check on a concrete example: it can be done inside the AI.) -/
def Isolates (D : Draft ι) (i : ι) (q : Store × Store) : Prop :=
  ∀ j, j ≠ i → ∀ r ∈ D j, r q = true

-- The person's answer about the WHOLE wish for example `q`.
open Classical in
noncomputable def ans (ts : ι → Cand) (q : Store × Store) : Bool :=
  decide (∀ j, ts j q = true)

theorem ans_eq_true_iff {ts : ι → Cand} {q : Store × Store} :
    ans ts q = true ↔ ∀ j, ts j q = true := by
  simp [ans]

/-- ON AN ISOLATING EXAMPLE, THE WHOLE ANSWER IS THE SLOT'S ANSWER.
    So one answer tells about one slot, and nothing else is mixed in. -/
theorem isolated_answer {D : Draft ι} {ts : ι → Cand} (hc : Chose D ts) {i : ι}
    {q : Store × Store} (hq : Isolates D i q) : ans ts q = ts i q := by
  apply Bool.eq_iff_iff.mpr
  constructor
  · intro h
    exact (ans_eq_true_iff.mp h) i
  · intro h
    apply ans_eq_true_iff.mpr
    intro j
    by_cases hj : j = i
    · subst hj
      exact h
    · exact hq j hj (ts j) (hc j)

theorem run_isolated {D : Draft ι} {ts : ι → Cand} (hc : Chose D ts) {i : ι} :
    ∀ (cs : List (Store × Store)) (V : List Cand), (∀ q ∈ cs, Isolates D i q) →
      run (ans ts) V cs = run (ts i) V cs
  | [], _, _ => rfl
  | q :: cs, V, h => by
    simp only [run]
    rw [isolated_answer hc (h q (by simp))]
    exact run_isolated hc cs _ (fun q' hq' => h q' (by simp [hq']))

theorem mem_run_of {t : Cand} : ∀ (cs : List (Store × Store)) {V : List Cand} {r : Cand},
    r ∈ run t V cs → r ∈ V
  | [], _, _, h => by simpa [run] using h
  | _ :: cs, _, _, h => by
    simp only [run] at h
    exact (mem_ask.mp (mem_run_of cs h)).1

/-- After asking isolating questions about every slot, the true choice is still there. -/
theorem after_keeps_truth {D : Draft ι} {ts : ι → Cand} (hc : Chose D ts)
    {cs : ι → List (Store × Store)} (hI : ∀ i, ∀ q ∈ cs i, Isolates D i q) :
    Chose (fun i => run (ans ts) (D i) (cs i)) ts := fun i => by
  show ts i ∈ run (ans ts) (D i) (cs i)
  rw [run_isolated hc (cs i) (D i) (hI i)]
  exact run_keeps_truth (cs i) (hc i)

/-- STOPPING EARLY IS SAFE, slot by slot. -/
theorem safe_after_correct {D : Draft ι} {ts : ι → Cand} (hc : Chose D ts)
    {cs : ι → List (Store × Store)} (hI : ∀ i, ∀ q ∈ cs i, Isolates D i q) {p : Cmd}
    (h : BuiltL (safe (fun i => run (ans ts) (D i) (cs i))) p) : BuiltL (trueW ts) p :=
  safe_correct (after_keeps_truth hc hI) h

/-- Asking only helps: what works for the safe wish before still works after. -/
theorem safe_keeps_solution {D : Draft ι} {ts : ι → Cand} {cs : ι → List (Store × Store)}
    {p : Cmd} (h : BuiltL (safe D) p) : BuiltL (safe (fun i => run (ans ts) (D i) (cs i))) p :=
  weaken h (fun _ _ hm i r hr => hm i r (mem_run_of (cs i) hr))

/-- When every slot's leftovers agree on every example, the safe wish IS the true wish. -/
theorem safe_after_iff {D : Draft ι} {ts : ι → Cand} (hc : Chose D ts)
    {cs : ι → List (Store × Store)} (hI : ∀ i, ∀ q ∈ cs i, Isolates D i q)
    (hA : ∀ i, Agree (run (ans ts) (D i) (cs i)) (fun _ => True)) (s s' : Store) :
    safe (fun i => run (ans ts) (D i) (cs i)) s s' ↔ trueW ts s s' := by
  constructor
  · intro h i
    exact h i (ts i) (after_keeps_truth hc hI i)
  · intro h i r hr
    have htk : ts i ∈ run (ans ts) (D i) (cs i) := after_keeps_truth hc hI i
    have e := stop_correct htk (hA i) r hr (s, s') trivial
    rw [e]
    exact h i

/-! ### One slot at a time is always enough, if the draft's slots can be told apart -/

/-- Any two different readings of a slot can be told apart by an example that every other
    slot accepts.  (A property of the draft.) -/
def Separable (D : Draft ι) : Prop :=
  ∀ i, ∀ u ∈ D i, ∀ v ∈ D i, (∃ q, u q ≠ v q) → ∃ q, Isolates D i q ∧ u q ≠ v q

theorem exists_isolated_aux {D : Draft ι} {ts : ι → Cand} (hs : Separable D) (i : ι) :
    ∀ (n : Nat) (V : List Cand), V.length ≤ n → (∀ r ∈ V, r ∈ D i) → ts i ∈ V →
      ∃ cs : List (Store × Store), (∀ q ∈ cs, Isolates D i q) ∧
        Effective (ts i) (fun _ => True) V cs ∧ Agree (run (ts i) V cs) (fun _ => True) := by
  intro n
  induction n with
  | zero =>
    intro V hn _ ht
    have := List.length_pos_of_mem ht
    omega
  | succ n ih =>
    intro V hn hV ht
    by_cases hA : Agree V (fun _ => True)
    · exact ⟨[], by simp, Effective.nil, by simpa [run] using hA⟩
    · obtain ⟨q0, _, hd⟩ := progress hA
      obtain ⟨u, hu, v, hv, huv⟩ := hd
      obtain ⟨q, hqI, hq⟩ := hs i u (hV u hu) v (hV v hv) ⟨q0, huv⟩
      have hd' : Disagree V q := ⟨u, hu, v, hv, hq⟩
      have hlt := ask_shrinks (t := ts i) hd'
      obtain ⟨cs, hI, he, hag⟩ := ih (ask V q (ts i q)) (by omega)
        (fun r hr => hV r (mem_ask.mp hr).1) (truth_kept q ht)
      refine ⟨q :: cs, ?_, Effective.cons trivial hd' he, by simpa [run] using hag⟩
      intro q' hq'
      rcases List.mem_cons.mp hq' with h | h
      · rw [h]; exact hqI
      · exact hI q' h

/-- THE WHOLE THING: if the person's meaning is a choice of the draft and the draft's slots can be
    told apart, then asking only about one slot at a time (each question isolating its slot)
    needs fewer questions than readings in each slot, and at the end the safe wish IS the true wish. -/
theorem factored_correct {D : Draft ι} {ts : ι → Cand} (hc : Chose D ts) (hs : Separable D) :
    ∃ cs : ι → List (Store × Store), (∀ i, ∀ q ∈ cs i, Isolates D i q) ∧
      (∀ i, (cs i).length < (D i).length) ∧
      ∀ s s', safe (fun i => run (ans ts) (D i) (cs i)) s s' ↔ trueW ts s s' := by
  have key : ∀ i, ∃ cs : List (Store × Store), (∀ q ∈ cs, Isolates D i q) ∧
      Effective (ts i) (fun _ => True) (D i) cs ∧ Agree (run (ts i) (D i) cs) (fun _ => True) :=
    fun i => exists_isolated_aux hs i (D i).length (D i) (Nat.le_refl _) (fun r hr => hr) (hc i)
  let cs : ι → List (Store × Store) := fun i => Classical.choose (key i)
  have spec := fun i => Classical.choose_spec (key i)
  have hI : ∀ i, ∀ q ∈ cs i, Isolates D i q := fun i => (spec i).1
  have hrun : ∀ i, run (ans ts) (D i) (cs i) = run (ts i) (D i) (cs i) :=
    fun i => run_isolated hc (cs i) (D i) (hI i)
  refine ⟨cs, hI, fun i => ?_, fun s s' => ?_⟩
  · have h : (cs i).length + 1 ≤ (D i).length := effective_bound (spec i).2.1 (hc i)
    omega
  · have hA : ∀ i, Agree (run (ans ts) (D i) (cs i)) (fun _ => True) := fun i => by
      rw [hrun i]
      exact (spec i).2.2
    exact safe_after_iff hc hI hA s s'

/-! ### Example: two slots -/

-- Slot `false`: which number goes in cell 2 ("one of them" or "the larger", cells 0 and 1).
-- Slot `true`:  how cell 3 relates to cell 4 ("equal" or "at least").
abbrev cEq : Cand := fun p => decide (p.2 3 = p.1 4)
abbrev cGe : Cand := fun p => decide (p.1 4 ≤ p.2 3)

abbrev D2 : Draft Bool := fun b => if b then [cEq, cGe] else [cPick, cMax]

-- The person means: the larger, and equal.
abbrev ts2 : Bool → Cand := fun b => if b then cEq else cMax

theorem chose2 : Chose D2 ts2 := fun b => by cases b <;> simp [D2, ts2]

abbrev s4 : Store := fun k => if k = 4 then 7 else sA k
-- cell 3 = 7: both readings of slot `true` accept.  Cell 2 = 3 (the smaller): tells the readings of slot `false` apart.
abbrev eA : Store := fun k => if k = 3 then 7 else if k = 2 then 3 else s4 k
-- cell 2 = 5 (the larger): both readings of slot `false` accept.  Cell 3 = 9: tells the readings of slot `true` apart.
abbrev eB : Store := fun k => if k = 3 then 9 else if k = 2 then 5 else s4 k

abbrev qa : Store × Store := (s4, eA)
abbrev qb : Store × Store := (s4, eB)

theorem qa_isolates : Isolates D2 false qa := by
  intro j hj r hr
  cases j
  · exact absurd rfl hj
  · simp [D2] at hr
    rcases hr with rfl | rfl <;> decide

theorem qb_isolates : Isolates D2 true qb := by
  intro j hj r hr
  cases j
  · simp [D2] at hr
    rcases hr with rfl | rfl <;> decide
  · exact absurd rfl hj

theorem slot0_after : run (ans ts2) (D2 false) [qa] = [cMax] := by
  rw [run_isolated chose2 [qa] (D2 false)
    (by intro q hq; simp at hq; subst hq; exact qa_isolates)]
  rfl

theorem slot1_after : run (ans ts2) (D2 true) [qb] = [cEq] := by
  rw [run_isolated chose2 [qb] (D2 true)
    (by intro q hq; simp at hq; subst hq; exact qb_isolates)]
  rfl

abbrev cs2 : Bool → List (Store × Store) := fun b => if b then [qb] else [qa]

theorem ex_isolating : ∀ i, ∀ q ∈ cs2 i, Isolates D2 i q := by
  intro i q hq
  cases i
  · simp [cs2] at hq
    subst hq
    exact qa_isolates
  · simp [cs2] at hq
    subst hq
    exact qb_isolates

/-- Two questions (one per slot), each about ONE slot, and the safe wish IS the true wish.
    (Asking about both slots jointly would have to sort through all 4 combinations.) -/
theorem ex_settled (s s' : Store) :
    safe (fun i => run (ans ts2) (D2 i) (cs2 i)) s s' ↔ trueW ts2 s s' := by
  apply safe_after_iff chose2 ex_isolating _ s s'
  intro i
  cases i
  · show Agree (run (ans ts2) (D2 false) [qa]) (fun _ => True)
    rw [slot0_after]
    intro u hu v hv c _
    simp at hu hv
    rw [hu, hv]
  · show Agree (run (ans ts2) (D2 true) [qb]) (fun _ => True)
    rw [slot1_after]
    intro u hu v hv c _
    simp at hu hv
    rw [hu, hv]

/-- WHY ISOLATION MATTERS.  The example `qb` is NOT isolating for slot `false`: the reading "equal"
    of the other slot rejects it, so the whole answer is "no", although the true reading of slot
    `false` ("the larger") says yes.  Using that answer on slot `false` throws away EVERY reading,
    the true one included. -/
theorem nonisolating_loses_truth :
    ¬ Isolates D2 false qb ∧ ans ts2 qb = false ∧ ts2 false qb = true ∧
      ask (D2 false) qb (ans ts2 qb) = [] := by
  have hn : ¬ ∀ j, ts2 j qb = true := fun h => absurd (h true) (by decide)
  have hans : ans ts2 qb = false := by
    rw [Bool.eq_false_iff]
    intro h
    exact hn (ans_eq_true_iff.mp h)
  refine ⟨fun h => absurd (h true (by decide) cEq (by simp [D2])) (by decide), hans, by decide, ?_⟩
  rw [hans]
  rfl

end Slots

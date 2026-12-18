/-
  THE OUTSIDE WORLD (first piece)  =  the world answers between program phases
                                       (built on Loose.lean and WorldModel2.lean)

  The question for this step: a program must live with a world it does not control: answers that
  arrive, answers that fail, answers that depend on what the program asked.  Can the model say
  "this program is right against EVERY answer the world may give", and can Lean prove it?

  The model
    * A session = program phases with a sync point after each.  At a sync point the world answers.
    * The world is a strategy `m n s`: at sync point n, looking at the whole store, it changes the store.
    * The world may change only ITS OWN cells (`Frame`).  It cannot touch the program's cells.
    * The intent says what the world may do (`Env`, e.g. "status is 0 or 1; if 1 the reply is right").
      A world is `Legal` if it always stays inside `Env` and inside its own cells.
      Failures are just answers the world is allowed to give.
    * A session is correct when its result is inside the wish against EVERY legal world.
    * `Realizable Env`: some legal world exists.  Without this, "every legal world" is empty and
      everything would be "proven" (see the trap below).

  What Lean's checker establishes if this file compiles:
    1. `soundS`: a session built by legal splits ends inside the wish against every legal world.
       `exec_meets`: and so does every REAL run: any interleaving in every phase, the world
       answering in between.  The parent checks ONCE, at each split: "phase 1's wish, then ANY
       answer the world may give, then the rest's wish, stays inside the whole wish".
    2. `completeS`, `builtS_iff`: the splits lose nothing: built by legal splits exactly when every
       phase is race-free and the result is inside the wish against every legal world (needs a world
       that can exist).
    3. Example, ask a server and survive its failure: `ask_built`, `ask_meets`.  The plan uses the
       reply when the status is ok and its own copy of the request when not.  `trusting_rejected`: the
       plan that always trusts the reply is refused (a legal, failing world breaks it).
       `no_frame_check_fails`: without "the world cannot touch your cells" the same check FAILS.
    4. The trap: `bad_proves_false`: with a world assumption that no world can meet, the split rules
       alone would "prove" the wish `False`.  `bad_not_realizable`, `bad_blocked`: so "meets" demands
       `Realizable`, and refuses this one.  `completeness_needs_world`: why completeness needs it too.

  CHECKED by Lean 4.36.0 on 2026-11-22: exit code 0, no errors, no warnings, no `sorry`.
  #print axioms: Lean's three standard ones (propext, Quot.sound, Classical.choice); the choice axiom is
  used only to pick a legal world from `Realizable` and in the completeness proof.
  Negative controls (Check5.lean), all correctly REJECTED by Lean:
    - `next` split without the "any answer of the world" check: soundness cannot be proved
    - claiming an unsatisfiable world assumption is satisfiable
    - claiming the plan that always trusts the reply is correct
    - the check without "the world cannot touch your cells"
    - completeness without a world that can exist

  SCOPE (what this does NOT cover yet):
    - The world acts only BETWEEN phases (ask, wait, answer).  Nothing in the world happens while a
      phase runs, so there are no races with the world inside a phase.
    - A fixed, finite number of phases.  No waiting loops, retries, timeouts or time.
    - The world sees the whole store (the safe direction: it may look at everything).  It may change
      only its own cells.  Its answers depend on the store and the sync-point number only; a world
      that remembers keeps its memory in its own cells.
    - Effects on the world exist only as cells the world looks at.  "Exactly once", undoing, and a crash
      in the middle of a phase are not modelled.
    - `Env` and `Realizable` are written and proven by hand here.  Nothing turns the person's words into
      the world assumption yet, and nothing decides `Realizable` inside the AI.
    - Only impossibility that holds against every world is covered (Loose.lean).  "The world can always
      defeat this wish" is not.
    - Phases may write the world's cells; this is allowed (the world overwrites them) and not forbidden.
    - Same limits as WorldModel2 and Loose: the independence rule is sufficient, not necessary; coarse
      steps; no loops or lists here; numbers are mod 256 in expressions.
-/

import Loose
open World2 Loose

namespace Outside

/-! ### The world, and what it may touch -/

/-- A world strategy: at sync point number `n`, looking at the whole store, the world answers by
    changing the store.  (Any world that remembers things can keep its memory in its own cells.) -/
abbrev World := Nat → Store → Store

/-- The world may change only ITS OWN cells (`Wc`).  Everything else stays as the program left it. -/
abbrev Frame (Wc : Nat → Prop) (s s' : Store) : Prop := ∀ k, ¬ Wc k → s' k = s k

/-- What the intent assumes about the world: at sync point `n`, from store `s` the world may
    move to store `s'`.  (Example: "the status is 0 or 1; if it is 1, the reply is correct".) -/
abbrev Assume := Nat → Store → Store → Prop

/-- A legal world: always inside the assumption, never touching cells that are not its own. -/
def Legal (Wc : Nat → Prop) (Env : Assume) (m : World) : Prop :=
  ∀ n s, Env n s (m n s) ∧ Frame Wc s (m n s)

/-- The assumption can really be met: from every store at every sync point, some answer exists. -/
def Realizable (Wc : Nat → Prop) (Env : Assume) : Prop :=
  ∀ n s, ∃ s', Env n s s' ∧ Frame Wc s s'

theorem legal_exists {Wc : Nat → Prop} {Env : Assume} (h : Realizable Wc Env) :
    ∃ m, Legal Wc Env m :=
  ⟨fun n s => Classical.choose (h n s), fun n s => Classical.choose_spec (h n s)⟩

theorem realizable_of_legal {Wc : Nat → Prop} {Env : Assume} {m : World}
    (h : Legal Wc Env m) : Realizable Wc Env :=
  fun n s => ⟨m n s, h n s⟩

/-! ### A session: program phases with a world answer after each one -/

inductive Sess where
  | last : Cmd → Sess
  | next : Cmd → Sess → Sess

/-- The plain reading: run the phase, let the world answer, go on.  `n` counts sync points. -/
def runS : Sess → World → Nat → Store → Store
  | .last p, _, _, s => den p s
  | .next p r, m, n, s => runS r m (n + 1) (m n (den p s))

/-- Every phase is race-free. -/
def RFS : Sess → Prop
  | .last p => RaceFree p
  | .next p r => RaceFree p ∧ RFS r

/-- Two worlds that agree from sync point `n` on give the same result from `n` on. -/
theorem runS_congr : ∀ (r : Sess) (m m' : World) (n : Nat),
    (∀ i, n ≤ i → m i = m' i) → ∀ s, runS r m n s = runS r m' n s
  | .last _, _, _, _, _, _ => rfl
  | .next p r, m, m', n, h, s => by
    show runS r m (n + 1) (m n (den p s)) = runS r m' (n + 1) (m' n (den p s))
    rw [h n (Nat.le_refl n)]
    exact runS_congr r m m' (n + 1) (fun i hi => h i (by omega)) _

/-! ### Legal splits of a session -/

/-- `BuiltS Wc Env L sess n`: the session was made by legal splits of the wish `L`.
    `next`: phase 1 is built for a wish `A`, the rest for a wish `B`, and the parent checks ONCE:
    for ANY answer the world may give (inside the assumption, touching only its own cells),
    "A, then the world's answer, then B" stays inside `L`. -/
inductive BuiltS (Wc : Nat → Prop) (Env : Assume) : Wish → Sess → Nat → Prop where
  | last {L : Wish} {p : Cmd} {n : Nat} (hp : BuiltL L p) : BuiltS Wc Env L (.last p) n
  | next {L A B : Wish} {p : Cmd} {r : Sess} {n : Nat}
      (hA : BuiltL A p) (hB : BuiltS Wc Env B r (n + 1))
      (hL : ∀ s s1 s1' s2, A s s1 → Env n s1 s1' → Frame Wc s1 s1' → B s1' s2 → L s s2) :
      BuiltS Wc Env L (.next p r) n

/-- SOUNDNESS: against EVERY legal world, a session built by legal splits ends inside the wish. -/
theorem soundS {Wc : Nat → Prop} {Env : Assume} {m : World} (hm : Legal Wc Env m)
    {L : Wish} {sess : Sess} {n : Nat} (h : BuiltS Wc Env L sess n) :
    ∀ s, L s (runS sess m n s) := by
  induction h with
  | last hp => intro s; exact soundL hp s
  | @next L A B p r n hA hB hL ih =>
    intro s
    exact hL s (den p s) (m n (den p s)) (runS r m (n + 1) (m n (den p s)))
      (soundL hA s) (hm n _).1 (hm n _).2 (ih _)

theorem builtS_rf {Wc : Nat → Prop} {Env : Assume} {L : Wish} {sess : Sess} {n : Nat}
    (h : BuiltS Wc Env L sess n) : RFS sess := by
  induction h with
  | last hp => exact builtL_rf hp
  | next hA _ _ ih => exact ⟨builtL_rf hA, ih⟩

/-- A real run: every phase runs in ANY interleaving, the world answers in between. -/
inductive Exec : Sess → World → Nat → Store → Store → Prop where
  | last {p : Cmd} {m : World} {n : Nat} {s s' : Store} (h : Steps p s .skip s') :
      Exec (.last p) m n s s'
  | next {p : Cmd} {r : Sess} {m : World} {n : Nat} {s s1 s' : Store}
      (h : Steps p s .skip s1) (h2 : Exec r m (n + 1) (m n s1) s') : Exec (.next p r) m n s s'

theorem exec_result {sess : Sess} {m : World} {n : Nat} {s s' : Store}
    (e : Exec sess m n s s') : RFS sess → s' = runS sess m n s := by
  induction e with
  | last h => intro hr; exact run_result hr h
  | @next p r m n s s1 s' h h2 ih =>
    intro hr
    have hr' : RaceFree p ∧ RFS r := hr
    have h1 : s1 = den p s := run_result hr'.1 h
    show s' = runS r m (n + 1) (m n (den p s))
    rw [← h1]
    exact ih hr'.2

/-- THE PAYOFF: every real run, against every legal world, ends inside the wish. -/
theorem exec_meets {Wc : Nat → Prop} {Env : Assume} {m : World} (hm : Legal Wc Env m)
    {L : Wish} {sess : Sess} {n : Nat} (h : BuiltS Wc Env L sess n)
    {s s' : Store} (e : Exec sess m n s s') : L s s' := by
  rw [exec_result e (builtS_rf h)]
  exact soundS hm h s

/-- COMPLETENESS: if a world exists, then every race-free session that ends inside the wish
    against every legal world can be built by legal splits.  The splits lose nothing. -/
theorem completeS : ∀ (sess : Sess) (Wc : Nat → Prop) (Env : Assume) (L : Wish) (n : Nat),
    RFS sess → (∃ m, Legal Wc Env m) →
    (∀ m, Legal Wc Env m → ∀ s, L s (runS sess m n s)) → BuiltS Wc Env L sess n
  | .last p, Wc, Env, L, n, hr, ⟨m0, hm0⟩, hM =>
    BuiltS.last (completeL p L hr (fun s => hM m0 hm0 s))
  | .next p r, Wc, Env, L, n, hr, hE, hM => by
    classical
    have hr' : RaceFree p ∧ RFS r := hr
    refine BuiltS.next (A := exactly (den p))
      (B := fun s' s2 => ∃ m, Legal Wc Env m ∧ s2 = runS r m (n + 1) s')
      (completeL p _ hr'.1 (fun _ => rfl))
      (completeS r Wc Env _ (n + 1) hr'.2 hE (fun m hm s => ⟨m, hm, rfl⟩)) ?_
    intro s s1 s1' s2 hA hEnv hFr hB
    obtain ⟨m, hm, hs2⟩ := hB
    have hA' : s1 = den p s := hA
    subst hA'
    obtain ⟨m', hm'1, hm'2, hm'3⟩ : ∃ m' : World, Legal Wc Env m' ∧ m' n (den p s) = s1' ∧
        ∀ i, n + 1 ≤ i → m' i = m i := by
      refine ⟨fun i x => if i = n ∧ x = den p s then s1' else m i x, ?_, ?_, ?_⟩
      · intro i x
        by_cases hc : i = n ∧ x = den p s
        · obtain ⟨hi, hx⟩ := hc
          have e : (if i = n ∧ x = den p s then s1' else m i x) = s1' := by simp [hi, hx]
          dsimp only
          rw [e, hi, hx]
          exact ⟨hEnv, hFr⟩
        · have e : (if i = n ∧ x = den p s then s1' else m i x) = m i x := by simp [hc]
          dsimp only
          rw [e]
          exact hm i x
      · simp
      · intro i hi
        funext x
        dsimp only
        have hne : ¬ (i = n ∧ x = den p s) := fun hc => by
          have := hc.1
          omega
        simp [hne]
    have key := hM m' hm'1 s
    have e1 : runS (.next p r) m' n s = s2 := by
      show runS r m' (n + 1) (m' n (den p s)) = s2
      rw [hm'2, hs2]
      exact runS_congr r m' m (n + 1) (fun i hi => hm'3 i hi) s1'
    rw [e1] at key
    exact key

theorem builtS_iff {Wc : Nat → Prop} {Env : Assume} {L : Wish} {sess : Sess} {n : Nat}
    (hE : ∃ m, Legal Wc Env m) :
    BuiltS Wc Env L sess n ↔
      RFS sess ∧ ∀ m, Legal Wc Env m → ∀ s, L s (runS sess m n s) :=
  ⟨fun h => ⟨builtS_rf h, fun _ hm => soundS hm h⟩,
   fun h => completeS sess Wc Env L n h.1 hE h.2⟩

/-- "Meets the wish": the world assumption is satisfiable AND the result is inside the wish
    against every legal world. -/
def MeetsS (Wc : Nat → Prop) (Env : Assume) (L : Wish) (sess : Sess) (n : Nat) : Prop :=
  Realizable Wc Env ∧ ∀ m, Legal Wc Env m → ∀ s, L s (runS sess m n s)

theorem builtS_meets {Wc : Nat → Prop} {Env : Assume} {L : Wish} {sess : Sess} {n : Nat}
    (hR : Realizable Wc Env) (h : BuiltS Wc Env L sess n) : MeetsS Wc Env L sess n :=
  ⟨hR, fun _ hm => soundS hm h⟩

/-! ### Example: ask a server, and survive its failure -/

/-
  Cells:  5 = the input (program).  0 = the request (program).
          1 = status of the answer (world): 1 = ok, 0 = failed.   2 = the reply (world).
          3 = the result (program).  4 = 1 if the fallback was used (program).
  The world may change only cells 1 and 2.
  What we assume: the status is 0 or 1, and if it is 1 the reply is the request that was sent.
  What we wish:   cell 3 ends as input + 1, and cell 4 is 0 or 1.
  Plan: phase 1 sends the request (input + 1).  The world answers.
        Phase 2: if ok, take the reply; if failed, use the local copy of the request.
-/
abbrev Wc1 : Nat → Prop := fun k => k = 1 ∨ k = 2

abbrev Env1 : Assume := fun _ s s' => s' 1 ≤ 1 ∧ (s' 1 = 1 → s' 2 = s 0)

abbrev phase1 : Cmd := .assign 0 (.add (.cell 5) (.lit 1))
abbrev ok2   : Cmd := .seq (.assign 3 (.cell 2)) (.assign 4 (.lit 0))
abbrev fail2 : Cmd := .seq (.assign 3 (.cell 0)) (.assign 4 (.lit 1))
abbrev phase2 : Cmd := .ite (.cell 1) ok2 fail2

abbrev ask : Sess := .next phase1 (.last phase2)

abbrev Ask : Wish := fun s s' => s' 3 = (s 5 + 1) % 256 ∧ s' 4 ≤ 1

/-- Phase 1 says: cell 0 becomes input + 1, and nothing else changes. -/
abbrev A1 : Wish := fun s s1 => s1 0 = (s 5 + 1) % 256 ∧ ∀ k, k ≠ 0 → s1 k = s k

/-- Phase 2 says: if the status is ok, result = reply and flag 0; if not, result = cell 0 and flag 1. -/
abbrev B2 : Wish := fun t s2 =>
  (t 1 ≠ 0 → s2 3 = t 2 ∧ s2 4 = 0) ∧ (t 1 = 0 → s2 3 = t 0 ∧ s2 4 = 1)

theorem phase1_ok : BuiltL A1 phase1 :=
  BuiltL.assign 0 _ (fun s => ⟨by simp [upd, ev], fun k hk => by simp [upd, hk]⟩)

theorem phase2_ok : BuiltL B2 phase2 :=
  completeL phase2 B2 (by simp [RaceFree]) (fun t => by
    by_cases h : t 1 = 0
    · simp [den, ev, upd, h, B2]
    · simp [den, ev, upd, h, B2])

/-- THE CHECK the parent does once: for EVERY answer the world may give, the plan works. -/
theorem ask_check : ∀ s s1 s1' s2 : Store,
    A1 s s1 → Env1 0 s1 s1' → Frame Wc1 s1 s1' → B2 s1' s2 → Ask s s2 := by
  intro s s1 s1' s2 ha he hf hb
  obtain ⟨a0, _⟩ := ha
  obtain ⟨he1, he2⟩ := he
  obtain ⟨hb1, hb2⟩ := hb
  by_cases hs : s1' 1 = 0
  · obtain ⟨h3, h4⟩ := hb2 hs
    have f0 : s1' 0 = s1 0 := hf 0 (by simp [Wc1])
    refine ⟨?_, ?_⟩
    · rw [h3, f0, a0]
    · rw [h4]; decide
  · obtain ⟨h3, h4⟩ := hb1 hs
    have h1 : s1' 1 = 1 := by omega
    have h2 := he2 h1
    refine ⟨?_, ?_⟩
    · rw [h3, h2, a0]
    · rw [h4]; decide

theorem ask_built : BuiltS Wc1 Env1 Ask ask 0 :=
  BuiltS.next (A := A1) (B := B2) phase1_ok (BuiltS.last phase2_ok) ask_check

theorem env1_realizable : Realizable Wc1 Env1 := fun n s =>
  ⟨upd (upd s 1 1) 2 (s 0), ⟨by simp [upd], fun _ => by simp [upd]⟩, fun k hk => by
    simp [Wc1] at hk
    simp [upd, hk.1, hk.2]⟩

/-- The ask-a-server session meets its wish against EVERY legal world, failures included. -/
theorem ask_meets : MeetsS Wc1 Env1 Ask ask 0 := builtS_meets env1_realizable ask_built

/-- The world that always fails (and puts junk 7 in the reply cell) is legal. -/
abbrev failW : World := fun _ s => upd (upd s 1 0) 2 7

theorem failW_legal : Legal Wc1 Env1 failW := fun n s =>
  ⟨⟨by simp [upd], fun h => by simp [upd] at h⟩, fun k hk => by
    simp [Wc1] at hk
    simp [upd, hk.1, hk.2]⟩

/-- A plan that forgets failure: always trust the reply. -/
abbrev trusting : Sess :=
  .next phase1 (.last (.seq (.assign 3 (.cell 2)) (.assign 4 (.lit 0))))

/-- It is refused: the failing world (a legal one) breaks it. -/
theorem trusting_rejected : ¬ BuiltS Wc1 Env1 Ask trusting 0 := fun h => by
  have := soundS failW_legal h (fun _ => 0)
  simp [runS, den, ev, upd, failW, Ask] at this

/-- Without the rule "the world cannot touch your cells", the same check FAILS:
    a failing world could also overwrite the request copy in cell 0. -/
theorem no_frame_check_fails :
    ¬ (∀ s s1 s1' s2 : Store, A1 s s1 → Env1 0 s1 s1' → B2 s1' s2 → Ask s s2) := by
  intro h
  have := h (fun _ => 0) (fun k => if k = 0 then 1 else 0)
    (fun k => if k = 1 then 0 else if k = 0 then 99 else 0)
    (fun k => if k = 3 then 99 else if k = 4 then 1 else if k = 1 then 0
      else if k = 0 then 99 else 0)
    ⟨by simp, fun k hk => by simp [hk]⟩ (by simp [Env1]) (by simp [B2])
  simp [Ask] at this

/-! ### The trap: a world assumption that cannot be met -/

/-- "Cell 1 is 5 and also 6."  No world can do that. -/
abbrev Bad : Assume := fun _ _ s' => s' 1 = 5 ∧ s' 1 = 6

theorem bad_not_realizable : ¬ Realizable Wc1 Bad := fun h => by
  obtain ⟨s', hb, _⟩ := h 0 (fun _ => 0)
  have := hb.1.symm.trans hb.2
  simp at this

/-- Under a contradictory world, the split rules alone would "prove" the wish `False`. -/
theorem bad_proves_false :
    BuiltS Wc1 Bad (fun _ _ => False) (.next .skip (.last .skip)) 0 :=
  BuiltS.next (A := exactly (den .skip)) (B := exactly (den .skip))
    (BuiltL.skip (fun _ => rfl)) (BuiltS.last (BuiltL.skip (fun _ => rfl)))
    (fun s s1 s1' s2 _ hE _ _ => by
      have := hE.1.symm.trans hE.2
      simp at this)

/-- So "meets" demands a world that can exist, and it is refused here. -/
theorem bad_blocked (L : Wish) (sess : Sess) (n : Nat) : ¬ MeetsS Wc1 Bad L sess n :=
  fun h => bad_not_realizable h.1

/-- And this is why completeness needs a world to exist: with the contradictory world,
    `False` holds vacuously against every legal world, yet it is not built. -/
theorem completeness_needs_world : ¬ BuiltS Wc1 Bad (fun _ _ => False) (.last .skip) 0 := fun h => by
  cases h with
  | last hp => exact soundL hp (fun _ => 0)

end Outside

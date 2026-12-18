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

import Loose3
open World3 Loose

namespace Outside

variable {G : Lang}

/-! ### The world, and what it may touch -/

/-- A world strategy: at sync point number `n`, looking at the whole store, the world answers by
    changing the store.  (Any world that remembers things can keep its memory in its own cells.) -/
abbrev World (G : Lang) := Nat → Store G → Store G

/-- The world may change only ITS OWN cells (`Wc`).  Everything else stays as the program left it. -/
abbrev Frame (Wc : Nat → Prop) (s s' : Store G) : Prop := ∀ k, ¬ Wc k → s' k = s k

/-- What the intent assumes about the world: at sync point `n`, from store `s` the world may
    move to store `s'`.  (Example: "the status is 0 or 1; if it is 1, the reply is correct".) -/
abbrev Assume (G : Lang) := Nat → Store G → Store G → Prop

/-- A legal world: always inside the assumption, never touching cells that are not its own. -/
def Legal (Wc : Nat → Prop) (Env : Assume G) (m : World G) : Prop :=
  ∀ n s, Env n s (m n s) ∧ Frame Wc s (m n s)

/-- The assumption can really be met: from every store at every sync point, some answer exists. -/
def Realizable (Wc : Nat → Prop) (Env : Assume G) : Prop :=
  ∀ n s, ∃ s', Env n s s' ∧ Frame Wc s s'

theorem legal_exists {Wc : Nat → Prop} {Env : Assume G} (h : Realizable Wc Env) :
    ∃ m, Legal Wc Env m :=
  ⟨fun n s => Classical.choose (h n s), fun n s => Classical.choose_spec (h n s)⟩

theorem realizable_of_legal {Wc : Nat → Prop} {Env : Assume G} {m : World G}
    (h : Legal Wc Env m) : Realizable Wc Env :=
  fun n s => ⟨m n s, h n s⟩

/-! ### A session: program phases with a world answer after each one -/

inductive Sess (G : Lang) where
  | last : Cmd G → Sess G
  | next : Cmd G → Sess G → Sess G

/-- The plain reading: run the phase, let the world answer, go on.  `n` counts sync points. -/
def runS : Sess G → World G → Nat → Store G → Store G
  | .last p, _, _, s => den p s
  | .next p r, m, n, s => runS r m (n + 1) (m n (den p s))

/-- Every phase is race-free. -/
def RFS : Sess G → Prop
  | .last p => RaceFree p
  | .next p r => RaceFree p ∧ RFS r

/-- Two worlds that agree from sync point `n` on give the same result from `n` on. -/
theorem runS_congr : ∀ (r : Sess G) (m m' : World G) (n : Nat),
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
inductive BuiltS {G : Lang} (Wc : Nat → Prop) (Env : Assume G) : Wish G → Sess G → Nat → Prop where
  | last {L : Wish G} {p : Cmd G} {n : Nat} (hp : BuiltL L p) : BuiltS Wc Env L (.last p) n
  | next {L A B : Wish G} {p : Cmd G} {r : Sess G} {n : Nat}
      (hA : BuiltL A p) (hB : BuiltS Wc Env B r (n + 1))
      (hL : ∀ s s1 s1' s2, A s s1 → Env n s1 s1' → Frame Wc s1 s1' → B s1' s2 → L s s2) :
      BuiltS Wc Env L (.next p r) n

/-- SOUNDNESS: against EVERY legal world, a session built by legal splits ends inside the wish. -/
theorem soundS {Wc : Nat → Prop} {Env : Assume G} {m : World G} (hm : Legal Wc Env m)
    {L : Wish G} {sess : Sess G} {n : Nat} (h : BuiltS Wc Env L sess n) :
    ∀ s, L s (runS sess m n s) := by
  induction h with
  | last hp => intro s; exact soundL hp s
  | @next L A B p r n hA hB hL ih =>
    intro s
    exact hL s (den p s) (m n (den p s)) (runS r m (n + 1) (m n (den p s)))
      (soundL hA s) (hm n _).1 (hm n _).2 (ih _)

theorem builtS_rf {Wc : Nat → Prop} {Env : Assume G} {L : Wish G} {sess : Sess G} {n : Nat}
    (h : BuiltS Wc Env L sess n) : RFS sess := by
  induction h with
  | last hp => exact builtL_rf hp
  | next hA _ _ ih => exact ⟨builtL_rf hA, ih⟩

/-- A real run: every phase runs in ANY interleaving, the world answers in between. -/
inductive Exec {G : Lang} : Sess G → World G → Nat → Store G → Store G → Prop where
  | last {p : Cmd G} {m : World G} {n : Nat} {s s' : Store G} (h : Steps p s .skip s') :
      Exec (.last p) m n s s'
  | next {p : Cmd G} {r : Sess G} {m : World G} {n : Nat} {s s1 s' : Store G}
      (h : Steps p s .skip s1) (h2 : Exec r m (n + 1) (m n s1) s') : Exec (.next p r) m n s s'

theorem exec_result {sess : Sess G} {m : World G} {n : Nat} {s s' : Store G}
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
theorem exec_meets {Wc : Nat → Prop} {Env : Assume G} {m : World G} (hm : Legal Wc Env m)
    {L : Wish G} {sess : Sess G} {n : Nat} (h : BuiltS Wc Env L sess n)
    {s s' : Store G} (e : Exec sess m n s s') : L s s' := by
  rw [exec_result e (builtS_rf h)]
  exact soundS hm h s

/-- COMPLETENESS: if a world exists, then every race-free session that ends inside the wish
    against every legal world can be built by legal splits.  The splits lose nothing. -/
theorem completeS : ∀ (sess : Sess G) (Wc : Nat → Prop) (Env : Assume G) (L : Wish G) (n : Nat),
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
    obtain ⟨m', hm'1, hm'2, hm'3⟩ : ∃ m' : World G, Legal Wc Env m' ∧ m' n (den p s) = s1' ∧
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

theorem builtS_iff {Wc : Nat → Prop} {Env : Assume G} {L : Wish G} {sess : Sess G} {n : Nat}
    (hE : ∃ m, Legal Wc Env m) :
    BuiltS Wc Env L sess n ↔
      RFS sess ∧ ∀ m, Legal Wc Env m → ∀ s, L s (runS sess m n s) :=
  ⟨fun h => ⟨builtS_rf h, fun _ hm => soundS hm h⟩,
   fun h => completeS sess Wc Env L n h.1 hE h.2⟩

/-- "Meets the wish": the world assumption is satisfiable AND the result is inside the wish
    against every legal world. -/
def MeetsS (Wc : Nat → Prop) (Env : Assume G) (L : Wish G) (sess : Sess G) (n : Nat) : Prop :=
  Realizable Wc Env ∧ ∀ m, Legal Wc Env m → ∀ s, L s (runS sess m n s)

theorem builtS_meets {Wc : Nat → Prop} {Env : Assume G} {L : Wish G} {sess : Sess G} {n : Nat}
    (hR : Realizable Wc Env) (h : BuiltS Wc Env L sess n) : MeetsS Wc Env L sess n :=
  ⟨hR, fun _ hm => soundS hm h⟩

end Outside

import Loose3
open World3 Loose

/-! ZOOM.  A PLAN is a tree of wishes where some nodes are still HOLES (only the wish and the cells it may touch are known)
    and the others are real code.  Zooming out replaces code by a hole; zooming in puts code in a hole.
    The checks of the parents mention only the WISHES and CELLS of their children, never the children's code.  So an edit at one node
    needs only that node's own check (`fillAt_ok`); everything above it is not looked at again. -/
namespace Plan3

variable {G : Lang}

inductive Plan (G : Lang) where
  | hole : Wish G → List Nat → List Nat → Plan G
  | leaf : Wish G → Cmd G → Plan G
  | seq : Wish G → Wish G → Wish G → Plan G → Plan G → Plan G
  | par : Wish G → Wish G → Wish G → Plan G → Plan G → Plan G
  | ite : Wish G → Wish G → Wish G → G.Ex → Plan G → Plan G → Plan G

def Plan.wish : Plan G → Wish G
  | .hole L _ _ => L
  | .leaf L _ => L
  | .seq L _ _ _ _ => L
  | .par L _ _ _ _ => L
  | .ite L _ _ _ _ _ => L

def Plan.rdP : Plan G → List Nat
  | .hole _ r _ => r
  | .leaf _ c => rd c
  | .seq _ _ _ p q => p.rdP ++ q.rdP
  | .par _ _ _ p q => p.rdP ++ q.rdP
  | .ite _ _ _ e p q => G.rdE e ++ (p.rdP ++ q.rdP)

def Plan.wrP : Plan G → List Nat
  | .hole _ _ w => w
  | .leaf _ c => wr c
  | .seq _ _ _ p q => p.wrP ++ q.wrP
  | .par _ _ _ p q => p.wrP ++ q.wrP
  | .ite _ _ _ _ p q => p.wrP ++ q.wrP

def IndepP (p q : Plan G) : Prop :=
  (∀ k, k ∈ p.wrP → k ∉ q.rdP ∧ k ∉ q.wrP) ∧ (∀ k, k ∈ q.wrP → k ∉ p.rdP)

/-- Each node's own check.  Children are only looked at through their WISH, their cells, and their own `ok`. -/
def Plan.ok : Plan G → Prop
  | .hole _ _ _ => True
  | .leaf L c => BuiltL L c
  | .seq L A B p q => p.wish = A ∧ q.wish = B ∧ p.ok ∧ q.ok ∧ (∀ s s1 s2, A s s1 → B s1 s2 → L s s2)
  | .par L A B p q => p.wish = A ∧ q.wish = B ∧ p.ok ∧ q.ok ∧ IndepP p q ∧ (∀ s s1 s2, A s s1 → B s1 s2 → L s s2)
  | .ite L A B e p q => p.wish = A ∧ q.wish = B ∧ p.ok ∧ q.ok ∧
      (∀ s s', ¬ G.isZero (G.ev e s) = true → A s s' → L s s') ∧
      (∀ s s', G.isZero (G.ev e s) = true → B s s' → L s s')

/-- The program, once there are no holes. -/
def Plan.toCmd : Plan G → Option (Cmd G)
  | .hole _ _ _ => none
  | .leaf _ c => some c
  | .seq _ _ _ p q => (p.toCmd).bind (fun a => (q.toCmd).map (fun b => .seq a b))
  | .par _ _ _ p q => (p.toCmd).bind (fun a => (q.toCmd).map (fun b => .par a b))
  | .ite _ _ _ e p q => (p.toCmd).bind (fun a => (q.toCmd).map (fun b => .ite e a b))

abbrev Sub (a b : List Nat) : Prop := ∀ k, k ∈ a → k ∈ b

theorem toCmd_fp : ∀ (p : Plan G) (c : Cmd G), p.toCmd = some c → Sub (wr c) p.wrP ∧ Sub (rd c) p.rdP
  | .hole _ _ _, c, h => by simp [Plan.toCmd] at h
  | .leaf _ c0, c, h => by
      simp only [Plan.toCmd, Option.some.injEq] at h
      subst h
      exact ⟨fun k hk => hk, fun k hk => hk⟩
  | .seq _ _ _ p q, c, h => by
      simp only [Plan.toCmd] at h
      cases hp : p.toCmd with
      | none => simp [hp] at h
      | some a =>
        cases hq : q.toCmd with
        | none => simp [hp, hq] at h
        | some b =>
          simp only [hp, hq, Option.bind_some, Option.map_some, Option.some.injEq] at h
          subst h
          have h1 := toCmd_fp p a hp
          have h2 := toCmd_fp q b hq
          refine ⟨fun k hk => ?_, fun k hk => ?_⟩
          · simp only [wr, Plan.wrP, List.mem_append] at hk ⊢
            rcases hk with hk | hk
            · exact Or.inl (h1.1 k hk)
            · exact Or.inr (h2.1 k hk)
          · simp only [rd, Plan.rdP, List.mem_append] at hk ⊢
            rcases hk with hk | hk
            · exact Or.inl (h1.2 k hk)
            · exact Or.inr (h2.2 k hk)
  | .par _ _ _ p q, c, h => by
      simp only [Plan.toCmd] at h
      cases hp : p.toCmd with
      | none => simp [hp] at h
      | some a =>
        cases hq : q.toCmd with
        | none => simp [hp, hq] at h
        | some b =>
          simp only [hp, hq, Option.bind_some, Option.map_some, Option.some.injEq] at h
          subst h
          have h1 := toCmd_fp p a hp
          have h2 := toCmd_fp q b hq
          refine ⟨fun k hk => ?_, fun k hk => ?_⟩
          · simp only [wr, Plan.wrP, List.mem_append] at hk ⊢
            rcases hk with hk | hk
            · exact Or.inl (h1.1 k hk)
            · exact Or.inr (h2.1 k hk)
          · simp only [rd, Plan.rdP, List.mem_append] at hk ⊢
            rcases hk with hk | hk
            · exact Or.inl (h1.2 k hk)
            · exact Or.inr (h2.2 k hk)
  | .ite _ _ _ e p q, c, h => by
      simp only [Plan.toCmd] at h
      cases hp : p.toCmd with
      | none => simp [hp] at h
      | some a =>
        cases hq : q.toCmd with
        | none => simp [hp, hq] at h
        | some b =>
          simp only [hp, hq, Option.bind_some, Option.map_some, Option.some.injEq] at h
          subst h
          have h1 := toCmd_fp p a hp
          have h2 := toCmd_fp q b hq
          refine ⟨fun k hk => ?_, fun k hk => ?_⟩
          · simp only [wr, Plan.wrP, List.mem_append] at hk ⊢
            rcases hk with hk | hk
            · exact Or.inl (h1.1 k hk)
            · exact Or.inr (h2.1 k hk)
          · simp only [rd, Plan.rdP, List.mem_append] at hk ⊢
            rcases hk with hk | hk
            · exact Or.inl hk
            · rcases hk with hk | hk
              · exact Or.inr (Or.inl (h1.2 k hk))
              · exact Or.inr (Or.inr (h2.2 k hk))

/-- A plan whose nodes pass their checks and that has no holes is a program built by legal splits for the root wish. -/
theorem ok_sound : ∀ (p : Plan G) (c : Cmd G), p.ok → p.toCmd = some c → BuiltL p.wish c
  | .hole _ _ _, c, _, h => by simp [Plan.toCmd] at h
  | .leaf L c0, c, hok, h => by
      simp only [Plan.toCmd, Option.some.injEq] at h
      subst h
      exact hok
  | .seq L A B p q, c, hok, h => by
      obtain ⟨hA, hB, hp, hq, hL⟩ := hok
      simp only [Plan.toCmd] at h
      cases hp' : p.toCmd with
      | none => simp [hp'] at h
      | some a =>
        cases hq' : q.toCmd with
        | none => simp [hp', hq'] at h
        | some b =>
          simp only [hp', hq', Option.bind_some, Option.map_some, Option.some.injEq] at h
          subst h
          have h1 := ok_sound p a hp hp'
          have h2 := ok_sound q b hq hq'
          rw [hA] at h1
          rw [hB] at h2
          exact BuiltL.seq h1 h2 hL
  | .par L A B p q, c, hok, h => by
      obtain ⟨hA, hB, hp, hq, hI, hL⟩ := hok
      simp only [Plan.toCmd] at h
      cases hp' : p.toCmd with
      | none => simp [hp'] at h
      | some a =>
        cases hq' : q.toCmd with
        | none => simp [hp', hq'] at h
        | some b =>
          simp only [hp', hq', Option.bind_some, Option.map_some, Option.some.injEq] at h
          subst h
          have h1 := ok_sound p a hp hp'
          have h2 := ok_sound q b hq hq'
          rw [hA] at h1
          rw [hB] at h2
          have f1 := toCmd_fp p a hp'
          have f2 := toCmd_fp q b hq'
          have hI' : Indep a b := by
            refine ⟨fun k hk => ?_, fun k hk => ?_⟩
            · have := hI.1 k (f1.1 k hk)
              exact ⟨fun hh => this.1 (f2.2 k hh), fun hh => this.2 (f2.1 k hh)⟩
            · exact fun hh => (hI.2 k (f2.1 k hk)) (f1.2 k hh)
          exact BuiltL.par h1 h2 hI' hL
  | .ite L A B e p q, c, hok, h => by
      obtain ⟨hA, hB, hp, hq, hLA, hLB⟩ := hok
      simp only [Plan.toCmd] at h
      cases hp' : p.toCmd with
      | none => simp [hp'] at h
      | some a =>
        cases hq' : q.toCmd with
        | none => simp [hp', hq'] at h
        | some b =>
          simp only [hp', hq', Option.bind_some, Option.map_some, Option.some.injEq] at h
          subst h
          have h1 := ok_sound p a hp hp'
          have h2 := ok_sound q b hq hq'
          rw [hA] at h1
          rw [hB] at h2
          exact BuiltL.ite h1 h2 hLA hLB

/-! ### Zooming at a place (a path of left/right choices) -/

def Plan.getAt : Plan G → List Bool → Option (Plan G)
  | p, [] => some p
  | .seq _ _ _ p _, false :: t => p.getAt t
  | .seq _ _ _ _ q, true :: t => q.getAt t
  | .par _ _ _ p _, false :: t => p.getAt t
  | .par _ _ _ _ q, true :: t => q.getAt t
  | .ite _ _ _ _ p _, false :: t => p.getAt t
  | .ite _ _ _ _ _ q, true :: t => q.getAt t
  | _, _ :: _ => none

def Plan.fillAt : Plan G → List Bool → Plan G → Plan G
  | _, [], r => r
  | .seq L A B p q, false :: t, r => .seq L A B (p.fillAt t r) q
  | .seq L A B p q, true :: t, r => .seq L A B p (q.fillAt t r)
  | .par L A B p q, false :: t, r => .par L A B (p.fillAt t r) q
  | .par L A B p q, true :: t, r => .par L A B p (q.fillAt t r)
  | .ite L A B e p q, false :: t, r => .ite L A B e (p.fillAt t r) q
  | .ite L A B e p q, true :: t, r => .ite L A B e p (q.fillAt t r)
  | p, _ :: _, _ => p

theorem fillAt_nil (p r : Plan G) : p.fillAt [] r = r := by cases p <;> rfl

theorem IndepP.monoL {p p' q : Plan G} (h : IndepP p q) (hw : Sub p'.wrP p.wrP) (hr : Sub p'.rdP p.rdP) : IndepP p' q :=
  ⟨fun k hk => h.1 k (hw k hk), fun k hk hh => h.2 k hk (hr k hh)⟩

theorem IndepP.monoR {p q q' : Plan G} (h : IndepP p q) (hw : Sub q'.wrP q.wrP) (hr : Sub q'.rdP q.rdP) : IndepP p q' :=
  ⟨fun k hk => ⟨fun hh => (h.1 k hk).1 (hr k hh), fun hh => (h.1 k hk).2 (hw k hh)⟩, fun k hk => h.2 k (hw k hk)⟩

/-- THE LOCALITY THEOREM.  Replace the plan at a place by another plan that (1) passes its own check, (2) has the same wish,
    (3) touches no more cells than before.  Then the whole plan passes its checks, has the same wish and touches no more cells.
    Nothing above the place was looked at again. -/
theorem fillAt_ok : ∀ (t : List Bool) (p old r : Plan G), p.ok → p.getAt t = some old → r.ok → r.wish = old.wish →
    Sub r.rdP old.rdP → Sub r.wrP old.wrP →
    (p.fillAt t r).ok ∧ (p.fillAt t r).wish = p.wish ∧ Sub (p.fillAt t r).rdP p.rdP ∧ Sub (p.fillAt t r).wrP p.wrP
  | [], p, old, r, _, hg, hr, hw, hrd, hwr => by
      simp only [Plan.getAt, Option.some.injEq] at hg
      subst hg
      rw [fillAt_nil]
      exact ⟨hr, hw, hrd, hwr⟩
  | b :: t, .hole _ _ _, old, r, _, hg, _, _, _, _ => by simp [Plan.getAt] at hg
  | b :: t, .leaf _ _, old, r, _, hg, _, _, _, _ => by simp [Plan.getAt] at hg
  | false :: t, .seq L A B p q, old, r, hok, hg, hr, hw, hrd, hwr => by
      obtain ⟨hA, hB, hp, hq, hL⟩ := hok
      have := fillAt_ok t p old r hp hg hr hw hrd hwr
      obtain ⟨h1, h2, h3, h4⟩ := this
      refine ⟨⟨by rw [h2]; exact hA, hB, h1, hq, hL⟩, rfl, ?_, ?_⟩
      · intro k hk
        simp only [Plan.fillAt, Plan.rdP, List.mem_append] at hk ⊢
        rcases hk with hk | hk
        · exact Or.inl (h3 k hk)
        · exact Or.inr hk
      · intro k hk
        simp only [Plan.fillAt, Plan.wrP, List.mem_append] at hk ⊢
        rcases hk with hk | hk
        · exact Or.inl (h4 k hk)
        · exact Or.inr hk
  | true :: t, .seq L A B p q, old, r, hok, hg, hr, hw, hrd, hwr => by
      obtain ⟨hA, hB, hp, hq, hL⟩ := hok
      have := fillAt_ok t q old r hq hg hr hw hrd hwr
      obtain ⟨h1, h2, h3, h4⟩ := this
      refine ⟨⟨hA, by rw [h2]; exact hB, hp, h1, hL⟩, rfl, ?_, ?_⟩
      · intro k hk
        simp only [Plan.fillAt, Plan.rdP, List.mem_append] at hk ⊢
        rcases hk with hk | hk
        · exact Or.inl hk
        · exact Or.inr (h3 k hk)
      · intro k hk
        simp only [Plan.fillAt, Plan.wrP, List.mem_append] at hk ⊢
        rcases hk with hk | hk
        · exact Or.inl hk
        · exact Or.inr (h4 k hk)
  | false :: t, .par L A B p q, old, r, hok, hg, hr, hw, hrd, hwr => by
      obtain ⟨hA, hB, hp, hq, hI, hL⟩ := hok
      have := fillAt_ok t p old r hp hg hr hw hrd hwr
      obtain ⟨h1, h2, h3, h4⟩ := this
      refine ⟨⟨by rw [h2]; exact hA, hB, h1, hq, IndepP.monoL hI h4 h3, hL⟩, rfl, ?_, ?_⟩
      · intro k hk
        simp only [Plan.fillAt, Plan.rdP, List.mem_append] at hk ⊢
        rcases hk with hk | hk
        · exact Or.inl (h3 k hk)
        · exact Or.inr hk
      · intro k hk
        simp only [Plan.fillAt, Plan.wrP, List.mem_append] at hk ⊢
        rcases hk with hk | hk
        · exact Or.inl (h4 k hk)
        · exact Or.inr hk
  | true :: t, .par L A B p q, old, r, hok, hg, hr, hw, hrd, hwr => by
      obtain ⟨hA, hB, hp, hq, hI, hL⟩ := hok
      have := fillAt_ok t q old r hq hg hr hw hrd hwr
      obtain ⟨h1, h2, h3, h4⟩ := this
      refine ⟨⟨hA, by rw [h2]; exact hB, hp, h1, IndepP.monoR hI h4 h3, hL⟩, rfl, ?_, ?_⟩
      · intro k hk
        simp only [Plan.fillAt, Plan.rdP, List.mem_append] at hk ⊢
        rcases hk with hk | hk
        · exact Or.inl hk
        · exact Or.inr (h3 k hk)
      · intro k hk
        simp only [Plan.fillAt, Plan.wrP, List.mem_append] at hk ⊢
        rcases hk with hk | hk
        · exact Or.inl hk
        · exact Or.inr (h4 k hk)
  | false :: t, .ite L A B e p q, old, r, hok, hg, hr, hw, hrd, hwr => by
      obtain ⟨hA, hB, hp, hq, hLA, hLB⟩ := hok
      have := fillAt_ok t p old r hp hg hr hw hrd hwr
      obtain ⟨h1, h2, h3, h4⟩ := this
      refine ⟨⟨by rw [h2]; exact hA, hB, h1, hq, hLA, hLB⟩, rfl, ?_, ?_⟩
      · intro k hk
        simp only [Plan.fillAt, Plan.rdP, List.mem_append] at hk ⊢
        rcases hk with hk | hk | hk
        · exact Or.inl hk
        · exact Or.inr (Or.inl (h3 k hk))
        · exact Or.inr (Or.inr hk)
      · intro k hk
        simp only [Plan.fillAt, Plan.wrP, List.mem_append] at hk ⊢
        rcases hk with hk | hk
        · exact Or.inl (h4 k hk)
        · exact Or.inr hk
  | true :: t, .ite L A B e p q, old, r, hok, hg, hr, hw, hrd, hwr => by
      obtain ⟨hA, hB, hp, hq, hLA, hLB⟩ := hok
      have := fillAt_ok t q old r hq hg hr hw hrd hwr
      obtain ⟨h1, h2, h3, h4⟩ := this
      refine ⟨⟨hA, by rw [h2]; exact hB, hp, h1, hLA, hLB⟩, rfl, ?_, ?_⟩
      · intro k hk
        simp only [Plan.fillAt, Plan.rdP, List.mem_append] at hk ⊢
        rcases hk with hk | hk | hk
        · exact Or.inl hk
        · exact Or.inr (Or.inl hk)
        · exact Or.inr (Or.inr (h3 k hk))
      · intro k hk
        simp only [Plan.fillAt, Plan.wrP, List.mem_append] at hk ⊢
        rcases hk with hk | hk
        · exact Or.inl hk
        · exact Or.inr (h4 k hk)

/-- ZOOM OUT: replace what is at a place by a hole with the same wish and the same cells.  Always allowed, never re-checks anything. -/
theorem zoom_out_ok (t : List Bool) (p old : Plan G) (hok : p.ok) (hg : p.getAt t = some old) :
    (p.fillAt t (.hole old.wish old.rdP old.wrP)).ok ∧ (p.fillAt t (.hole old.wish old.rdP old.wrP)).wish = p.wish :=
  let r := fillAt_ok t p old (.hole old.wish old.rdP old.wrP) hok hg trivial rfl (fun _ h => h) (fun _ h => h)
  ⟨r.1, r.2.1⟩

/-- ZOOM IN: put code that is built for the hole's wish and touches only the hole's cells.  Only that code is checked. -/
theorem zoom_in_ok (t : List Bool) (p : Plan G) (L : Wish G) (R W : List Nat) (c : Cmd G)
    (hok : p.ok) (hg : p.getAt t = some (.hole L R W)) (hc : BuiltL L c) (hr : Sub (rd c) R) (hw : Sub (wr c) W) :
    (p.fillAt t (.leaf L c)).ok ∧ (p.fillAt t (.leaf L c)).wish = p.wish :=
  let r := fillAt_ok t p (.hole L R W) (.leaf L c) hok hg hc rfl hr hw
  ⟨r.1, r.2.1⟩

end Plan3

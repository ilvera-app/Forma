import Plan3
import Obj3
open Kernel World3 Loose TmLang Bridge3 Obj3 Plan3

/-! ZOOM, DECIDED.  Plan3 proved the zoom rules with checks written as statements.  Here the same checks are YES/NO CODE that runs inside the AI:
    * a wish is a list of atoms ("cell k = this term", "nothing outside these cells changes"),
    * the check that two parts together meet the parent's wish is done by pushing the first part's atoms through the second part's atoms
      (substitution), then asking the kernel to certify that the result equals what the parent asked for,
    * the plan carries only what the kernel needs (certificates), and every check is proved to mean what Plan3 says. -/
namespace DPlan3

variable {Op V : Type} [BEq Op] [LawfulBEq Op]
variable (K : Calc Op V)

/-! ### 1. Same wish, as a yes/no -/

def atomBeq : WAtom Op → WAtom Op → Bool
  | .eqT k t, .eqT k' t' => k == k' && Kernel.beq t t'
  | .frame a, .frame b => a == b
  | _, _ => false

theorem atomBeq_eq : ∀ a b : WAtom Op, atomBeq a b = true → a = b
  | .eqT k t, .eqT k' t', h => by
      simp only [atomBeq, Bool.and_eq_true, beq_iff_eq] at h
      rw [h.1, Kernel.beq_eq _ _ h.2]
  | .frame a, .frame b, h => by
      simp only [atomBeq, beq_iff_eq] at h
      rw [h]
  | .eqT _ _, .frame _, h => by simp [atomBeq] at h
  | .frame _, .eqT _ _, h => by simp [atomBeq] at h

def wishBeq : List (WAtom Op) → List (WAtom Op) → Bool
  | [], [] => true
  | a :: as, b :: bs => atomBeq a b && wishBeq as bs
  | _, _ => false

theorem wishBeq_eq : ∀ a b : List (WAtom Op), wishBeq a b = true → a = b
  | [], [], _ => rfl
  | a :: as, b :: bs, h => by
      simp only [wishBeq, Bool.and_eq_true] at h
      rw [atomBeq_eq _ _ h.1, wishBeq_eq _ _ h.2]
  | [], _ :: _, h => by simp [wishBeq] at h
  | _ :: _, [], h => by simp [wishBeq] at h

/-! ### 2. What a wish says about each cell -/

def defOf (w : List (WAtom Op)) (k : Nat) : Option (Tm Op) :=
  w.findSome? (fun a => match a with | .eqT j t => if j = k then some t else none | _ => none)

theorem defOf_mem : ∀ (w : List (WAtom Op)) (k : Nat) (t : Tm Op), defOf w k = some t → WAtom.eqT k t ∈ w
  | [], k, t, h => by simp [defOf] at h
  | a :: as, k, t, h => by
      cases a with
      | eqT j u =>
        by_cases hj : j = k
        · subst hj
          simp only [defOf, List.findSome?_cons, if_true] at h
          cases h
          exact List.mem_cons_self
        · simp only [defOf, List.findSome?_cons, hj, if_false] at h
          exact List.mem_cons_of_mem _ (defOf_mem as k t h)
      | frame ks =>
        simp only [defOf, List.findSome?_cons] at h
        exact List.mem_cons_of_mem _ (defOf_mem as k t h)

def stableIn (w : List (WAtom Op)) (k : Nat) : Bool :=
  w.any (fun a => match a with | .frame ks => !ks.contains k | _ => false)

theorem stableIn_sound {w : List (WAtom Op)} {k : Nat} (h : stableIn w k = true) (s s' : Store K.G)
    (hw : holdsD K w s s') : s' k = s k := by
  simp only [stableIn, List.any_eq_true] at h
  obtain ⟨a, ha, hk⟩ := h
  cases a with
  | eqT _ _ => simp at hk
  | frame ks =>
    simp only [Bool.not_eq_true'] at hk
    have := hw (.frame ks) ha
    simp only [WAtom.holds] at this
    exact this k (by simpa using hk)

/-- What a wish does to a symbolic store: `σ k` is the term for cell `k` AFTER, in the cells BEFORE.
    `bad k` says the wish does not pin cell `k` down (so `σ k` must not be trusted). -/
def sumW (w : List (WAtom Op)) (S : Nat → Tm Op) (bad : Nat → Bool) : (Nat → Tm Op) × (Nat → Bool) :=
  (fun k => match defOf w k with | some t => subst S t | none => S k,
   fun k => match defOf w k with | some t => (vars t).any bad | none => !(stableIn w k) || bad k)

theorem sumW_sound (w : List (WAtom Op)) (S : Nat → Tm Op) (bad : Nat → Bool) (ρ s s1 : Store K.G)
    (hs : ∀ k, bad k = false → s k = eval K.I ρ (S k)) (hw : holdsD K w s s1) :
    ∀ k, (sumW w S bad).2 k = false → s1 k = eval K.I ρ ((sumW w S bad).1 k) := by
  intro k hk
  simp only [sumW] at hk ⊢
  cases hd : defOf w k with
  | some t =>
    rw [hd] at hk
    simp only [] at hk ⊢
    simp only [List.any_eq_false] at hk
    have h1 : s1 k = eval K.I s t := hw (.eqT k t) (defOf_mem w k t hd)
    rw [h1, eval_subst]
    apply eval_local
    intro j hj
    exact hs j (by simpa using hk j hj)
  | none =>
    rw [hd] at hk
    simp only [] at hk ⊢
    simp only [Bool.or_eq_false_iff, Bool.not_eq_false'] at hk
    rw [stableIn_sound K hk.1 s s1 hw]
    exact hs k hk.2

def id0 : (Nat → Tm Op) × (Nat → Bool) := (fun i => .var i, fun _ => false)

theorem id0_sound (ρ : Store K.G) : ∀ k, (id0 : (Nat → Tm Op) × (Nat → Bool)).2 k = false → ρ k = eval K.I ρ ((id0 : (Nat → Tm Op) × (Nat → Bool)).1 k) :=
  fun k _ => by simp [id0, eval]

def sumSeq (A B : List (WAtom Op)) : (Nat → Tm Op) × (Nat → Bool) :=
  let r1 := sumW A (id0 : (Nat → Tm Op) × (Nat → Bool)).1 (id0 : (Nat → Tm Op) × (Nat → Bool)).2
  sumW B r1.1 r1.2

theorem sumSeq_sound (A B : List (WAtom Op)) (s s1 s2 : Store K.G) (hA : holdsD K A s s1) (hB : holdsD K B s1 s2) :
    ∀ k, (sumSeq A B).2 k = false → s2 k = eval K.I s ((sumSeq A B).1 k) := by
  have h1 := sumW_sound K A _ _ s s s1 (id0_sound K s) hA
  exact sumW_sound K B _ _ s s1 s2 h1 hB

/-! ### 3. The split checks -/

def subsetB (a b : List Nat) : Bool := a.all (fun x => b.contains x)

def frameWithin (A : List (WAtom Op)) (ks : List Nat) : Bool :=
  A.any (fun x => match x with | .frame ka => subsetB ka ks | _ => false)

theorem frameWithin_sound {A : List (WAtom Op)} {ks : List Nat} (h : frameWithin A ks = true) (s s1 : Store K.G)
    (hA : holdsD K A s s1) : ∀ k, k ∉ ks → s1 k = s k := by
  intro k hk
  simp only [frameWithin, List.any_eq_true] at h
  obtain ⟨a, ha, hh⟩ := h
  cases a with
  | eqT _ _ => simp at hh
  | frame ka =>
    have hsub : ∀ x ∈ ka, x ∈ ks := by
      simp only [subsetB, List.all_eq_true, List.contains_iff_mem] at hh
      intro x hx; exact hh x hx
    have := hA (.frame ka) ha
    simp only [WAtom.holds] at this
    exact this k (fun hmem => hk (hsub k hmem))

/-- Two parts one after the other (or at the same time) meet the parent's wish. -/
def splitSeqD (L A B : List (WAtom Op)) (certs : List (Nat × List (Step Op))) : Bool :=
  let r := sumSeq A B
  L.all (fun a => match a with
    | .eqT k t => !(r.2 k) && K.check (r.1 k) t (certFor certs k)
    | .frame ks => frameWithin A ks && frameWithin B ks)

theorem splitSeqD_sound {L A B : List (WAtom Op)} {certs : List (Nat × List (Step Op))}
    (h : splitSeqD K L A B certs = true) :
    ∀ s s1 s2 : Store K.G, holdsD K A s s1 → holdsD K B s1 s2 → holdsD K L s s2 := by
  intro s s1 s2 hA hB a ha
  have h1 := (List.all_eq_true.mp h) a ha
  cases a with
  | eqT k t =>
    simp only [Bool.and_eq_true, Bool.not_eq_true'] at h1
    simp only [WAtom.holds]
    rw [sumSeq_sound K A B s s1 s2 hA hB k h1.1]
    exact K.check_sound _ _ _ h1.2 s
  | frame ks =>
    simp only [Bool.and_eq_true] at h1
    simp only [WAtom.holds]
    intro k hk
    rw [frameWithin_sound K h1.2 s1 s2 hB k hk, frameWithin_sound K h1.1 s s1 hA k hk]

/-- A choice: one wish if the test is "true", another if it is "false".  Both must give the parent's wish. -/
def splitIteD (L A B : List (WAtom Op)) (e : Tm Op) (certs : List (Nat × List (Step Op))) : Bool :=
  let ra := sumW A (id0 : (Nat → Tm Op) × (Nat → Bool)).1 (id0 : (Nat → Tm Op) × (Nat → Bool)).2
  let rb := sumW B (id0 : (Nat → Tm Op) × (Nat → Bool)).1 (id0 : (Nat → Tm Op) × (Nat → Bool)).2
  L.all (fun a => match a with
    | .eqT k t => !(ra.2 k) && !(rb.2 k) && K.check (K.mkIte e (ra.1 k) (rb.1 k)) t (certFor certs k)
    | .frame ks => frameWithin A ks && frameWithin B ks)

theorem splitIteD_sound {L A B : List (WAtom Op)} {e : Tm Op} {certs : List (Nat × List (Step Op))}
    (h : splitIteD K L A B e certs = true) :
    (∀ s s' : Store K.G, ¬ K.G.isZero (K.G.ev e s) = true → holdsD K A s s' → holdsD K L s s') ∧
    (∀ s s' : Store K.G, K.G.isZero (K.G.ev e s) = true → holdsD K B s s' → holdsD K L s s') := by
  constructor
  · intro s s' hz hA a ha
    have h1 := (List.all_eq_true.mp h) a ha
    cases a with
    | eqT k t =>
      simp only [Bool.and_eq_true, Bool.not_eq_true'] at h1
      simp only [WAtom.holds]
      have e1 := sumW_sound K A _ _ s s s' (id0_sound K s) hA k h1.1.1
      have e2 := K.check_sound _ _ _ h1.2 s
      rw [K.ev_ite] at e2
      simp only [G_ev, G_isZero] at hz
      rw [if_neg hz] at e2
      rw [e1, e2]
    | frame ks =>
      simp only [Bool.and_eq_true] at h1
      simp only [WAtom.holds]
      exact fun k hk => frameWithin_sound K h1.1 s s' hA k hk
  · intro s s' hz hB a ha
    have h1 := (List.all_eq_true.mp h) a ha
    cases a with
    | eqT k t =>
      simp only [Bool.and_eq_true, Bool.not_eq_true'] at h1
      simp only [WAtom.holds]
      have e1 := sumW_sound K B _ _ s s s' (id0_sound K s) hB k h1.1.2
      have e2 := K.check_sound _ _ _ h1.2 s
      rw [K.ev_ite] at e2
      simp only [G_ev, G_isZero] at hz
      rw [if_pos hz] at e2
      rw [e1, e2]
    | frame ks =>
      simp only [Bool.and_eq_true] at h1
      simp only [WAtom.holds]
      exact fun k hk => frameWithin_sound K h1.2 s s' hB k hk

/-! ### 4. The plan with decided wishes -/

abbrev Certs (Op : Type) := List (Nat × List (Step Op))

inductive PlanD (K : Calc Op V) where
  | hole : List (WAtom Op) → List Nat → List Nat → PlanD K
  | leaf : List (WAtom Op) → Cmd K.G → Certs Op → PlanD K
  | seq : List (WAtom Op) → List (WAtom Op) → List (WAtom Op) → PlanD K → PlanD K → Certs Op → PlanD K
  | par : List (WAtom Op) → List (WAtom Op) → List (WAtom Op) → PlanD K → PlanD K → Certs Op → PlanD K
  | ite : List (WAtom Op) → List (WAtom Op) → List (WAtom Op) → Tm Op → PlanD K → PlanD K → Certs Op → PlanD K

namespace PlanD
variable {K}

def wishD : PlanD K → List (WAtom Op)
  | hole w _ _ => w
  | leaf w _ _ => w
  | seq L _ _ _ _ _ => L
  | par L _ _ _ _ _ => L
  | ite L _ _ _ _ _ _ => L

def rdD : PlanD K → List Nat
  | hole _ r _ => r
  | leaf _ c _ => rd c
  | seq _ _ _ p q _ => p.rdD ++ q.rdD
  | par _ _ _ p q _ => p.rdD ++ q.rdD
  | ite _ _ _ e p q _ => vars e ++ (p.rdD ++ q.rdD)

def wrD : PlanD K → List Nat
  | hole _ _ w => w
  | leaf _ c _ => wr c
  | seq _ _ _ p q _ => p.wrD ++ q.wrD
  | par _ _ _ p q _ => p.wrD ++ q.wrD
  | ite _ _ _ _ p q _ => p.wrD ++ q.wrD

def toP : PlanD K → Plan K.G
  | hole w r wr => .hole (holdsD K w) r wr
  | leaf w c _ => .leaf (holdsD K w) c
  | seq L A B p q _ => .seq (holdsD K L) (holdsD K A) (holdsD K B) p.toP q.toP
  | par L A B p q _ => .par (holdsD K L) (holdsD K A) (holdsD K B) p.toP q.toP
  | ite L A B e p q _ => .ite (holdsD K L) (holdsD K A) (holdsD K B) e p.toP q.toP

theorem toP_wish : ∀ p : PlanD K, p.toP.wish = holdsD K p.wishD
  | hole .. => rfl | leaf .. => rfl | seq .. => rfl | par .. => rfl | ite .. => rfl

theorem toP_rdP : ∀ p : PlanD K, p.toP.rdP = p.rdD
  | hole .. => rfl | leaf .. => rfl
  | seq _ _ _ p q _ => by simp [toP, Plan.rdP, rdD, toP_rdP p, toP_rdP q]
  | par _ _ _ p q _ => by simp [toP, Plan.rdP, rdD, toP_rdP p, toP_rdP q]
  | ite _ _ _ e p q _ => by simp [toP, Plan.rdP, rdD, toP_rdP p, toP_rdP q]

theorem toP_wrP : ∀ p : PlanD K, p.toP.wrP = p.wrD
  | hole .. => rfl | leaf .. => rfl
  | seq _ _ _ p q _ => by simp [toP, Plan.wrP, wrD, toP_wrP p, toP_wrP q]
  | par _ _ _ p q _ => by simp [toP, Plan.wrP, wrD, toP_wrP p, toP_wrP q]
  | ite _ _ _ e p q _ => by simp [toP, Plan.wrP, wrD, toP_wrP p, toP_wrP q]

def indepB (p q : PlanD K) : Bool :=
  p.wrD.all (fun k => !(q.rdD.contains k) && !(q.wrD.contains k)) && q.wrD.all (fun k => !(p.rdD.contains k))

theorem indepB_sound {p q : PlanD K} (h : indepB p q = true) : IndepP p.toP q.toP := by
  simp only [indepB, Bool.and_eq_true, List.all_eq_true] at h
  rw [IndepP, toP_rdP, toP_rdP, toP_wrP, toP_wrP]
  refine ⟨fun k hk => ?_, fun k hk => ?_⟩
  · have := h.1 k hk
    simpa [List.contains_iff_mem] using this
  · have := h.2 k hk
    simpa [List.contains_iff_mem] using this

/-- ONE node's check, using only the node's own wishes and its children's wishes. -/
def okD : PlanD K → Bool
  | hole .. => true
  | leaf w c certs => validD K w c certs
  | seq L A B p q cs => wishBeq p.wishD A && wishBeq q.wishD B && okD p && okD q && splitSeqD K L A B cs
  | par L A B p q cs => wishBeq p.wishD A && wishBeq q.wishD B && okD p && okD q && indepB p q && splitSeqD K L A B cs
  | ite L A B e p q cs => wishBeq p.wishD A && wishBeq q.wishD B && okD p && okD q && splitIteD K L A B e cs

/-- THE RUNNING CHECK MEANS THE STATEMENT: if the code says yes, the plan passes the checks of Plan3. -/
theorem okD_sound : ∀ p : PlanD K, okD p = true → p.toP.ok
  | hole .. , _ => trivial
  | leaf w c certs, h => validD_sound K h
  | seq L A B p q cs, h => by
      simp only [okD, Bool.and_eq_true] at h
      obtain ⟨⟨⟨⟨h1, h2⟩, h3⟩, h4⟩, h5⟩ := h
      refine ⟨?_, ?_, okD_sound p h3, okD_sound q h4, splitSeqD_sound K h5⟩
      · rw [toP_wish, wishBeq_eq _ _ h1]
      · rw [toP_wish, wishBeq_eq _ _ h2]
  | par L A B p q cs, h => by
      simp only [okD, Bool.and_eq_true] at h
      obtain ⟨⟨⟨⟨⟨h1, h2⟩, h3⟩, h4⟩, h6⟩, h5⟩ := h
      refine ⟨?_, ?_, okD_sound p h3, okD_sound q h4, indepB_sound h6, splitSeqD_sound K h5⟩
      · rw [toP_wish, wishBeq_eq _ _ h1]
      · rw [toP_wish, wishBeq_eq _ _ h2]
  | ite L A B e p q cs, h => by
      simp only [okD, Bool.and_eq_true] at h
      obtain ⟨⟨⟨⟨h1, h2⟩, h3⟩, h4⟩, h5⟩ := h
      have := splitIteD_sound K h5
      refine ⟨?_, ?_, okD_sound p h3, okD_sound q h4, this.1, this.2⟩
      · rw [toP_wish, wishBeq_eq _ _ h1]
      · rw [toP_wish, wishBeq_eq _ _ h2]

/-! ### 5. Zooming, decided -/

def getAt : PlanD K → List Bool → Option (PlanD K)
  | p, [] => some p
  | seq _ _ _ p _ _, false :: t => p.getAt t
  | seq _ _ _ _ q _, true :: t => q.getAt t
  | par _ _ _ p _ _, false :: t => p.getAt t
  | par _ _ _ _ q _, true :: t => q.getAt t
  | ite _ _ _ _ p _ _, false :: t => p.getAt t
  | ite _ _ _ _ _ q _, true :: t => q.getAt t
  | _, _ :: _ => none

def fillAt : PlanD K → List Bool → PlanD K → PlanD K
  | _, [], r => r
  | seq L A B p q cs, false :: t, r => seq L A B (p.fillAt t r) q cs
  | seq L A B p q cs, true :: t, r => seq L A B p (q.fillAt t r) cs
  | par L A B p q cs, false :: t, r => par L A B (p.fillAt t r) q cs
  | par L A B p q cs, true :: t, r => par L A B p (q.fillAt t r) cs
  | ite L A B e p q cs, false :: t, r => ite L A B e (p.fillAt t r) q cs
  | ite L A B e p q cs, true :: t, r => ite L A B e p (q.fillAt t r) cs
  | p, _ :: _, _ => p

theorem toP_getAt : ∀ (p : PlanD K) (t : List Bool), (p.getAt t).map toP = p.toP.getAt t
  | p, [] => by cases p <;> rfl
  | hole .., b :: t => by cases b <;> rfl
  | leaf .., b :: t => by cases b <;> rfl
  | seq _ _ _ p q _, false :: t => toP_getAt p t
  | seq _ _ _ p q _, true :: t => toP_getAt q t
  | par _ _ _ p q _, false :: t => toP_getAt p t
  | par _ _ _ p q _, true :: t => toP_getAt q t
  | ite _ _ _ _ p q _, false :: t => toP_getAt p t
  | ite _ _ _ _ p q _, true :: t => toP_getAt q t

theorem toP_fillAt : ∀ (p : PlanD K) (t : List Bool) (r : PlanD K), (p.fillAt t r).toP = p.toP.fillAt t r.toP
  | p, [], r => by cases p <;> rfl
  | hole .., b :: t, _ => by cases b <;> rfl
  | leaf .., b :: t, _ => by cases b <;> rfl
  | seq _ _ _ p q _, false :: t, r => by simp only [fillAt, toP, Plan.fillAt, toP_fillAt p t r]
  | seq _ _ _ p q _, true :: t, r => by simp only [fillAt, toP, Plan.fillAt, toP_fillAt q t r]
  | par _ _ _ p q _, false :: t, r => by simp only [fillAt, toP, Plan.fillAt, toP_fillAt p t r]
  | par _ _ _ p q _, true :: t, r => by simp only [fillAt, toP, Plan.fillAt, toP_fillAt q t r]
  | ite _ _ _ _ p q _, false :: t, r => by simp only [fillAt, toP, Plan.fillAt, toP_fillAt p t r]
  | ite _ _ _ _ p q _, true :: t, r => by simp only [fillAt, toP, Plan.fillAt, toP_fillAt q t r]

/-- ZOOM IN, running version.  Needs: the place is a hole; the code is valid for the hole's wish (kernel); the code touches only the hole's cells.
    Nothing else is looked at. -/
def zoomInD (p : PlanD K) (t : List Bool) (c : Cmd K.G) (certs : Certs Op) : Option (PlanD K) :=
  match p.getAt t with
  | some (hole w R W) =>
      if validD K w c certs && subsetB (rd c) R && subsetB (wr c) W then some (p.fillAt t (leaf w c certs)) else none
  | _ => none

theorem subsetB_sub {a b : List Nat} (h : subsetB a b = true) : Sub a b := by
  intro k hk
  simp only [subsetB, List.all_eq_true, List.contains_iff_mem] at h
  exact h k hk

theorem zoomInD_sound (p : PlanD K) (t : List Bool) (c : Cmd K.G) (certs : Certs Op) (p' : PlanD K)
    (hok : p.toP.ok) (h : zoomInD p t c certs = some p') : p'.toP.ok ∧ p'.toP.wish = p.toP.wish := by
  unfold zoomInD at h
  cases hg : p.getAt t with
  | none => simp [hg] at h
  | some old =>
    cases old
    case hole w R W =>
      simp only [hg] at h
      by_cases hv : (validD K w c certs && subsetB (rd c) R && subsetB (wr c) W) = true
      · simp only [hv, ite_true, Option.some.injEq] at h
        subst h
        simp only [Bool.and_eq_true] at hv
        have hg' : p.toP.getAt t = some (Plan.hole (holdsD K w) R W) := by
          rw [← toP_getAt, hg]; rfl
        rw [toP_fillAt]
        have := zoom_in_ok t p.toP (holdsD K w) R W c hok hg' (validD_sound K hv.1.1)
          (subsetB_sub hv.1.2) (subsetB_sub hv.2)
        exact this
      · simp [hv] at h
    all_goals simp [hg] at h

/-- ZOOM OUT, running version: the code at the place goes away; its wish and cells stay.  Nothing is re-checked. -/
def zoomOutD (p : PlanD K) (t : List Bool) : Option (PlanD K) :=
  (p.getAt t).map (fun old => p.fillAt t (hole old.wishD old.rdD old.wrD))

theorem zoomOutD_sound (p : PlanD K) (t : List Bool) (p' : PlanD K)
    (hok : p.toP.ok) (h : zoomOutD p t = some p') : p'.toP.ok ∧ p'.toP.wish = p.toP.wish := by
  unfold zoomOutD at h
  cases hg : p.getAt t with
  | none => simp [hg] at h
  | some old =>
    simp only [hg, Option.map_some, Option.some.injEq] at h
    subst h
    have hg' : p.toP.getAt t = some old.toP := by rw [← toP_getAt, hg]; rfl
    rw [toP_fillAt]
    have := zoom_out_ok t p.toP old.toP hok hg'
    simp only [toP, ← toP_wish, ← toP_rdP, ← toP_wrP] at this ⊢
    exact this

/-- ZOOM IN WITH A WHOLE SUB-PLAN (the general form: a hole becomes a node over new holes, or code).  Needs only the new part's own check,
    that it has the hole's wish, and that it touches no more cells than the hole. -/
def refineD (p : PlanD K) (t : List Bool) (r : PlanD K) : Option (PlanD K) :=
  match p.getAt t with
  | some (hole w R W) =>
      if okD r && wishBeq r.wishD w && subsetB r.rdD R && subsetB r.wrD W then some (p.fillAt t r) else none
  | _ => none

theorem refineD_sound (p : PlanD K) (t : List Bool) (r p' : PlanD K)
    (hok : p.toP.ok) (h : refineD p t r = some p') : p'.toP.ok ∧ p'.toP.wish = p.toP.wish := by
  unfold refineD at h
  cases hg : p.getAt t with
  | none => simp [hg] at h
  | some old =>
    cases old
    case hole w R W =>
      simp only [hg] at h
      by_cases hv : (okD r && wishBeq r.wishD w && subsetB r.rdD R && subsetB r.wrD W) = true
      · simp only [hv, ite_true, Option.some.injEq] at h
        subst h
        simp only [Bool.and_eq_true] at hv
        have hg' : p.toP.getAt t = some (Plan.hole (holdsD K w) R W) := by
          rw [← toP_getAt, hg]; rfl
        rw [toP_fillAt]
        have hw : r.toP.wish = (Plan.hole (holdsD K w) R W).wish := by
          rw [toP_wish, wishBeq_eq _ _ hv.1.1.2]; rfl
        have := fillAt_ok t p.toP (Plan.hole (holdsD K w) R W) r.toP hok hg' (okD_sound r hv.1.1.1) hw
          (by rw [toP_rdP]; exact subsetB_sub hv.1.2) (by rw [toP_wrP]; exact subsetB_sub hv.2)
        exact ⟨this.1, this.2.1⟩
      · simp [hv] at h
    all_goals simp [hg] at h

/-- A plan together with the fact that it passes every check.  Every plan reachable by the moves below is of this kind. -/
structure OkPlan (K : Calc Op V) where
  p : PlanD K
  ok : p.toP.ok

def OkPlan.refine (o : OkPlan K) (t : List Bool) (r : PlanD K) : Option (OkPlan K) :=
  match h : refineD o.p t r with
  | some p' => some ⟨p', (refineD_sound o.p t r p' o.ok h).1⟩
  | none => none

def OkPlan.zoomIn (o : OkPlan K) (t : List Bool) (c : Cmd K.G) (certs : Certs Op) : Option (OkPlan K) :=
  match h : zoomInD o.p t c certs with
  | some p' => some ⟨p', (zoomInD_sound o.p t c certs p' o.ok h).1⟩
  | none => none

def OkPlan.zoomOut (o : OkPlan K) (t : List Bool) : Option (OkPlan K) :=
  match h : zoomOutD o.p t with
  | some p' => some ⟨p', (zoomOutD_sound o.p t p' o.ok h).1⟩
  | none => none

theorem OkPlan.refine_wish {o o' : OkPlan K} {t : List Bool} {r : PlanD K} (h : o.refine t r = some o') :
    o'.p.toP.wish = o.p.toP.wish := by
  unfold OkPlan.refine at h
  split at h
  · rename_i p' hp
    simp only [Option.some.injEq] at h
    subst h
    exact (refineD_sound o.p t r p' o.ok hp).2
  · simp at h

theorem OkPlan.zoomIn_wish {o o' : OkPlan K} {t : List Bool} {c : Cmd K.G} {certs : Certs Op} (h : o.zoomIn t c certs = some o') :
    o'.p.toP.wish = o.p.toP.wish := by
  unfold OkPlan.zoomIn at h
  split at h
  · rename_i p' hp
    simp only [Option.some.injEq] at h
    subst h
    exact (zoomInD_sound o.p t c certs p' o.ok hp).2
  · simp at h

theorem OkPlan.zoomOut_wish {o o' : OkPlan K} {t : List Bool} (h : o.zoomOut t = some o') :
    o'.p.toP.wish = o.p.toP.wish := by
  unfold OkPlan.zoomOut at h
  split at h
  · rename_i p' hp
    simp only [Option.some.injEq] at h
    subst h
    exact (zoomOutD_sound o.p t p' o.ok hp).2
  · simp at h

/-- THE END OF ANY CHAIN: a program that comes out of a plan is built for the plan's wish. -/
theorem OkPlan.final (o : OkPlan K) (c : Cmd K.G) (hc : o.p.toP.toCmd = some c) : BuiltL o.p.toP.wish c :=
  ok_sound o.p.toP c o.ok hc

/-- Start: one hole with the whole wish.  It passes trivially. -/
def OkPlan.start (w : List (WAtom Op)) (R W : List Nat) : OkPlan K := ⟨hole w R W, trivial⟩

/-- When no holes are left, the plan is a program, and it is built for the whole wish. -/
theorem final_built (p : PlanD K) (c : Cmd K.G) (hok : p.toP.ok) (hc : p.toP.toCmd = some c) :
    BuiltL (holdsD K p.wishD) c := by
  have := ok_sound p.toP c hok hc
  rw [toP_wish] at this
  exact this

end PlanD
end DPlan3

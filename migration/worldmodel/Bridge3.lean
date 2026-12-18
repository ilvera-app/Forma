import Kernel
import TmLang
import Loose3
open Kernel World3 Loose TmLang

/-! THE BRIDGE, generic.  A language for the program layer is a TERM THEORY of the kernel plus three small facts
    (constants, conditional, which values are "false").  A program's expressions ARE kernel terms; a cell is a variable.
    A command is run "symbolically": every cell becomes a term over the starting cells.  Two commands are the same
    when the kernel can derive equal terms for every cell they write.  Then a program built by legal splits can be
    replaced by the other one, and the result is still built by legal splits (race-free, meets the wish). -/
namespace Bridge3

variable {Op V : Type} [BEq Op] [LawfulBEq Op]

structure Calc (Op V : Type) where
  I : Op → List V → V
  isZero : V → Bool
  R : Array (Rule ({ I := I, Good := fun _ => True } : Theory Op V))
  mkIte : Tm Op → Tm Op → Tm Op → Tm Op
  const : V → Tm Op
  ev_ite : ∀ ρ c a b, eval I ρ (mkIte c a b) = if isZero (eval I ρ c) = true then eval I ρ b else eval I ρ a
  ev_const : ∀ ρ v, eval I ρ (const v) = v

variable (K : Calc Op V)

@[reducible] def Calc.G : Lang := TmLang.lang K.I K.isZero
def Calc.th : Theory Op V := { I := K.I, Good := fun _ => True }
def Calc.check (t1 t2 : Tm Op) (sts : List (Step Op)) : Bool := checkEq K.th K.R t1 t2 sts

theorem Calc.check_sound (t1 t2 : Tm Op) (sts : List (Step Op)) (h : K.check t1 t2 sts = true) :
    ∀ ρ, eval K.I ρ t1 = eval K.I ρ t2 :=
  fun ρ => checkEq_sound K.th K.R t1 t2 sts h ρ trivial

@[simp] theorem G_ev (e : Tm Op) (s : Nat → V) : K.G.ev e s = eval K.I s e := rfl
@[simp] theorem G_isZero (v : V) : K.G.isZero v = K.isZero v := rfl

def updT (σ : Nat → Tm Op) (c : Nat) (t : Tm Op) : Nat → Tm Op := fun k => if k = c then t else σ k

/-- Run a command on symbolic cells: the new symbolic cells. -/
def sym : Cmd K.G → (Nat → Tm Op) → (Nat → Tm Op)
  | .skip, σ => σ
  | .assign c e, σ => updT σ c (subst σ e)
  | .store c v, σ => updT σ c (K.const v)
  | .seq p q, σ => sym q (sym p σ)
  | .par p q, σ => sym q (sym p σ)
  | .ite e p q, σ => fun k => K.mkIte (subst σ e) (sym p σ k) (sym q σ k)

/-- The symbolic run means what the real run means. -/
theorem sym_sound (ρ : Nat → V) : ∀ (p : Cmd K.G) (σ : Nat → Tm Op) (k : Nat),
    eval K.I ρ (sym K p σ k) = den p (fun i => eval K.I ρ (σ i)) k
  | .skip, σ, k => rfl
  | .assign c e, σ, k => by
      by_cases hk : k = c
      · simp [sym, den, updT, upd, hk, eval_subst]
      · simp [sym, den, updT, upd, hk]
  | .store c v, σ, k => by
      by_cases hk : k = c
      · simp [sym, den, updT, upd, hk, K.ev_const]
      · simp [sym, den, updT, upd, hk]
  | .seq p q, σ, k => by
      have h : (fun i => eval K.I ρ (sym K p σ i)) = den p (fun i => eval K.I ρ (σ i)) :=
        funext (fun i => sym_sound ρ p σ i)
      simp only [sym, den]
      rw [sym_sound ρ q (sym K p σ) k, h]
  | .par p q, σ, k => by
      have h : (fun i => eval K.I ρ (sym K p σ i)) = den p (fun i => eval K.I ρ (σ i)) :=
        funext (fun i => sym_sound ρ p σ i)
      simp only [sym, den]
      rw [sym_sound ρ q (sym K p σ) k, h]
  | .ite e p q, σ, k => by
      simp only [sym, K.ev_ite, eval_subst, sym_sound ρ p σ k, sym_sound ρ q σ k, den, G_ev, G_isZero]
      by_cases hc : K.isZero (eval K.I (fun i => eval K.I ρ (σ i)) e) = true <;> simp [hc]

def init : Nat → Tm Op := fun i => .var i

theorem eval_init (s : Nat → V) : (fun i => eval K.I s (init i)) = s := by
  funext i; simp [init, eval]

def certFor (certs : List (Nat × List (Step Op))) (k : Nat) : List (Step Op) :=
  (certs.lookup k).getD []

/-- THE KERNEL ON COMMANDS: for every cell either command writes, the kernel must accept the proposed derivation. -/
def checkMove (p q : Cmd K.G) (certs : List (Nat × List (Step Op))) : Bool :=
  (wr p ++ wr q).all (fun k => K.check (sym K p init k) (sym K q init k) (certFor certs k))

theorem checkMove_sound {p q : Cmd K.G} {certs : List (Nat × List (Step Op))}
    (h : checkMove K p q certs = true) : ∀ s, den p s = den q s := by
  intro s
  funext k
  by_cases hk : k ∈ wr p ++ wr q
  · have hc := (List.all_eq_true.mp h) k hk
    have := K.check_sound _ _ _ hc s
    rw [sym_sound K s p init k, sym_sound K s q init k, eval_init] at this
    exact this
  · have h1 : k ∉ wr p := fun hh => hk (List.mem_append_left _ hh)
    have h2 : k ∉ wr q := fun hh => hk (List.mem_append_right _ hh)
    rw [frame p s k h1, frame q s k h2]

/-! The race check, as a yes/no function that runs -/

def indepB (p q : Cmd K.G) : Bool :=
  (wr p).all (fun k => !(rd q).contains k && !(wr q).contains k) && (wr q).all (fun k => !(rd p).contains k)

theorem indepB_sound {p q : Cmd K.G} (h : indepB K p q = true) : Indep p q := by
  simp only [indepB, Bool.and_eq_true, List.all_eq_true, Bool.not_eq_true'] at h
  obtain ⟨h1, h2⟩ := h
  have nm : ∀ (l : List Nat) (k : Nat), l.contains k = false → k ∉ l := by
    intro l k hl hm
    have : l.contains k = true := List.contains_iff_mem.mpr hm
    rw [hl] at this
    exact Bool.false_ne_true this
  refine ⟨fun k hk => ?_, fun k hk => ?_⟩
  · obtain ⟨a, b⟩ := h1 k hk
    exact ⟨nm _ _ a, nm _ _ b⟩
  · exact nm _ _ (h2 k hk)

def raceFreeB : Cmd K.G → Bool
  | .skip => true
  | .assign _ _ => true
  | .store _ _ => true
  | .seq p q => raceFreeB p && raceFreeB q
  | .par p q => raceFreeB p && raceFreeB q && indepB K p q
  | .ite _ p q => raceFreeB p && raceFreeB q

theorem raceFreeB_sound : ∀ p : Cmd K.G, raceFreeB K p = true → RaceFree p
  | .skip, _ => trivial
  | .assign _ _, _ => trivial
  | .store _ _, _ => trivial
  | .seq p q, h => by
      simp only [raceFreeB, Bool.and_eq_true] at h
      exact ⟨raceFreeB_sound p h.1, raceFreeB_sound q h.2⟩
  | .par p q, h => by
      simp only [raceFreeB, Bool.and_eq_true] at h
      exact ⟨raceFreeB_sound p h.1.1, raceFreeB_sound q h.1.2, indepB_sound K h.2⟩
  | .ite _ p q, h => by
      simp only [raceFreeB, Bool.and_eq_true] at h
      exact ⟨raceFreeB_sound p h.1, raceFreeB_sound q h.2⟩

/-- A MOVE: replace the program `p` by `q`.  Legal when `q` is race-free and the kernel proves `q` does what `p` does. -/
def moveOK (p q : Cmd K.G) (certs : List (Nat × List (Step Op))) : Bool :=
  raceFreeB K q && checkMove K p q certs

/-- THE PAYOFF: a legal move keeps a program built by legal splits built by legal splits, for the SAME wish. -/
theorem move_sound {L : Wish K.G} {p q : Cmd K.G} {certs : List (Nat × List (Step Op))}
    (hb : BuiltL L p) (h : moveOK K p q certs = true) : BuiltL L q := by
  simp only [moveOK, Bool.and_eq_true] at h
  obtain ⟨h1, h2⟩ := h
  have hden := checkMove_sound K h2
  rw [builtL_iff] at hb ⊢
  refine ⟨raceFreeB_sound K q h1, fun s => ?_⟩
  rw [← hden s]
  exact hb.2 s

/-! ## Moves that keep the shape of the program: checked part by part (linear time, no blow-up) -/

def moveRec : Cmd K.G → Cmd K.G → List (List (Step Op)) → Option (List (List (Step Op)))
  | .skip, .skip, cs => some cs
  | .assign c e, .assign c' e', cs =>
      match cs with
      | [] => none
      | ct :: rest => if c == c' && K.check e e' ct then some rest else none
  | .store c v, .store c' v', cs => if c == c' && beq (K.const v) (K.const v') then some cs else none
  | .seq p1 p2, .seq q1 q2, cs => (moveRec p1 q1 cs).bind (moveRec p2 q2)
  | .par p1 p2, .par q1 q2, cs => (moveRec p1 q1 cs).bind (moveRec p2 q2)
  | .ite e p1 p2, .ite e' q1 q2, cs =>
      match cs with
      | [] => none
      | ct :: rest =>
        if K.check e e' ct then (moveRec p1 q1 rest).bind (moveRec p2 q2) else none
  | _, _, _ => none

theorem ev_eq_of_check {e e' : Tm Op} {ct : List (Step Op)} (h : K.check e e' ct = true) (s : Nat → V) :
    eval K.I s e = eval K.I s e' :=
  K.check_sound _ _ _ h s

theorem moveRec_sound : ∀ (p q : Cmd K.G) (cs rest : List (List (Step Op))), moveRec K p q cs = some rest →
    ∀ s, den p s = den q s
  | .skip, .skip, _, _, _, _ => rfl
  | .skip, .assign _ _, _, _, h, _ => by simp [moveRec] at h
  | .skip, .store _ _, _, _, h, _ => by simp [moveRec] at h
  | .skip, .seq _ _, _, _, h, _ => by simp [moveRec] at h
  | .skip, .par _ _, _, _, h, _ => by simp [moveRec] at h
  | .skip, .ite _ _ _, _, _, h, _ => by simp [moveRec] at h
  | .assign c e, .assign c' e', cs, rest, h, s => by
      cases cs with
      | nil => simp [moveRec] at h
      | cons ct rs =>
        simp only [moveRec] at h
        by_cases hc : (c == c' && K.check e e' ct) = true
        · rw [Bool.and_eq_true, beq_iff_eq] at hc
          obtain ⟨h1, h2⟩ := hc
          subst h1
          simp only [den]
          rw [ev_eq_of_check K h2 s]
        · simp [hc] at h
  | .assign _ _, .skip, _, _, h, _ => by simp [moveRec] at h
  | .assign _ _, .store _ _, _, _, h, _ => by simp [moveRec] at h
  | .assign _ _, .seq _ _, _, _, h, _ => by simp [moveRec] at h
  | .assign _ _, .par _ _, _, _, h, _ => by simp [moveRec] at h
  | .assign _ _, .ite _ _ _, _, _, h, _ => by simp [moveRec] at h
  | .store c v, .store c' v', cs, rest, h, s => by
      simp only [moveRec] at h
      by_cases hc : (c == c' && beq (K.const v) (K.const v')) = true
      · rw [Bool.and_eq_true, beq_iff_eq] at hc
        obtain ⟨h1, h2⟩ := hc
        subst h1
        have h3 := beq_eq _ _ h2
        have h4 : v = v' := by
          have := congrArg (eval K.I (fun _ => v)) h3
          rw [K.ev_const, K.ev_const] at this
          exact this
        subst h4
        rfl
      · simp [hc] at h
  | .store _ _, .skip, _, _, h, _ => by simp [moveRec] at h
  | .store _ _, .assign _ _, _, _, h, _ => by simp [moveRec] at h
  | .store _ _, .seq _ _, _, _, h, _ => by simp [moveRec] at h
  | .store _ _, .par _ _, _, _, h, _ => by simp [moveRec] at h
  | .store _ _, .ite _ _ _, _, _, h, _ => by simp [moveRec] at h
  | .seq p1 p2, .seq q1 q2, cs, rest, h, s => by
      simp only [moveRec] at h
      cases h1 : moveRec K p1 q1 cs with
      | none => simp [h1] at h
      | some mid =>
        simp only [h1, Option.bind_some] at h
        simp only [den]
        rw [moveRec_sound p1 q1 cs mid h1 s, moveRec_sound p2 q2 mid rest h _]
  | .seq _ _, .skip, _, _, h, _ => by simp [moveRec] at h
  | .seq _ _, .assign _ _, _, _, h, _ => by simp [moveRec] at h
  | .seq _ _, .store _ _, _, _, h, _ => by simp [moveRec] at h
  | .seq _ _, .par _ _, _, _, h, _ => by simp [moveRec] at h
  | .seq _ _, .ite _ _ _, _, _, h, _ => by simp [moveRec] at h
  | .par p1 p2, .par q1 q2, cs, rest, h, s => by
      simp only [moveRec] at h
      cases h1 : moveRec K p1 q1 cs with
      | none => simp [h1] at h
      | some mid =>
        simp only [h1, Option.bind_some] at h
        simp only [den]
        rw [moveRec_sound p1 q1 cs mid h1 s, moveRec_sound p2 q2 mid rest h _]
  | .par _ _, .skip, _, _, h, _ => by simp [moveRec] at h
  | .par _ _, .assign _ _, _, _, h, _ => by simp [moveRec] at h
  | .par _ _, .store _ _, _, _, h, _ => by simp [moveRec] at h
  | .par _ _, .seq _ _, _, _, h, _ => by simp [moveRec] at h
  | .par _ _, .ite _ _ _, _, _, h, _ => by simp [moveRec] at h
  | .ite e p1 p2, .ite e' q1 q2, cs, rest, h, s => by
      cases cs with
      | nil => simp [moveRec] at h
      | cons ct rs =>
        simp only [moveRec] at h
        by_cases hc : K.check e e' ct = true
        · simp only [hc, ↓reduceIte] at h
          cases h1 : moveRec K p1 q1 rs with
          | none => simp [h1] at h
          | some mid =>
            simp only [h1, Option.bind_some] at h
            simp only [den]
            have he := ev_eq_of_check K hc s
            simp only [he, moveRec_sound p1 q1 rs mid h1 s, moveRec_sound p2 q2 mid rest h s]
        · simp [hc] at h
  | .ite _ _ _, .skip, _, _, h, _ => by simp [moveRec] at h
  | .ite _ _ _, .assign _ _, _, _, h, _ => by simp [moveRec] at h
  | .ite _ _ _, .store _ _, _, _, h, _ => by simp [moveRec] at h
  | .ite _ _ _, .seq _ _, _, _, h, _ => by simp [moveRec] at h
  | .ite _ _ _, .par _ _, _, _, h, _ => by simp [moveRec] at h


/-- The cheap move: same shape, parts checked one by one. -/
def moveOK2 (p q : Cmd K.G) (cs : List (List (Step Op))) : Bool :=
  raceFreeB K q && (moveRec K p q cs).isSome

theorem move2_sound {L : Wish K.G} {p q : Cmd K.G} {cs : List (List (Step Op))}
    (hb : BuiltL L p) (h : moveOK2 K p q cs = true) : BuiltL L q := by
  simp only [moveOK2, Bool.and_eq_true] at h
  obtain ⟨h1, h2⟩ := h
  obtain ⟨rest, hr⟩ := Option.isSome_iff_exists.mp h2
  have hden := moveRec_sound K p q cs rest hr
  rw [builtL_iff] at hb ⊢
  refine ⟨raceFreeB_sound K q h1, fun s => ?_⟩
  rw [← hden s]
  exact hb.2 s

end Bridge3

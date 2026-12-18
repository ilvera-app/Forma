import WorldModel2
import Loose
import M8
open Kernel World2 Loose M8

/-! THE BRIDGE: the generic kernel decides moves on the REAL command language of World2/Loose.
    A command is run "symbolically": every cell becomes a term over the starting cells.  Two commands are the same
    when the kernel can derive equal terms for every cell they write.  Then a program built by legal splits can be
    replaced by the other one, and the result is still built by legal splits (still race-free, still meets the wish). -/
namespace Bridge

def ex2tm (σ : Nat → T) : Ex → T
  | .cell k => σ k
  | .lit n => tlit n
  | .add a b => tadd (ex2tm σ a) (ex2tm σ b)
  | .mul a b => tmul (ex2tm σ a) (ex2tm σ b)
  | .lt a b => tlt (ex2tm σ a) (ex2tm σ b)

theorem ev_ex2tm (ρ : Nat → Nat) (σ : Nat → T) :
    ∀ e : Ex, eval I ρ (ex2tm σ e) = ev e (fun i => eval I ρ (σ i))
  | .cell k => rfl
  | .lit n => by simp [ex2tm, ev, ev_lit]
  | .add a b => by simp only [ex2tm, ev, ev_add, ev_ex2tm ρ σ a, ev_ex2tm ρ σ b]
  | .mul a b => by simp only [ex2tm, ev, ev_mul, ev_ex2tm ρ σ a, ev_ex2tm ρ σ b]
  | .lt a b => by simp only [ex2tm, ev, ev_lt, ev_ex2tm ρ σ a, ev_ex2tm ρ σ b]

def updT (σ : Nat → T) (c : Nat) (t : T) : Nat → T := fun k => if k = c then t else σ k

/-- Run a command on symbolic cells: the new symbolic cells. -/
def sym : Cmd → (Nat → T) → (Nat → T)
  | .skip, σ => σ
  | .assign c e, σ => updT σ c (ex2tm σ e)
  | .store c v, σ => updT σ c (traw v)
  | .seq p q, σ => sym q (sym p σ)
  | .par p q, σ => sym q (sym p σ)
  | .ite e p q, σ => fun k => tite (ex2tm σ e) (sym p σ k) (sym q σ k)

/-- The symbolic run means what the real run means. -/
theorem sym_sound (ρ : Nat → Nat) : ∀ (p : Cmd) (σ : Nat → T) (k : Nat),
    eval I ρ (sym p σ k) = den p (fun i => eval I ρ (σ i)) k
  | .skip, σ, k => rfl
  | .assign c e, σ, k => by
      by_cases hk : k = c
      · simp [sym, den, updT, upd, hk, ev_ex2tm]
      · simp [sym, den, updT, upd, hk]
  | .store c v, σ, k => by
      by_cases hk : k = c
      · simp [sym, den, updT, upd, hk, ev_raw]
      · simp [sym, den, updT, upd, hk]
  | .seq p q, σ, k => by
      have h : (fun i => eval I ρ (sym p σ i)) = den p (fun i => eval I ρ (σ i)) :=
        funext (fun i => sym_sound ρ p σ i)
      simp only [sym, den]
      rw [sym_sound ρ q (sym p σ) k, h]
  | .par p q, σ, k => by
      have h : (fun i => eval I ρ (sym p σ i)) = den p (fun i => eval I ρ (σ i)) :=
        funext (fun i => sym_sound ρ p σ i)
      simp only [sym, den]
      rw [sym_sound ρ q (sym p σ) k, h]
  | .ite e p q, σ, k => by
      simp only [sym, ev_ite, ev_ex2tm ρ σ e, sym_sound ρ p σ k, sym_sound ρ q σ k, den]
      by_cases hc : ev e (fun i => eval I ρ (σ i)) = 0 <;> simp [hc]

/-- The symbolic cells at the start: cell i holds "the starting value of cell i". -/
def init : Nat → T := tv

theorem eval_init (s : Store) : (fun i => eval I s (init i)) = s := by
  funext i; simp [init, ev_var]

def certFor (certs : List (Nat × List (Step Op))) (k : Nat) : List (Step Op) :=
  (certs.lookup k).getD []

/-- THE KERNEL ON COMMANDS: for every cell either command writes, the kernel must accept the proposed derivation. -/
def checkMove (p q : Cmd) (certs : List (Nat × List (Step Op))) : Bool :=
  (wr p ++ wr q).all (fun k => check (sym p init k) (sym q init k) (certFor certs k))

/-- If the kernel says yes, the two commands do exactly the same thing from every start. -/
theorem checkMove_sound {p q : Cmd} {certs : List (Nat × List (Step Op))}
    (h : checkMove p q certs = true) : ∀ s, den p s = den q s := by
  intro s
  funext k
  by_cases hk : k ∈ wr p ++ wr q
  · have hc := (List.all_eq_true.mp h) k hk
    have := check_sound _ _ _ hc s
    rw [sym_sound s p init k, sym_sound s q init k, eval_init] at this
    exact this
  · have h1 : k ∉ wr p := fun hh => hk (List.mem_append_left _ hh)
    have h2 : k ∉ wr q := fun hh => hk (List.mem_append_right _ hh)
    rw [frame p s k h1, frame q s k h2]

/-! The race check, as a yes/no function that runs -/

def indepB (p q : Cmd) : Bool :=
  (wr p).all (fun k => !(rd q).contains k && !(wr q).contains k) && (wr q).all (fun k => !(rd p).contains k)

theorem indepB_sound {p q : Cmd} (h : indepB p q = true) : Indep p q := by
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

def raceFreeB : Cmd → Bool
  | .skip => true
  | .assign _ _ => true
  | .store _ _ => true
  | .seq p q => raceFreeB p && raceFreeB q
  | .par p q => raceFreeB p && raceFreeB q && indepB p q
  | .ite _ p q => raceFreeB p && raceFreeB q

theorem raceFreeB_sound : ∀ p : Cmd, raceFreeB p = true → RaceFree p
  | .skip, _ => trivial
  | .assign _ _, _ => trivial
  | .store _ _, _ => trivial
  | .seq p q, h => by
      simp only [raceFreeB, Bool.and_eq_true] at h
      exact ⟨raceFreeB_sound p h.1, raceFreeB_sound q h.2⟩
  | .par p q, h => by
      simp only [raceFreeB, Bool.and_eq_true] at h
      exact ⟨raceFreeB_sound p h.1.1, raceFreeB_sound q h.1.2, indepB_sound h.2⟩
  | .ite _ p q, h => by
      simp only [raceFreeB, Bool.and_eq_true] at h
      exact ⟨raceFreeB_sound p h.1, raceFreeB_sound q h.2⟩

/-- A MOVE: replace the program `p` by `q`.  Legal when `q` is race-free and the kernel proves `q` does what `p` does. -/
def moveOK (p q : Cmd) (certs : List (Nat × List (Step Op))) : Bool :=
  raceFreeB q && checkMove p q certs

/-- THE PAYOFF: a legal move keeps a program built by legal splits built by legal splits, for the SAME wish. -/
theorem move_sound {L : Wish} {p q : Cmd} {certs : List (Nat × List (Step Op))}
    (hb : BuiltL L p) (h : moveOK p q certs = true) : BuiltL L q := by
  simp only [moveOK, Bool.and_eq_true] at h
  obtain ⟨h1, h2⟩ := h
  have hden := checkMove_sound h2
  rw [builtL_iff] at hb ⊢
  refine ⟨raceFreeB_sound q h1, fun s => ?_⟩
  rw [← hden s]
  exact hb.2 s

/-! ## Moves that keep the shape of the program: checked part by part (linear time, no blow-up)

    The symbolic run above writes every cell as a term over the START cells.  For long programs that can grow very large.
    When the new program has the same shape as the old one, there is a much cheaper check: compare each assignment and each
    condition on its own (terms over the CURRENT cells).  Equal parts in equal shapes give equal programs. -/

abbrev Cert := List (Step Op)

def moveRec : Cmd → Cmd → List Cert → Option (List Cert)
  | .skip, .skip, cs => some cs
  | .assign c e, .assign c' e', cs =>
      match cs with
      | [] => none
      | ct :: rest => if c == c' && check (ex2tm init e) (ex2tm init e') ct then some rest else none
  | .store c v, .store c' v', cs => if c == c' && v == v' then some cs else none
  | .seq p1 p2, .seq q1 q2, cs => (moveRec p1 q1 cs).bind (moveRec p2 q2)
  | .par p1 p2, .par q1 q2, cs => (moveRec p1 q1 cs).bind (moveRec p2 q2)
  | .ite e p1 p2, .ite e' q1 q2, cs =>
      match cs with
      | [] => none
      | ct :: rest =>
        if check (ex2tm init e) (ex2tm init e') ct then (moveRec p1 q1 rest).bind (moveRec p2 q2) else none
  | _, _, _ => none

theorem ev_eq_of_check {e e' : Ex} {ct : Cert} (h : check (ex2tm init e) (ex2tm init e') ct = true) (s : Store) :
    ev e s = ev e' s := by
  have := check_sound _ _ _ h s
  rw [ev_ex2tm s init e, ev_ex2tm s init e', eval_init] at this
  exact this

theorem moveRec_sound : ∀ (p q : Cmd) (cs rest : List Cert), moveRec p q cs = some rest →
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
        by_cases hc : (c == c' && check (ex2tm init e) (ex2tm init e') ct) = true
        · rw [Bool.and_eq_true, beq_iff_eq] at hc
          obtain ⟨h1, h2⟩ := hc
          subst h1
          simp only [den]
          rw [ev_eq_of_check h2 s]
        · simp [hc] at h
  | .assign _ _, .skip, _, _, h, _ => by simp [moveRec] at h
  | .assign _ _, .store _ _, _, _, h, _ => by simp [moveRec] at h
  | .assign _ _, .seq _ _, _, _, h, _ => by simp [moveRec] at h
  | .assign _ _, .par _ _, _, _, h, _ => by simp [moveRec] at h
  | .assign _ _, .ite _ _ _, _, _, h, _ => by simp [moveRec] at h
  | .store c v, .store c' v', cs, rest, h, s => by
      simp only [moveRec] at h
      by_cases hc : (c == c' && v == v') = true
      · rw [Bool.and_eq_true, beq_iff_eq, beq_iff_eq] at hc
        obtain ⟨h1, h2⟩ := hc
        subst h1; subst h2
        rfl
      · simp [hc] at h
  | .store _ _, .skip, _, _, h, _ => by simp [moveRec] at h
  | .store _ _, .assign _ _, _, _, h, _ => by simp [moveRec] at h
  | .store _ _, .seq _ _, _, _, h, _ => by simp [moveRec] at h
  | .store _ _, .par _ _, _, _, h, _ => by simp [moveRec] at h
  | .store _ _, .ite _ _ _, _, _, h, _ => by simp [moveRec] at h
  | .seq p1 p2, .seq q1 q2, cs, rest, h, s => by
      simp only [moveRec] at h
      cases h1 : moveRec p1 q1 cs with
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
      cases h1 : moveRec p1 q1 cs with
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
        by_cases hc : check (ex2tm init e) (ex2tm init e') ct = true
        · simp only [hc, ↓reduceIte] at h
          cases h1 : moveRec p1 q1 rs with
          | none => simp [h1] at h
          | some mid =>
            simp only [h1, Option.bind_some] at h
            simp only [den]
            rw [ev_eq_of_check hc s, moveRec_sound p1 q1 rs mid h1 s, moveRec_sound p2 q2 mid rest h s]
        · simp [hc] at h
  | .ite _ _ _, .skip, _, _, h, _ => by simp [moveRec] at h
  | .ite _ _ _, .assign _ _, _, _, h, _ => by simp [moveRec] at h
  | .ite _ _ _, .store _ _, _, _, h, _ => by simp [moveRec] at h
  | .ite _ _ _, .seq _ _, _, _, h, _ => by simp [moveRec] at h
  | .ite _ _ _, .par _ _, _, _, h, _ => by simp [moveRec] at h

/-- The cheap move: same shape, parts checked one by one. -/
def moveOK2 (p q : Cmd) (cs : List Cert) : Bool :=
  raceFreeB q && (moveRec p q cs).isSome

theorem move2_sound {L : Wish} {p q : Cmd} {cs : List Cert}
    (hb : BuiltL L p) (h : moveOK2 p q cs = true) : BuiltL L q := by
  simp only [moveOK2, Bool.and_eq_true] at h
  obtain ⟨h1, h2⟩ := h
  obtain ⟨rest, hr⟩ := Option.isSome_iff_exists.mp h2
  have hden := moveRec_sound p q cs rest hr
  rw [builtL_iff] at hb ⊢
  refine ⟨raceFreeB_sound q h1, fun s => ?_⟩
  rw [← hden s]
  exact hb.2 s

end Bridge

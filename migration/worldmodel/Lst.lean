import Kernel
open Kernel

/-! RUNG: lists, loops (as folds), closures, indexed read / write.
    A NEW file.  Kernel.lean is not touched (sha256 a109d069...).  Values are integers, lists of integers and functions.
    Closures: a source lambda becomes `fn k`, a name for the k-th closure of the program; its meaning is whatever `tbl k` is,
    so every rule below is proven for ALL closure tables.  Composition of closures is built in (`comp`).
    Reading back a write needs the index to be inside the list; that is a RUNNING check (a lower bound on the length
    read off the shape of the list term), with a proof that the check is right. -/
namespace Lst

/-- A closure, as DATA: the k-th closure of the program, or the composition of two closures. -/
inductive Fn where
  | ref : Nat → Fn
  | comp : Fn → Fn → Fn
  | zero : Fn
  deriving DecidableEq

def Fn.ap (tbl : Nat → Int → Int) : Fn → Int → Int
  | .ref k, x => tbl k x
  | .comp f g, x => f.ap tbl (g.ap tbl x)
  | .zero, _ => 0

inductive V where
  | n : Int → V
  | l : List Int → V
  | f : Fn → V
  deriving DecidableEq

def asN : V → Int
  | .n a => a
  | _ => 0
def asL : V → List Int
  | .l a => a
  | _ => []
def asF : V → Fn
  | .f h => h
  | _ => .zero

inductive Op where
  | num : Int → Op
  | const : V → Op
  | ite : Op
  | fn : Nat → Op
  | add | mul | comp | app
  | nil | cons | map | sum | len | append | get | set
  deriving DecidableEq

abbrev T := Tm Op

def setAt (xs : List Int) (i v : Int) : List Int :=
  if 0 ≤ i then xs.set i.toNat v else xs

def I (tbl : Nat → Int → Int) : Op → List V → V
  | .num a, _ => .n a
  | .const v, _ => v
  | .ite, [c, a, b] => if asN c = 0 then b else a
  | .ite, _ => .n 0
  | .fn k, _ => .f (.ref k)
  | .add, [a, b] => .n (asN a + asN b)
  | .add, _ => .n 0
  | .mul, [a, b] => .n (asN a * asN b)
  | .mul, _ => .n 0
  | .comp, [g, h] => .f (.comp (asF g) (asF h))
  | .comp, _ => .f .zero
  | .app, [g, x] => .n ((asF g).ap tbl (asN x))
  | .app, _ => .n 0
  | .nil, _ => .l []
  | .cons, [x, xs] => .l (asN x :: asL xs)
  | .cons, _ => .l []
  | .map, [g, xs] => .l ((asL xs).map ((asF g).ap tbl))
  | .map, _ => .l []
  | .sum, [xs] => .n ((asL xs).foldr (· + ·) 0)
  | .sum, _ => .n 0
  | .len, [xs] => .n ((asL xs).length : Int)
  | .len, _ => .n 0
  | .append, [xs, ys] => .l (asL xs ++ asL ys)
  | .append, _ => .l []
  | .get, [xs, i] => .n ((asL xs).getD (asN i).toNat 0)
  | .get, _ => .n 0
  | .set, [xs, i, v] => .l (setAt (asL xs) (asN i) (asN v))
  | .set, _ => .l []

@[simp] theorem asN_n (a : Int) : asN (.n a) = a := rfl
@[simp] theorem asL_l (a : List Int) : asL (.l a) = a := rfl
@[simp] theorem asF_f (h : Fn) : asF (.f h) = h := rfl

def Th (tbl : Nat → Int → Int) : Theory Op V := { I := I tbl, Good := fun _ => True }

def tv (i : Nat) : T := .var i
def tnum (a : Int) : T := .app (.num a) []
def tconst (v : V) : T := .app (.const v) []
def tite (c a b : T) : T := .app .ite [c, a, b]
def tfn (k : Nat) : T := .app (.fn k) []
def tadd (a b : T) : T := .app .add [a, b]
def tmul (a b : T) : T := .app .mul [a, b]
def tcomp (a b : T) : T := .app .comp [a, b]
def tapp (a b : T) : T := .app .app [a, b]
def tnil : T := .app .nil []
def tcons (a b : T) : T := .app .cons [a, b]
def tmap (a b : T) : T := .app .map [a, b]
def tsum (a : T) : T := .app .sum [a]
def tlen (a : T) : T := .app .len [a]
def tappend (a b : T) : T := .app .append [a, b]
def tget (a b : T) : T := .app .get [a, b]
def tset (a b c : T) : T := .app .set [a, b, c]

section
variable (tbl : Nat → Int → Int) (ρ : Nat → V) (a b c : T)
theorem ev_var (i : Nat) : eval (I tbl) ρ (tv i) = ρ i := by simp [tv, eval]
theorem ev_num (k : Int) : eval (I tbl) ρ (tnum k) = .n k := by simp [tnum, eval, I]
theorem ev_fn (k : Nat) : eval (I tbl) ρ (tfn k) = .f (.ref k) := by simp [tfn, eval, I]
theorem ev_const (v : V) : eval (I tbl) ρ (tconst v) = v := by simp [tconst, eval, I]
theorem ev_ite : eval (I tbl) ρ (tite a b c) = if asN (eval (I tbl) ρ a) = 0 then eval (I tbl) ρ c else eval (I tbl) ρ b := by
  simp [tite, eval, evalL, I]
theorem ev_add : eval (I tbl) ρ (tadd a b) = .n (asN (eval (I tbl) ρ a) + asN (eval (I tbl) ρ b)) := by
  simp [tadd, eval, evalL, I]
theorem ev_mul : eval (I tbl) ρ (tmul a b) = .n (asN (eval (I tbl) ρ a) * asN (eval (I tbl) ρ b)) := by
  simp [tmul, eval, evalL, I]
theorem ev_comp : eval (I tbl) ρ (tcomp a b) = .f (.comp (asF (eval (I tbl) ρ a)) (asF (eval (I tbl) ρ b))) := by
  simp [tcomp, eval, evalL, I]
theorem ev_app : eval (I tbl) ρ (tapp a b) = .n ((asF (eval (I tbl) ρ a)).ap tbl (asN (eval (I tbl) ρ b))) := by
  simp [tapp, eval, evalL, I]
theorem ev_nil : eval (I tbl) ρ tnil = .l [] := by simp [tnil, eval, I]
theorem ev_cons : eval (I tbl) ρ (tcons a b) = .l (asN (eval (I tbl) ρ a) :: asL (eval (I tbl) ρ b)) := by
  simp [tcons, eval, evalL, I]
theorem ev_map : eval (I tbl) ρ (tmap a b) = .l ((asL (eval (I tbl) ρ b)).map ((asF (eval (I tbl) ρ a)).ap tbl)) := by
  simp [tmap, eval, evalL, I]
theorem ev_sum : eval (I tbl) ρ (tsum a) = .n ((asL (eval (I tbl) ρ a)).foldr (· + ·) 0) := by
  simp [tsum, eval, evalL, I]
theorem ev_len : eval (I tbl) ρ (tlen a) = .n ((asL (eval (I tbl) ρ a)).length : Int) := by
  simp [tlen, eval, evalL, I]
theorem ev_append : eval (I tbl) ρ (tappend a b) = .l (asL (eval (I tbl) ρ a) ++ asL (eval (I tbl) ρ b)) := by
  simp [tappend, eval, evalL, I]
theorem ev_get : eval (I tbl) ρ (tget a b) = .n ((asL (eval (I tbl) ρ a)).getD (asN (eval (I tbl) ρ b)).toNat 0) := by
  simp [tget, eval, evalL, I]
theorem ev_set : eval (I tbl) ρ (tset a b c) =
    .l (setAt (asL (eval (I tbl) ρ a)) (asN (eval (I tbl) ρ b)) (asN (eval (I tbl) ρ c))) := by
  simp [tset, eval, evalL, I]
end

variable {tbl : Nat → Int → Int}

def eqRule (lhs rhs : T) (h : ∀ ρ : Nat → V, eval (I tbl) ρ lhs = eval (I tbl) ρ rhs) : Rule (Th tbl) :=
  { lhs := lhs, rhs := rhs, pre := fun _ => True, sound := fun ρ _ => h ρ,
    chk := fun _ => true, chk_ok := fun _ _ _ _ => trivial }

def addComm : Rule (Th tbl) := eqRule (tadd (tv 0) (tv 1)) (tadd (tv 1) (tv 0)) (by
  intro ρ; simp only [ev_add, ev_var]; rw [Int.add_comm])
def addAssoc : Rule (Th tbl) := eqRule (tadd (tadd (tv 0) (tv 1)) (tv 2)) (tadd (tv 0) (tadd (tv 1) (tv 2))) (by
  intro ρ; simp only [ev_add, ev_var, asN_n]; congr 1; omega)
def mulComm : Rule (Th tbl) := eqRule (tmul (tv 0) (tv 1)) (tmul (tv 1) (tv 0)) (by
  intro ρ; simp only [ev_mul, ev_var]; rw [Int.mul_comm])
def appComp : Rule (Th tbl) :=
  eqRule (tapp (tcomp (tv 0) (tv 1)) (tv 2)) (tapp (tv 0) (tapp (tv 1) (tv 2))) (by
    intro ρ; simp only [ev_app, ev_comp, ev_var, asF_f, asN_n, Fn.ap])
def mapNil : Rule (Th tbl) := eqRule (tmap (tv 0) tnil) tnil (by
  intro ρ; simp [ev_map, ev_nil, asL])
def mapCons : Rule (Th tbl) :=
  eqRule (tmap (tv 0) (tcons (tv 1) (tv 2))) (tcons (tapp (tv 0) (tv 1)) (tmap (tv 0) (tv 2))) (by
    intro ρ; simp [ev_map, ev_cons, ev_app, ev_var, asL, asN])
/-- map f (map g xs) = map (f after g) xs   -- two passes become one -/
def mapMap : Rule (Th tbl) :=
  eqRule (tmap (tv 0) (tmap (tv 1) (tv 2))) (tmap (tcomp (tv 0) (tv 1)) (tv 2)) (by
    intro ρ; simp [ev_map, ev_comp, ev_var, asL, asF, List.map_map, Function.comp_def, Fn.ap])
def sumNil : Rule (Th tbl) := eqRule (tsum tnil) (tnum 0) (by
  intro ρ; simp [ev_sum, ev_nil, ev_num, asL])
def sumCons : Rule (Th tbl) :=
  eqRule (tsum (tcons (tv 0) (tv 1))) (tadd (tv 0) (tsum (tv 1))) (by
    intro ρ; simp [ev_sum, ev_cons, ev_add, ev_var, asL, asN])
theorem foldr_add (xs : List Int) (c : Int) : xs.foldr (· + ·) c = xs.foldr (· + ·) 0 + c := by
  induction xs with
  | nil => simp
  | cons a r ih => simp only [List.foldr_cons, ih]; omega

def sumAppend : Rule (Th tbl) :=
  eqRule (tsum (tappend (tv 0) (tv 1))) (tadd (tsum (tv 0)) (tsum (tv 1))) (by
    intro ρ
    simp only [ev_sum, ev_append, ev_add, ev_var, asN_n, asL_l, List.foldr_append]
    rw [foldr_add (asL (ρ 0)) _])
def lenMap : Rule (Th tbl) := eqRule (tlen (tmap (tv 0) (tv 1))) (tlen (tv 1)) (by
  intro ρ; simp [ev_len, ev_map, ev_var, asL])
def lenAppend : Rule (Th tbl) :=
  eqRule (tlen (tappend (tv 0) (tv 1))) (tadd (tlen (tv 0)) (tlen (tv 1))) (by
    intro ρ; simp [ev_len, ev_append, ev_add, ev_var, asL, asN, List.length_append])
def appendAssoc : Rule (Th tbl) :=
  eqRule (tappend (tappend (tv 0) (tv 1)) (tv 2)) (tappend (tv 0) (tappend (tv 1) (tv 2))) (by
    intro ρ; simp [ev_append, ev_var, asL, List.append_assoc])
theorem length_setAt (xs : List Int) (i v : Int) : (setAt xs i v).length = xs.length := by
  unfold setAt; split <;> simp
def lenSet : Rule (Th tbl) := eqRule (tlen (tset (tv 0) (tv 1) (tv 2))) (tlen (tv 0)) (by
  intro ρ; simp [ev_len, ev_set, ev_var, asL, length_setAt])

/-! Rules that need to know a term is a list (a number is not one). -/
def isList : T → Bool
  | .app .nil _ => true
  | .app .cons _ => true
  | .app .map _ => true
  | .app .append _ => true
  | .app .set _ => true
  | _ => false

theorem I_list (op : Op) (l : List V) (h : op = .nil ∨ op = .cons ∨ op = .map ∨ op = .append ∨ op = .set) :
    ∃ xs, I tbl op l = .l xs := by
  rcases h with rfl | rfl | rfl | rfl | rfl <;>
  rcases l with _ | ⟨a, _ | ⟨b, _ | ⟨c, _ | ⟨d, r⟩⟩⟩⟩ <;> exact ⟨_, rfl⟩

theorem isList_ok (t : T) (h : isList t = true) (ρ : Nat → V) : ∃ xs, eval (I tbl) ρ t = .l xs := by
  match t, h with
  | .app .nil as, _ => simp only [eval]; exact I_list _ _ (by simp)
  | .app .cons as, _ => simp only [eval]; exact I_list _ _ (by simp)
  | .app .map as, _ => simp only [eval]; exact I_list _ _ (by simp)
  | .app .append as, _ => simp only [eval]; exact I_list _ _ (by simp)
  | .app .set as, _ => simp only [eval]; exact I_list _ _ (by simp)

/-- xs ++ [] = xs, only when xs is a list. -/
def appendNil : Rule (Th tbl) :=
  { lhs := tappend (tv 0) tnil, rhs := tv 0,
    pre := fun ρ => ∃ xs, ρ 0 = .l xs,
    sound := fun ρ h => by
      obtain ⟨xs, hx⟩ := h
      change eval (I tbl) ρ (tappend (tv 0) tnil) = eval (I tbl) ρ (tv 0)
      simp only [ev_append, ev_nil, ev_var, hx, asL_l, List.append_nil],
    chk := fun σl => match σl with
      | t :: _ => isList t
      | [] => false,
    chk_ok := by
      intro σl h ρ _
      split at h
      · next t r => exact isList_ok t h ρ
      · exact absurd h (by simp) }

/-- A lower bound on the length of a list term, read off its shape. -/
def lenLB : Nat → T → Nat
  | 0, _ => 0
  | _ + 1, .app .nil _ => 0
  | n + 1, .app .cons [_, xs] => 1 + lenLB n xs
  | n + 1, .app .set [xs, _, _] => lenLB n xs
  | n + 1, .app .map [_, xs] => lenLB n xs
  | n + 1, .app .append [a, b] => lenLB n a + lenLB n b
  | _ + 1, _ => 0

theorem lenLB_ok : ∀ (n : Nat) (t : T) (ρ : Nat → V), lenLB n t ≤ (asL (eval (I tbl) ρ t)).length := by
  intro n
  induction n with
  | zero => intro t ρ; simp [lenLB]
  | succ n ih =>
    intro t ρ
    match t with
    | .var _ => simp [lenLB]
    | .app (.num _) _ => simp [lenLB]
    | .app (.fn _) _ => simp [lenLB]
    | .app (.const _) _ => simp [lenLB]
    | .app .ite _ => simp [lenLB]
    | .app .add _ => simp [lenLB]
    | .app .mul _ => simp [lenLB]
    | .app .comp _ => simp [lenLB]
    | .app .app _ => simp [lenLB]
    | .app .sum _ => simp [lenLB]
    | .app .len _ => simp [lenLB]
    | .app .get _ => simp [lenLB]
    | .app .nil as => simp [lenLB]
    | .app .cons [] => simp [lenLB]
    | .app .cons [x] => simp [lenLB]
    | .app .cons [x, xs] =>
      have := ih xs ρ
      simp only [lenLB, eval, evalL, I, asL_l, asN_n, List.length_cons]
      omega
    | .app .cons (x :: y :: z :: r) => simp [lenLB]
    | .app .set [] => simp [lenLB]
    | .app .set [x] => simp [lenLB]
    | .app .set [x, i] => simp [lenLB]
    | .app .set [xs, i, v] =>
      have := ih xs ρ
      simp only [lenLB, eval, evalL, I, asL_l, length_setAt]
      exact this
    | .app .set (x :: y :: z :: w :: r) => simp [lenLB]
    | .app .map [] => simp [lenLB]
    | .app .map [g] => simp [lenLB]
    | .app .map [g, xs] =>
      have := ih xs ρ
      simp only [lenLB, eval, evalL, I, asL_l, List.length_map]
      exact this
    | .app .map (x :: y :: z :: r) => simp [lenLB]
    | .app .append [] => simp [lenLB]
    | .app .append [a] => simp [lenLB]
    | .app .append [a, b] =>
      have h1 := ih a ρ
      have h2 := ih b ρ
      simp only [lenLB, eval, evalL, I, asL_l, List.length_append]
      omega
    | .app .append (x :: y :: z :: r) => simp [lenLB]

def isNum : T → Bool
  | .app (.num _) _ => true
  | .app .add _ => true
  | .app .mul _ => true
  | .app .app _ => true
  | .app .sum _ => true
  | .app .len _ => true
  | .app .get _ => true
  | _ => false

theorem I_num (op : Op) (l : List V)
    (h : op = .add ∨ op = .mul ∨ op = .app ∨ op = .sum ∨ op = .len ∨ op = .get) :
    ∃ a, I tbl op l = .n a := by
  rcases h with rfl | rfl | rfl | rfl | rfl | rfl <;>
  rcases l with _ | ⟨a, _ | ⟨b, _ | ⟨c, _ | ⟨d, r⟩⟩⟩⟩ <;> exact ⟨_, rfl⟩

theorem isNum_ok (t : T) (h : isNum t = true) (ρ : Nat → V) : ∃ a, eval (I tbl) ρ t = .n a := by
  match t, h with
  | .app (.num k) as, _ => exact ⟨k, by simp [eval, I]⟩
  | .app .add as, _ => simp only [eval]; exact I_num _ _ (by simp)
  | .app .mul as, _ => simp only [eval]; exact I_num _ _ (by simp)
  | .app .app as, _ => simp only [eval]; exact I_num _ _ (by simp)
  | .app .sum as, _ => simp only [eval]; exact I_num _ _ (by simp)
  | .app .len as, _ => simp only [eval]; exact I_num _ _ (by simp)
  | .app .get as, _ => simp only [eval]; exact I_num _ _ (by simp)

/-- Reading back a write at index i gives the value written, when the index is certainly inside the list. -/
def getSetSame : Rule (Th tbl) :=
  { lhs := tget (tset (tv 0) (tv 1) (tv 2)) (tv 1), rhs := tv 2,
    pre := fun ρ => 0 ≤ asN (ρ 1) ∧ (asN (ρ 1)).toNat < (asL (ρ 0)).length ∧ (∃ a, ρ 2 = .n a),
    sound := by
      intro ρ ⟨h0, h1, a, ha⟩
      change eval (I tbl) ρ (tget (tset (tv 0) (tv 1) (tv 2)) (tv 1)) = eval (I tbl) ρ (tv 2)
      simp only [ev_get, ev_set, ev_var, asN_n, asL_l, setAt, h0, ↓reduceIte, ha]
      simp [List.getD_eq_getElem?_getD, h1],
    chk := fun σl => match σl with
      | [t0, .app (.num a) [], t2] => decide (0 ≤ a) && decide (a.toNat < lenLB 64 t0) && isNum t2
      | _ => false,
    chk_ok := by
      intro σl h ρ _
      split at h
      · next t0 a t2 =>
        simp only [Bool.and_eq_true, decide_eq_true_eq] at h
        obtain ⟨⟨h0, h1⟩, h2⟩ := h
        have hl := lenLB_ok (tbl := tbl) 64 t0 ρ
        refine ⟨?_, ?_, isNum_ok t2 h2 ρ⟩
        · simp [sub, eval, evalL, Th, I, h0]
        · simp only [sub, List.getD_cons_succ, List.getD_cons_zero, eval, evalL, Th, I, asN_n]
          omega
      · exact absurd h (by simp) }

/-- Reading another place than the one written gives the old value. The two indices are literals that differ. -/
def getSetOther : Rule (Th tbl) :=
  { lhs := tget (tset (tv 0) (tv 1) (tv 2)) (tv 3), rhs := tget (tv 0) (tv 3),
    pre := fun ρ => (asN (ρ 1)).toNat ≠ (asN (ρ 3)).toNat,
    sound := by
      intro ρ h
      change eval (I tbl) ρ (tget (tset (tv 0) (tv 1) (tv 2)) (tv 3)) = eval (I tbl) ρ (tget (tv 0) (tv 3))
      simp only [ev_get, ev_set, ev_var, asN_n, asL_l, setAt]
      split
      · simp [List.getD_eq_getElem?_getD, List.getElem?_set, h]
      · rfl,
    chk := fun σl => match σl with
      | [_, .app (.num a) [], _, .app (.num b) []] => decide (a.toNat ≠ b.toNat)
      | _ => false,
    chk_ok := by
      intro σl h ρ _
      split at h
      · next a b =>
        simp only [decide_eq_true_eq] at h
        simp only [sub, List.getD_cons_succ, List.getD_cons_zero, eval, evalL, Th, I, asN_n]
        exact h
      · exact absurd h (by simp) }

def iteSame : Rule (Th tbl) := eqRule (tite (tv 0) (tv 1) (tv 1)) (tv 1) (by
  intro ρ; simp only [ev_ite, ev_var]; split <;> rfl)

/-- The rule library.  Order fixes the index used by derivations. -/
def rules : Array (Rule (Th tbl)) :=
  #[addComm, addAssoc, mulComm, appComp, mapNil, mapCons, mapMap, sumNil, sumCons, sumAppend,
    lenMap, lenAppend, appendAssoc, lenSet, appendNil, getSetSame, getSetOther, iteSame]

def check (tbl : Nat → Int → Int) (t1 t2 : T) (sts : List (Step Op)) : Bool :=
  checkEq (Th tbl) rules t1 t2 sts

theorem check_sound (tbl : Nat → Int → Int) (t1 t2 : T) (sts : List (Step Op)) (h : check tbl t1 t2 sts = true) :
    ∀ ρ, eval (I tbl) ρ t1 = eval (I tbl) ρ t2 :=
  fun ρ => checkEq_sound (Th tbl) rules t1 t2 sts h ρ trivial

end Lst

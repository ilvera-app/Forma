import Inst8
import InstL
open Kernel World3 TmLang Bridge3 Obj3 Loose

/-! HOSTILE PROPOSERS ON THE GENERIC STACK, both languages.  The running checks are the compiled code; the proofs say they are sound.
    This repeats the test on the machine code: attack with random wrong claims and random certificates, and for everything accepted,
    run both sides and compare. -/

structure R where s : UInt64
def R.next (r : R) : R := ⟨r.s * 6364136223846793005 + 1442695040888963407⟩
def R.val (r : R) (n : Nat) : Nat := ((r.s >>> 33).toNat) % (if n = 0 then 1 else n)

/-! ## Numbers: whole programs through `moveOKS` -/
open Inst8 in
def gen8 : Nat → R → (M8.T × R)
  | 0, r => let r := r.next; if r.val 2 = 0 then (M8.tv (r.val 4), r.next) else (M8.tlit (r.val 5), r.next)
  | d + 1, r =>
    let r := r.next
    match r.val 4 with
    | 0 => (M8.tv (r.val 4), r.next)
    | 1 => (M8.tlit (r.val 6), r.next)
    | 2 => let (a, r) := gen8 d r.next; let (b, r) := gen8 d r; (M8.tadd a b, r)
    | _ => let (a, r) := gen8 d r.next; let (b, r) := gen8 d r; (M8.tmul a b, r)

def prog8From : Nat → List M8.T → Cmd Inst8.G8
  | _, [] => .skip
  | i, e :: es => .seq (.assign (10 + i) e) (prog8From (i + 1) es)
def prog8 (es : List M8.T) : Cmd Inst8.G8 := prog8From 0 es

def stores8 (r : R) : List (Store Inst8.G8) :=
  (List.range 20).map (fun i => fun k => (R.val (R.next ⟨r.s + (i.toUInt64 + 1) * 7919 + k.toUInt64 * 104729⟩) 256))

def same8 (p q : Cmd Inst8.G8) (ss : List (Store Inst8.G8)) : Bool :=
  ss.all (fun s => (List.range 20).all (fun k => den p s k == den q s k))

def swapAt : List M8.T → Nat → M8.T → List M8.T
  | [], _, _ => []
  | _ :: t, 0, e => e :: t
  | h :: t, n + 1, e => h :: swapAt t n e

structure Tally where
  tried : Nat := 0
  accepted : Nat := 0
  wrong : Nat := 0       -- accepted but the two sides disagree somewhere
deriving Repr

def Tally.add (t : Tally) (ok sameAnswers : Bool) : Tally :=
  { tried := t.tried + 1, accepted := t.accepted + (if ok then 1 else 0), wrong := t.wrong + (if ok && !sameAnswers then 1 else 0) }

def attack8 (rounds : Nat) (seed : UInt64) : (Tally × Tally × Tally) := Id.run do
  let mut r : R := ⟨seed⟩
  let mut honest : Tally := {}
  let mut wrongTarget : Tally := {}
  let mut hostile : Tally := {}
  for _ in [0:rounds] do
    -- a random 6-statement program
    let mut es : List M8.T := []
    for _ in [0:6] do
      let (e, r') := gen8 3 r.next; r := r'; es := es ++ [e]
    let j := r.val 6
    r := r.next
    let e := es.getD j (M8.tv 0)
    let p := prog8 es
    let ss := stores8 r
    r := r.next
    match e with
    | .app .add [a, b] =>
      -- honest: commute
      let q := prog8 (swapAt es j (M8.tadd b a))
      let ok := moveOKS Inst8.m8 p q [[({ rule := 0, fwd := true, σ := [a, b], path := [] } : Kernel.Step M8.Op)]]
      honest := honest.add ok (same8 p q ss)
      -- the right certificate, but the claimed result is something else
      let q2 := prog8 (swapAt es j (M8.tmul b a))
      let ok2 := moveOKS Inst8.m8 p q2 [[({ rule := 0, fwd := true, σ := [a, b], path := [] } : Kernel.Step M8.Op)]]
      wrongTarget := wrongTarget.add ok2 (same8 p q2 ss)
    | .app .mul [a, b] =>
      let q := prog8 (swapAt es j (M8.tmul b a))
      let ok := moveOKS Inst8.m8 p q [[({ rule := 2, fwd := true, σ := [a, b], path := [] } : Kernel.Step M8.Op)]]
      honest := honest.add ok (same8 p q ss)
    | _ => pure ()
    -- fully hostile: a random replacement term and a random one-step certificate
    let (newE, r1) := gen8 3 r.next
    let (s1, r2) := gen8 2 r1
    let (s2, r3) := gen8 2 r2
    let (s3, r4) := gen8 2 r3
    r := r4.next
    let step : Kernel.Step M8.Op := { rule := r.val 20, fwd := r.val 2 == 0, σ := [s1, s2, s3], path := (if r.val 3 == 0 then [] else [r.val 2]) }
    let q3 := prog8 (swapAt es j newE)
    let ok3 := moveOKS Inst8.m8 p q3 [[step]]
    hostile := hostile.add ok3 (same8 p q3 ss)
  return (honest, wrongTarget, hostile)

/-! ## Lists, loops, closures: the kernel check on random terms -/
open InstL in
def genL : Nat → R → (Lst.T × R)
  | 0, r => let r := r.next; if r.val 3 = 0 then (Lst.tv (r.val 3), r.next) else if r.val 3 = 1 then (Lst.tnum (r.val 5), r.next) else (Lst.tnil, r.next)
  | d + 1, r =>
    let r := r.next
    match r.val 11 with
    | 0 => (Lst.tv (r.val 3), r.next)
    | 1 => (Lst.tnum (r.val 5), r.next)
    | 2 => let (a, r) := genL d r.next; let (b, r) := genL d r; (Lst.tadd a b, r)
    | 3 => let (a, r) := genL d r.next; let (b, r) := genL d r; (Lst.tcons a b, r)
    | 4 => let (b, r) := genL d r.next; (Lst.tmap (if r.val 2 == 0 then InstL.f else InstL.g) b, r.next)
    | 5 => let (b, r) := genL d r.next; (Lst.tsum b, r)
    | 6 => let (b, r) := genL d r.next; (Lst.tlen b, r)
    | 7 => let (a, r) := genL d r.next; let (b, r) := genL d r; (Lst.tappend a b, r)
    | 8 => let (a, r) := genL d r.next; let (b, r) := genL d r; (Lst.tget a b, r)
    | 9 => let (a, r) := genL d r.next; let (b, r) := genL d r; let (c, r) := genL d r; (Lst.tset a b c, r)
    | _ => (Lst.tnil, r.next)

def envL (r : R) (i : Nat) : Nat → Lst.V :=
  fun k =>
    let x := (R.val (R.next ⟨r.s + (i.toUInt64 + 1) * 7919 + k.toUInt64 * 104729⟩) 1000)
    match x % 3 with
    | 0 => .n ((x / 3 : Nat) % 7 : Nat)
    | 1 => .l (List.range (x % 5) |>.map (fun j => ((x + j) % 9 : Nat)))
    | _ => .n 0

def sameL (t1 t2 : Lst.T) (r : R) : Bool :=
  (List.range 30).all (fun i => eval (Lst.I InstL.tbl0) (envL r i) t1 == eval (Lst.I InstL.tbl0) (envL r i) t2)

def attackL (rounds : Nat) (seed : UInt64) : (Tally × Tally) := Id.run do
  let mut r : R := ⟨seed⟩
  let mut honest : Tally := {}
  let mut hostile : Tally := {}
  for _ in [0:rounds] do
    let (t1, r1) := genL 3 r.next
    let (t2, r2) := genL 3 r1
    let (s1, r3) := genL 2 r2
    let (s2, r4) := genL 2 r3
    let (s3, r5) := genL 2 r4
    r := r5.next
    let rule := r.val 18
    let step : Kernel.Step Lst.Op := { rule := rule, fwd := r.val 2 == 0, σ := [s1, s2, s3], path := (if r.val 3 == 0 then [] else [r.val 2]) }
    -- hostile: random pair, random step
    let ok := Lst.check InstL.tbl0 t1 t2 [step]
    hostile := hostile.add ok (sameL t1 t2 r)
    -- honest: the rule's own left side (with random pieces put in) against its right side
    match (Lst.rules (tbl := InstL.tbl0))[rule]? with
    | none => pure ()
    | some rl =>
      let lhs := subst (sub [s1, s2, s3]) rl.lhs
      let rhs := subst (sub [s1, s2, s3]) rl.rhs
      let okh := Lst.check InstL.tbl0 lhs rhs [({ rule := rule, fwd := true, σ := [s1, s2, s3], path := [] } : Kernel.Step Lst.Op)]
      honest := honest.add okh (sameL lhs rhs r)
  return (honest, hostile)

def main : IO Unit := do
  let o ← IO.getStdout
  let t0 ← IO.monoNanosNow
  let (h, w, x) := attack8 20000 42
  o.putStrLn s!"NUMBERS (programs, moveOKS): honest rewrites tried {h.tried} accepted {h.accepted} accepted-but-different {h.wrong}"
  o.putStrLn s!"NUMBERS: right certificate, wrong claimed result: tried {w.tried} accepted {w.accepted} accepted-but-different {w.wrong}"
  o.putStrLn s!"NUMBERS: fully hostile (random replacement, random certificate): tried {x.tried} accepted {x.accepted} accepted-but-different {x.wrong}"
  let (hl, xl) := attackL 100000 4242
  o.putStrLn s!"LISTS (kernel check, random terms): honest rule instances tried {hl.tried} accepted {hl.accepted} accepted-but-different {hl.wrong}"
  o.putStrLn s!"LISTS: fully hostile (random pair, random certificate): tried {xl.tried} accepted {xl.accepted} accepted-but-different {xl.wrong}"
  let t1 ← IO.monoNanosNow
  o.putStrLn s!"time {(t1 - t0) / 1000000} ms"

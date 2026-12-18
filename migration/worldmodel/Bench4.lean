import Inst8
import InstL
open Kernel World3 TmLang Bridge3 Obj3 Loose

/-! SPEED OF A MOVE ON A BIG PROGRAM on the GENERIC stack, in both languages.
    N assignments in a row, ONE changed in the middle, one derivation. -/

def say (m : String) : IO Unit := do
  let o ← IO.getStdout
  o.putStrLn m
  o.flush

def timeIt {α} (f : Unit → α) : IO (α × Float) := do
  let t0 ← IO.monoNanosNow
  let r ← IO.lazyPure f
  let t1 ← IO.monoNanosNow
  pure (r, (t1 - t0).toFloat / 1.0e6)

-- number language
def comm01 : Step M8.Op := ⟨0, true, [M8.tv 0, M8.tv 1], []⟩
def mk8 : Nat → Nat → Bool → Cmd Inst8.G8
  | 0, _, _ => .skip
  | n + 1, at_, swap =>
    let e := if swap && n == at_ then M8.tadd (M8.tv 1) (M8.tv 0) else M8.tadd (M8.tv 0) (M8.tv 1)
    .seq (.assign (10 + n) e) (mk8 n at_ swap)

-- list language: one pass vs two passes
def mkL : Nat → Nat → Bool → Cmd InstL.GL
  | 0, _, _ => .skip
  | n + 1, at_, fuse =>
    let e := if fuse && n == at_ then Lst.tmap (Lst.tcomp InstL.f InstL.g) (Lst.tv 0)
             else Lst.tmap InstL.f (Lst.tmap InstL.g (Lst.tv 0))
    .seq (.assign (10 + n) e) (mkL n at_ fuse)

def main : IO Unit := do
  for n in [100, 1000, 10000, 100000] do
    let reps := if n ≥ 100000 then 3 else 20
    let p := mk8 n (n / 2) false
    let q := mk8 n (n / 2) true
    let _ ← IO.lazyPure (fun _ => (cmdBeq Inst8.m8 p p, cmdBeq Inst8.m8 q q))
    let (ra, ta) ← timeIt (fun _ => Id.run do
      let mut ok := true
      for _ in [0:reps] do
        ok := ok && moveOKS Inst8.m8 p q [[comm01]]
      pure ok)
    let pL := mkL n (n / 2) false
    let qL := mkL n (n / 2) true
    let _ ← IO.lazyPure (fun _ => (cmdBeq (InstL.lst InstL.tbl0) pL pL, cmdBeq (InstL.lst InstL.tbl0) qL qL))
    let (rb, tb) ← timeIt (fun _ => Id.run do
      let mut ok := true
      for _ in [0:reps] do
        ok := ok && moveOKS (InstL.lst InstL.tbl0) pL qL [[InstL.st 6 [InstL.f, InstL.g, Lst.tv 0]]]
      pure ok)
    say s!"N={n}, one changed: numbers {ta / reps.toFloat} ms (ok {ra});  lists/closures {tb / reps.toFloat} ms (ok {rb})"

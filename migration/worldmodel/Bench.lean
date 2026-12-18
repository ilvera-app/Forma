import Kernel
import Arith
open Kernel Arith

/-! UNTRUSTED side: random terms, a random-walk proposer, mutators, adversaries.  Nothing here is proven;
    the kernel (Kernel.lean + Arith.lean) is what decides. -/

instance : Inhabited (Tm Op) := ⟨.var 0⟩
instance : Inhabited (Step Op) := ⟨⟨0, true, [], []⟩⟩
instance : Inhabited (Rule Th) := ⟨addComm⟩

abbrev R := StateM UInt64

def rnd (n : Nat) : R Nat := do
  let s ← get
  let s := s ^^^ (s <<< 13)
  let s := s ^^^ (s >>> 7)
  let s := s ^^^ (s <<< 17)
  set s
  return (s % (max n 1).toUInt64).toNat

partial def genTerm (budget : Nat) : R T := do
  if budget ≤ 1 then
    let k ← rnd 3
    if k == 0 then return v (← rnd 4) else return lit ((Int.ofNat (← rnd 5)) - 2)
  else
    let k ← rnd 5
    match k with
    | 0 => return neg (← genTerm (budget - 1))
    | 1 | 2 => let l ← rnd (budget - 1); return add (← genTerm (l + 1)) (← genTerm (budget - 1 - l))
    | _ => let l ← rnd (budget - 1); return mul (← genTerm (l + 1)) (← genTerm (budget - 1 - l))

mutual
partial def size : T → Nat
  | .var _ => 1
  | .app _ as => 1 + sizeL as
partial def sizeL : List T → Nat
  | [] => 0
  | t :: ts => size t + sizeL ts
end

mutual
partial def positions (path : List Nat) : T → List (List Nat × T)
  | t@(.var _) => [(path.reverse, t)]
  | t@(.app _ as) => (path.reverse, t) :: positionsL path 0 as
partial def positionsL (path : List Nat) (i : Nat) : List T → List (List Nat × T)
  | [] => []
  | t :: ts => positions (i :: path) t ++ positionsL path (i + 1) ts
end

partial def matchTm (p t : T) (acc : List (Nat × T)) : Option (List (Nat × T)) :=
  match p, t with
  | .var i, _ =>
    match acc.lookup i with
    | some u => if Kernel.beq u t then some acc else none
    | none => some ((i, t) :: acc)
  | .app f ps, .app g ts =>
    if f == g && ps.length == ts.length then
      (ps.zip ts).foldl (fun a (pt : T × T) => a.bind (matchTm pt.1 pt.2)) (some acc)
    else none
  | _, _ => none

mutual
partial def maxVar : T → Nat
  | .var i => i + 1
  | .app _ as => maxVarL as
partial def maxVarL : List T → Nat
  | [] => 0
  | t :: ts => max (maxVar t) (maxVarL ts)
end

def nvars (r : Rule Th) : Nat := max (maxVar r.lhs) (maxVar r.rhs)

/-- Try to find an instance of rule `ri` (direction `fwd`) at the subterm `u`. -/
def tryRule (ri : Nat) (fwd : Bool) (u : T) : Option (List T) :=
  match rules[ri]? with
  | none => none
  | some r =>
    let a := if fwd then r.lhs else r.rhs
    if ri ≥ 10 then
      -- constant folding rules are only used forwards, on two literals
      if !fwd then none else
      match u with
      | .app op [.app (.c x) [], .app (.c y) []] =>
        if ri == 10 && op == Op.add then some [lit x, lit y, lit (x + y)]
        else if ri == 11 && op == Op.mul then some [lit x, lit y, lit (x * y)]
        else none
      | _ => none
    else
      match matchTm a u [] with
      | none => none
      | some acc => some ((List.range (nvars r)).map (fun i => (acc.lookup i).getD (v i)))

def randomStep (t : T) (cap : Nat) : R (Option (Step Op × T)) := do
  let ps := positions [] t
  let mut tries := 0
  while tries < 40 do
    tries := tries + 1
    let (path, u) := ps[← rnd ps.length]!
    let ri ← rnd rules.size
    let fwd := (← rnd 2) == 0
    match tryRule ri fwd u with
    | none => pure ()
    | some σ =>
      let r := rules[ri]!
      let b := if fwd then r.rhs else r.lhs
      match replaceAt t path (subst (sub σ) b) with
      | none => pure ()
      | some t' => if size t' ≤ cap then return some ({ rule := ri, fwd := fwd, σ := σ, path := path }, t')
  return none

/-- A valid claim made by the proposer: t1, t2 and the trace. -/
structure Claim where
  t1 : T
  t2 : T
  steps : List (Step Op)

def genClaim (tsize len cap : Nat) : R Claim := do
  let t1 ← genTerm tsize
  let mut t := t1
  let mut sts : Array (Step Op) := #[]
  for _ in [0:len] do
    match ← randomStep t cap with
    | none => pure ()
    | some (st, t') => sts := sts.push st; t := t'
  return { t1 := t1, t2 := t, steps := sts.toList }

/-- Independent check by evaluation on random environments (does NOT use the kernel). -/
def sameOnRandom (t1 t2 : T) (n : Nat) : R Bool := do
  let mut ok := true
  for _ in [0:n] do
    let a ← rnd 21
    let b ← rnd 21
    let c ← rnd 21
    let d ← rnd 21
    let ρ : Nat → Int := fun i => (Int.ofNat (match i with | 0 => a | 1 => b | 2 => c | _ => d)) - 10
    if eval I ρ t1 != eval I ρ t2 then ok := false
  return ok

def timeIt (label : String) (act : IO α) : IO (α × Float) := do
  let t0 ← IO.monoNanosNow
  let r ← act
  let t1 ← IO.monoNanosNow
  let s := (t1 - t0).toFloat / 1e9
  IO.println s!"  {label}: {s} s"
  return (r, s)

def checkAll (cs : Array Claim) : Nat := Id.run do
  let mut ok := 0
  for c in cs do
    if check c.t1 c.t2 c.steps then ok := ok + 1
  return ok

def main (args : List String) : IO Unit := do
  let n := (args.getD 0 "20000").toNat!
  let tsize := (args.getD 1 "12").toNat!
  let len := (args.getD 2 "60").toNat!
  let seed := (args.getD 3 "88172645463325252").toNat!.toUInt64
  IO.println s!"claims {n}, start term size {tsize}, steps per claim up to {len}"
  -- generate
  let (cs, _) ← timeIt "proposer (untrusted) generating claims" (IO.lazyPure (fun _ => Id.run do
    let mut st : UInt64 := seed
    let mut out : Array Claim := #[]
    for _ in [0:n] do
      let (c, st') := (genClaim tsize len 300).run st
      st := st'
      out := out.push c
    return out))
  let totalSteps := cs.foldl (fun a c => a + c.steps.length) 0
  let avgSize := cs.foldl (fun a c => a + size c.t2) 0 / (max cs.size 1)
  IO.println s!"  total steps {totalSteps}, average final term size {avgSize}"
  -- A. kernel speed, one thread
  let (okN, tk) ← timeIt "KERNEL, one thread" (IO.lazyPure (fun _ => checkAll cs))
  IO.println s!"  accepted {okN} of {cs.size} (all must be accepted)"
  IO.println s!"  kernel speed: {(totalSteps.toFloat / tk)} steps/s, {(cs.size.toFloat / tk)} claims/s, {(tk * 1e9 / totalSteps.toFloat)} ns/step"
  -- B. two threads
  let half := cs.size / 2
  let (okP, tp) ← timeIt "KERNEL, two threads" (do
    let a := Task.spawn (fun _ => checkAll (cs.extract 0 half))
    let b := Task.spawn (fun _ => checkAll (cs.extract half cs.size))
    IO.lazyPure (fun _ => a.get + b.get))
  IO.println s!"  accepted {okP}; speedup over one thread: {tk / tp}x"
  -- C. mutants of valid claims
  let mut refused := 0
  let mut acceptedMut := 0
  let mut acceptedBad := 0
  let mut mseed : UInt64 := seed ^^^ 0x9E3779B97F4A7C15
  let mut tested := 0
  for c in cs do
    if tested ≥ 5000 then break
    if c.steps.isEmpty then continue
    tested := tested + 1
    let (kind, s1) := (rnd 7).run mseed
    mseed := s1
    let (k, s2) := (rnd c.steps.length).run mseed
    mseed := s2
    let st := c.steps[k]!
    let mut c' := c
    match kind with
    | 0 => c' := { c with steps := c.steps.set k { st with rule := (st.rule + 1) % rules.size } }
    | 1 => c' := { c with steps := c.steps.set k { st with fwd := !st.fwd } }
    | 2 => c' := { c with steps := c.steps.set k { st with σ := st.σ.map (fun t => add t (lit 1)) } }
    | 3 => c' := { c with steps := c.steps.set k { st with path := st.path ++ [0] } }
    | 4 => c' := { c with steps := c.steps.eraseIdx k }
    | 5 => c' := { c with t2 := add c.t2 (lit 1) }
    | _ => c' := { c with t1 := mul c.t1 (lit 2) }
    if check c'.t1 c'.t2 c'.steps then
      acceptedMut := acceptedMut + 1
      let (same, s3) := (sameOnRandom c'.t1 c'.t2 30).run mseed
      mseed := s3
      if !same then acceptedBad := acceptedBad + 1
    else refused := refused + 1
  IO.println s!"MUTANTS of valid claims: tested {tested}, refused {refused}, still accepted {acceptedMut}, accepted but meanings DIFFER {acceptedBad} (must be 0)"
  -- D. hostile proposals: completely random steps and random targets
  let mut hAcc := 0
  let mut hBad := 0
  let mut hs : UInt64 := seed ^^^ 0xD1B54A32D192ED03
  let hostile := 200000
  for _ in [0:hostile] do
    let (t1, s1) := (genTerm 8).run hs
    let (t2, s2) := (genTerm 8).run s1
    let (len', s3) := (rnd 6).run s2
    let mut sts : List (Step Op) := []
    let mut st : UInt64 := s3
    for _ in [0:len'] do
      let (ri, a) := (rnd 14).run st
      let (fw, b) := (rnd 2).run a
      let (ns, c) := (rnd 4).run b
      let mut σ : List T := []
      let mut cc := c
      for _ in [0:ns] do
        let (tt, c2) := (genTerm 3).run cc
        σ := tt :: σ
        cc := c2
      let (pl, d) := (rnd 3).run cc
      let mut path : List Nat := []
      let mut dd := d
      for _ in [0:pl] do
        let (x, d2) := (rnd 2).run dd
        path := x :: path
        dd := d2
      sts := { rule := ri, fwd := fw == 0, σ := σ, path := path } :: sts
      st := dd
    hs := st
    if check t1 t2 sts then
      hAcc := hAcc + 1
      let (same, s4) := (sameOnRandom t1 t2 30).run hs
      hs := s4
      if !same then hBad := hBad + 1
  IO.println s!"HOSTILE random proposals: {hostile}, accepted {hAcc}, accepted but meanings DIFFER {hBad} (must be 0)"

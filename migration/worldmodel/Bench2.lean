import Bridge
open Kernel World2 M8 Bridge

/-! UNTRUSTED side for commands: random programs, a proposer that simplifies each output cell's term and
    re-writes the program from the simplified terms, mutators and hostile proposals.
    The decision is made by `Bridge.moveOK` (the running checker). -/

instance : Inhabited (Tm Op) := ⟨.var 0⟩
instance : Inhabited (Step Op) := ⟨⟨0, true, [], []⟩⟩
instance : Inhabited (Rule Th) := ⟨addComm⟩

instance : Inhabited Ex := ⟨.lit 0⟩
instance : Inhabited Cmd := ⟨.skip⟩

abbrev R := StateM UInt64

def rnd (n : Nat) : R Nat := do
  let s ← get
  let s := s ^^^ (s <<< 13)
  let s := s ^^^ (s >>> 7)
  let s := s ^^^ (s <<< 17)
  set s
  return (s % (max n 1).toUInt64).toNat

partial def genEx (depth maxCell : Nat) : R Ex := do
  if depth == 0 then
    if (← rnd 5) == 0 then return .lit (← rnd 300) else return .cell (← rnd maxCell)
  else
    match ← rnd 5 with
    | 0 => return .add (← genEx (depth - 1) maxCell) (← genEx (depth - 1) maxCell)
    | 1 | 2 => return .mul (← genEx (depth - 1) maxCell) (← genEx (depth - 1) maxCell)
    | 3 => return .lt (← genEx (depth - 1) maxCell) (← genEx (depth - 1) maxCell)
    | _ => genEx 0 maxCell

/-- cells 0..3 are inputs; cells 4.. are outputs, written once each, in order -/
def genProg (nOut depth : Nat) : R Cmd := do
  let mut cmds : Array Cmd := #[]
  for j in [0:nOut] do
    let e ← genEx depth (4 + j)
    cmds := cmds.push (.assign (4 + j) e)
  let mut p : Cmd := cmds.back!
  for i in [1:nOut] do
    p := .seq cmds[nOut - 1 - i]! p
  return p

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

-- rules used by the proposer for expressions: no `ite` rules (expressions have no `ite`)
def allowed : List Nat := [0, 1, 2, 3, 4, 5, 6, 7, 11, 12, 13]

def tryRule (ri : Nat) (fwd : Bool) (u : T) : Option (List T) :=
  match rules[ri]? with
  | none => none
  | some r =>
    if ri ≥ 11 then
      if !fwd then none else
      match u with
      | .app op [.app (.lit x) [], .app (.lit y) []] =>
        if ri == 11 && op == Op.add then some [tlit x, tlit y, tlit ((x % 256 + y % 256) % 256)]
        else if ri == 12 && op == Op.mul then some [tlit x, tlit y, tlit (((x % 256) * (y % 256)) % 256)]
        else if ri == 13 && op == Op.lt then some [tlit x, tlit y, tlit (if x % 256 < y % 256 then 1 else 0)]
        else none
      | _ => none
    else
      let a := if fwd then r.lhs else r.rhs
      match matchTm a u [] with
      | none => none
      | some acc =>
        let σ := (List.range (nvars r)).map (fun i => (acc.lookup i).getD (tv i))
        if r.chk σ then some σ else none

def randomStep (t : T) (cap : Nat) : R (Option (Step Op × T)) := do
  let ps := positions [] t
  let mut tries := 0
  while tries < 40 do
    tries := tries + 1
    let (path, u) := ps[← rnd ps.length]!
    let ri := allowed[← rnd allowed.length]!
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

partial def tm2ex : T → Option Ex
  | .var i => some (.cell i)
  | .app (.lit n) [] => some (.lit n)
  | .app .add [a, b] => do some (.add (← tm2ex a) (← tm2ex b))
  | .app .mul [a, b] => do some (.mul (← tm2ex a) (← tm2ex b))
  | .app .lt [a, b] => do some (.lt (← tm2ex a) (← tm2ex b))
  | _ => none

/-- the expression of the j-th assignment of a program built by genProg -/
def getAssign : Cmd → Nat → Option Ex
  | .seq (.assign _ e) _, 0 => some e
  | .seq _ rest, (j + 1) => getAssign rest j
  | .assign _ e, 0 => some e
  | _, _ => none

structure Claim where
  p : Cmd
  q : Cmd
  certs : List Cert
  nOut : Nat

/-- the proposer rewrites each assignment's expression on its own; q has the same shape as p -/
def genClaim (nOut depth len cap : Nat) : R Claim := do
  let p ← genProg nOut depth
  let mut qs : Array Cmd := #[]
  let mut certs : Array Cert := #[]
  for j in [0:nOut] do
    let k := 4 + j
    let e := match getAssign p j with | some e => e | none => Ex.lit 0
    let mut t := ex2tm init e
    let mut sts : Array (Step Op) := #[]
    for _ in [0:len] do
      match ← randomStep t cap with
      | none => pure ()
      | some (st, t') => sts := sts.push st; t := t'
    certs := certs.push sts.toList
    match tm2ex t with
    | some e' => qs := qs.push (.assign k e')
    | none => qs := qs.push (.assign k (.cell 0))
  let mut q : Cmd := qs.back!
  for i in [1:nOut] do
    q := .seq qs[nOut - 1 - i]! q
  return { p := p, q := q, certs := certs.toList, nOut := nOut }

/-- A plain fast interpreter (strict, array store) used as the independent oracle.
    (World2's own `den` is the reference meaning but is exponentially slow when executed on long chains.) -/
partial def evA : Ex → Array Nat → Nat
  | .cell k, s => s.getD k 0
  | .lit n, _ => n % 256
  | .add a b, s => (evA a s + evA b s) % 256
  | .mul a b, s => (evA a s * evA b s) % 256
  | .lt a b, s => if evA a s < evA b s then 1 else 0

partial def runA : Cmd → Array Nat → Array Nat
  | .skip, s => s
  | .assign c e, s => s.set! c (evA e s)
  | .store c v, s => s.set! c v
  | .seq p q, s => runA q (runA p s)
  | .par p q, s => runA q (runA p s)
  | .ite e p q, s => if evA e s = 0 then runA q s else runA p s

/-- independent check by running both programs on random stores (values up to 1000, so wrapping is exercised) -/
def sameDen (p q : Cmd) (n : Nat) (size : Nat := 80) : R Bool := do
  let mut ok := true
  for _ in [0:n] do
    let mut s : Array Nat := Array.replicate size 0
    for i in [0:5] do
      s := s.set! i (← rnd 1000)
    if runA p s != runA q s then ok := false
  return ok

/-- the oracle itself against World2's `den` on small programs -/
def oracleAgrees (p : Cmd) (st : Array Nat) : Bool :=
  let r := runA p st
  (List.range 12).all (fun i => den p (fun k => st.getD k 0) i == r.getD i 0)

def say (m : String) : IO Unit := do
  IO.println m
  (← IO.getStdout).flush

def timeIt (label : String) (act : IO α) : IO (α × Float) := do
  let t0 ← IO.monoNanosNow
  let r ← act
  let t1 ← IO.monoNanosNow
  let s := (t1 - t0).toFloat / 1e9
  say s!"  {label}: {s} s"
  return (r, s)

def checkAll (cs : Array Claim) : Nat := Id.run do
  let mut ok := 0
  for c in cs do
    if moveOK2 c.p c.q c.certs then ok := ok + 1
  return ok

/-- the whole-program symbolic check, for comparison (needs one derivation per written cell) -/
def checkAllSym (cs : Array Claim) : Nat := Id.run do
  let mut ok := 0
  for c in cs do
    -- cheap certificate for the symbolic check: none needed when both sides give the same terms (rare); count only accepted
    if moveOK c.p c.q [] then ok := ok + 1
  return ok

def main (args : List String) : IO Unit := do
  let n := (args.getD 0 "3000").toNat!
  let nOut := (args.getD 1 "6").toNat!
  let depth := (args.getD 2 "3").toNat!
  let len := (args.getD 3 "25").toNat!
  let seed := (args.getD 4 "88172645463325252").toNat!.toUInt64
  say s!"programs {n}, assignments per program {nOut}, expression depth {depth}, proposer steps per assignment up to {len}"
  let (cs, _) ← timeIt "proposer (untrusted) generating claims" (IO.lazyPure (fun _ => Id.run do
    let mut st : UInt64 := seed
    let mut out : Array Claim := #[]
    for _ in [0:n] do
      let (c, st') := (genClaim nOut depth len 200).run st
      st := st'
      out := out.push c
    return out))
  let totalSteps := cs.foldl (fun a c => a + c.certs.foldl (fun b x => b + x.length) 0) 0
  say s!"  total derivation steps {totalSteps}, total assignments {n * nOut}"
  let mut bad := 0
  let mut sst : UInt64 := seed ^^^ 0x1234567
  for c in cs.extract 0 (min cs.size 500) do
    let (ok, s') := (sameDen c.p c.q 20).run sst
    sst := s'
    if !ok then bad := bad + 1
  say s!"  proposer sanity (500 programs, 20 random stores each, values up to 1000): {bad} differ (must be 0)"
  let mut oraBad := 0
  let mut ost : UInt64 := seed ^^^ 0x777
  for _ in [0:200] do
    let (pp, o1) := (genProg 5 3).run ost
    let (a, o2) := (rnd 1000).run o1
    let (b, o3) := (rnd 1000).run o2
    ost := o3
    let st : Array Nat := (Array.replicate 80 0).set! 0 a |>.set! 1 b |>.set! 2 (a + b) |>.set! 3 7
    if !(oracleAgrees pp st) then oraBad := oraBad + 1
  say s!"  oracle check: the fast interpreter agrees with World2's own `den` on 200 small programs: {200 - oraBad} of 200 (must be 200)"
  let (okN, tk) ← timeIt "MOVE CHECKER (part by part), one thread" (IO.lazyPure (fun _ => checkAll cs))
  say s!"  accepted {okN} of {cs.size} (all must be accepted)"
  say s!"  speed: {totalSteps.toFloat / tk} derivation steps/s, {(n * nOut).toFloat / tk} assignments/s, {cs.size.toFloat / tk} program moves/s, {tk * 1e9 / (max totalSteps 1).toFloat} ns/step"
  -- mutants
  let mut refused := 0
  let mut acceptedMut := 0
  let mut acceptedBad := 0
  let mut mseed : UInt64 := seed ^^^ 0x9E3779B97F4A7C15
  let mut tested := 0
  for c in cs do
    if tested ≥ 3000 then break
    tested := tested + 1
    let (kind, s1) := (rnd 5).run mseed
    mseed := s1
    let (j, s2) := (rnd c.nOut).run mseed
    mseed := s2
    let k := 4 + j
    let mut q' := c.q
    let mut certs' := c.certs
    match kind with
    | 0 => q' := .seq c.q (.assign k (.add (.cell k) (.lit 1)))          -- extra write: the shape changes
    | 1 => q' := .seq (.assign k (.lit 7)) c.q                           -- extra write in front
    | 2 => certs' := certs'.set j ((certs'.getD j []).drop 1)            -- first step of one derivation missing
    | 3 => certs' := certs'.set j (((certs'.getD j []).map (fun st => { st with fwd := !st.fwd })))  -- directions flipped
    | _ => certs' := certs'.set j (((certs'.getD j []).map (fun st => { st with σ := st.σ.map (fun t => tadd t (tlit 1)) })))  -- substitutions changed
    if moveOK2 c.p q' certs' then
      acceptedMut := acceptedMut + 1
      let (same, s3) := (sameDen c.p q' 30).run mseed
      mseed := s3
      if !same then acceptedBad := acceptedBad + 1
    else refused := refused + 1
  say s!"MUTANTS: tested {tested}, refused {refused}, still accepted {acceptedMut}, accepted but behavior DIFFERS {acceptedBad} (must be 0)"
  -- hostile: same shape, other expressions, random derivations
  let mut hAcc := 0
  let mut hBad := 0
  let mut hs : UInt64 := seed ^^^ 0xD1B54A32D192ED03
  let hostile := 100000
  for _ in [0:hostile] do
    let (c, s1) := (genClaim 3 2 4 40).run hs
    let (p2, s2) := (genProg 3 2).run s1
    hs := s2
    -- the genuine certificates attached to a DIFFERENT program
    if moveOK2 p2 c.q c.certs then
      hAcc := hAcc + 1
      let (same, s4) := (sameDen p2 c.q 30).run hs
      hs := s4
      if !same then hBad := hBad + 1
  say s!"HOSTILE (genuine derivations attached to a different program): {hostile}, accepted {hAcc}, accepted but behavior DIFFERS {hBad} (must be 0)"
  -- the whole-program symbolic check, to show why the part-by-part check is used for same-shape moves:
  -- compare a program with itself (always accepted, no derivation needed); only the symbolic running costs time
  say "WHOLE-PROGRAM symbolic check of a program against itself (blow-up of the symbolic cells):"
  let mut gseed : UInt64 := seed ^^^ 0xABCDEF
  for m in [4, 6, 8, 10] do
    let (pp, g2) := (genProg m 3).run gseed
    gseed := g2
    let t0 ← IO.monoNanosNow
    let ok := moveOK pp pp []
    let t1 ← IO.monoNanosNow
    let t2 ← IO.monoNanosNow
    let ok2 := moveOK2 pp pp (List.replicate m [])
    let t3 ← IO.monoNanosNow
    say s!"  {m} assignments: symbolic {(t1 - t0).toFloat / 1e6} ms (accepted: {ok}); part by part {(t3 - t2).toFloat / 1e6} ms (accepted: {ok2})"

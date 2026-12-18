import Obj
open Kernel World2 Loose M8 Bridge Obj

#print axioms Obj.wishOK_sound
#print axioms Obj.validD_sound
#print axioms Obj.moveRecS_sound
#print axioms Obj.moveS_sound
#print axioms Obj.unchanged_free
#print axioms Obj.seq_left_unchanged
#print axioms Obj.seq_right_unchanged
#print axioms Obj.move_valid
#print axioms Obj.reach_valid
#print axioms Obj.step_valid
#print axioms Obj.undo_valid
#print axioms Obj.redo_valid
#print axioms Obj.undo_step
#print axioms Obj.redo_undo_step
#print axioms Obj.search_built_valid
#print axioms Obj.no_built_when_impossible
#print axioms Obj.session_move
#print axioms Obj.session_move_last
#print axioms Obj.same_behavior
#print axioms Obj.every_run_same

namespace CO
-- the programs
def p1 : Cmd := .seq (.assign 5 (.add (.cell 0) (.cell 1))) (.assign 6 (.cell 2))
def q1 : Cmd := .seq (.assign 5 (.add (.cell 1) (.cell 0))) (.assign 6 (.cell 2))
def comm01 : Step Op := ⟨0, true, [tv 0, tv 1], []⟩
def cs1 : List Cert := [[comm01]]

-- accepted moves
example : moveOKS p1 q1 cs1 = true := by decide
example : moveOKS p1 p1 [] = true := by decide              -- unchanged: no certificate used
example : (moveRecS p1 q1 cs1).map List.length = some 0 := by decide         -- the one certificate is used up
example : (moveRecS p1 p1 []).map List.length = some 0 := by decide          -- unchanged parts use none

-- refused moves
example : moveOKS p1 q1 [] = false := by decide             -- no derivation, no move
example : moveOKS (.assign 5 (.lit 1)) (.assign 5 (.lit 2)) [[comm01]] = false := by decide  -- behavior changes
def racyP : Cmd := .par (.assign 2 (.add (.cell 2) (.lit 1))) (.assign 2 (.add (.cell 2) (.lit 1)))
example : (moveRecS racyP racyP []).isSome = true := by decide       -- identical, so the replay alone would pass...
example : moveOKS racyP racyP [] = false := by decide       -- ...and the race guard refuses it

-- wish checked inside
example : validD maxWish maxProg [] = true := by decide
example : validD maxWish wrongProg [] = false := by decide
example : validD maxWish sideEffect [] = false := by decide

-- a whole object, a move, undo, redo
theorem v0 : (Object.mk (holdsD maxWish) maxProg).valid := validD_sound (certs := []) (by decide)
def o0 : Object := ⟨holdsD maxWish, maxProg⟩
def h0 : Hist := ⟨[], o0, []⟩
def maxProg2 : Cmd := .ite (.lt (.cell 0) (.cell 1)) (.assign 2 (.cell 1)) (.assign 2 (.cell 0))
-- a move that is only a rewrite of an expression: swap sides of an addition inside a new program
def o1 : Object := ⟨holdsD [], p1⟩
def h1 : Hist := ⟨[], o1, []⟩
example : ((h1.step q1 cs1).map (fun h => h.now.prog)) = some q1 := by decide
example : ((h1.step q1 cs1).map (fun h => h.undo.now.prog)) = some p1 := by decide   -- undo gives the old program back
example : ((h1.step q1 cs1).map (fun h => h.undo.redo.now.prog)) = some q1 := by decide
example : ((h1.step q1 []).map (fun h => h.now.prog)) = none := by decide            -- refused move changes nothing

-- searching with fuel; proposers are untrusted
def tag : Verdict → Nat
  | .built _ => 0
  | .noProposal => 1
  | .outOfFuel => 2
def goalQ1 : Object → Bool := fun o => decide (o.prog = q1)
def goodProp : Proposer := fun _ _ => some (q1, cs1)
def garbage : Proposer := fun _ _ => some (.assign 5 (.lit 9), [[comm01]])   -- changes behavior
def silent : Proposer := fun _ _ => none
example : tag (search goodProp goalQ1 3 o1) = 0 := by decide
example : tag (search garbage goalQ1 3 o1) = 2 := by decide      -- every bad proposal refused, runs out of fuel
example : tag (search silent goalQ1 3 o1) = 1 := by decide       -- honest "no proposal"
example : tag (search goodProp goalQ1 0 o1) = 2 := by decide     -- zero fuel: honest "can't"
example : tag (search goodProp (fun _ => true) 0 o1) = 0 := by decide

-- the invalid move is refused for EVERY certificate list (a proof, not a test)
def pI : Cmd := .assign 5 (.add (.cell 4) (.lit 0))
def qI : Cmd := .assign 5 (.cell 4)
theorem pI_qI_differ : ∃ s, den pI s ≠ den qI s := by
  refine ⟨fun k => if k = 4 then 300 else 0, ?_⟩
  intro h
  have := congrFun h 5
  simp [pI, qI, den, upd, ev] at this
theorem obj_invalid_refused (certs : List Cert) : moveOKS pI qI certs = false := by
  cases hm : moveOKS pI qI certs
  · rfl
  · exfalso
    simp only [moveOKS, Bool.and_eq_true] at hm
    obtain ⟨rest, hr⟩ := Option.isSome_iff_exists.mp hm.2
    obtain ⟨s, hs⟩ := pI_qI_differ
    exact hs (moveRecS_sound _ _ _ _ hr s)
end CO
#print axioms CO.v0
#print axioms CO.obj_invalid_refused

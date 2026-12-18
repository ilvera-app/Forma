import InstPar
open Kernel World3 Loose TmLang Bridge3 M8 Inst8 Obj3 InstPar
-- R1: the reduction accepted with the associativity step the wrong way round
example : validD m8 w halves [(10, [st 1 true [tadd c0 c1, c2, c3]])] = true := by decide
-- R2: the shared-total version accepted
example : validD m8 w shared [] = true := by decide
-- R3: the parallel version accepted for a wish that does not allow the helper cells to change
example : validD m8 [.eqT 10 seqSum, .frame [10]] halves cert = true := by decide
-- R4: halves that read each other accepted
example : validD m8 w halvesReadEachOther cert = true := by decide
-- R5: same answer claimed in a HELPER cell (the two versions differ there)
example : ∀ s, den halves s 4 = den oneByOne s 4 := by
  intro s
  simp [halves, oneByOne, den, upd, M8.ev_var, M8.ev_add, m8_I]

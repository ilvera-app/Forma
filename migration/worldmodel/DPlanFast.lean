import DPlan3
import DPlanIdx
import Std.Data.HashSet
open Kernel World3 Loose TmLang Bridge3 Obj3 Plan3 DPlan3

namespace DPlan3
namespace PlanD
variable {Op V : Type} [BEq Op] [LawfulBEq Op] {K : Calc Op V}

/-- Same test as `indepB`, but the two cell lists are put into hash sets first, so one test costs
    (size of p + size of q) and not (size of p) times (size of q). -/
def indepFastB (p q : PlanD K) : Bool :=
  let rq : Std.HashSet Nat := Std.HashSet.ofList q.rdD
  let wq : Std.HashSet Nat := Std.HashSet.ofList q.wrD
  let rp : Std.HashSet Nat := Std.HashSet.ofList p.rdD
  p.wrD.all (fun k => !(rq.contains k) && !(wq.contains k)) && q.wrD.all (fun k => !(rp.contains k))

theorem indepFastB_eq (p q : PlanD K) : indepFastB p q = indepB p q := by
  simp only [indepFastB, indepB, Std.HashSet.contains_ofList]

/-- The same running check as `okD`, with the fast independence test. -/
def okFastD : PlanD K → Bool
  | hole .. => true
  | leaf w c certs => validD K w c certs
  | seq L A B p q cs => wishBeq p.wishD A && wishBeq q.wishD B && okFastD p && okFastD q && splitSeqFastD K L A B cs
  | par L A B p q cs => wishBeq p.wishD A && wishBeq q.wishD B && okFastD p && okFastD q && indepFastB p q && splitSeqFastD K L A B cs
  | ite L A B e p q cs => wishBeq p.wishD A && wishBeq q.wishD B && okFastD p && okFastD q && splitIteFastD K L A B e cs

/-- THE FAST CHECK GIVES EXACTLY THE SAME ANSWER AS THE SLOW ONE, for every plan. -/
theorem okFastD_eq : ∀ p : PlanD K, okFastD p = okD p
  | hole .. => rfl
  | leaf .. => rfl
  | seq L A B p q cs => by simp only [okFastD, okD, okFastD_eq p, okFastD_eq q, splitSeqFastD_eq]
  | par L A B p q cs => by simp only [okFastD, okD, okFastD_eq p, okFastD_eq q, indepFastB_eq, splitSeqFastD_eq]
  | ite L A B e p q cs => by simp only [okFastD, okD, okFastD_eq p, okFastD_eq q, splitIteFastD_eq]

end PlanD
end DPlan3

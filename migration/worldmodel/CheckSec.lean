import InstSec
open Kernel World3 Loose TmLang Bridge3 M8 Inst8 Obj3 Sec3 Cost3 InstSec
#print axioms Cost3.step_dec
#print axioms Cost3.stepsN_le
#print axioms Cost3.run_length_le
#print axioms Cost3.no_infinite_run
#print axioms Cost3.costOK_sound
#print axioms Sec3.noDep_sound
#print axioms Sec3.noDepCert_sound
#print axioms Sec3.every_run_secret_free
#print axioms InstSec.safe_ok
#print axioms InstSec.direct_refused
#print axioms InstSec.implicit_refused
#print axioms InstSec.masked_cert_ok
#print axioms InstSec.direct_really_leaks
#print axioms InstSec.implicit_really_leaks
#print axioms InstSec.both_every_run
#print axioms InstSec.three_run_bound

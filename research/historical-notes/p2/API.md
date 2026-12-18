# P2 API: one call, one answer

Question: "is this printed Rust the same as the lifted original, for the stated inputs?"

Python (from the gate):
```python
import sys; sys.path.insert(0, r'C:\Users\ilver\Desktop\AI\p2')
from api import verify
r = verify('compare-versions', 'isWildcard', r'C:\...\compare-versions__isWildcard.rs', bound=4)
# r = {'verdict': 'PROVEN'|'BOUNDED'|'REFUTED'|'UNKNOWN', 'bounds': str|None, 'counterexample': {...}|None, 'why': str|None, 'tests': {...}}
```
Command line: `python p2/api.py LIB NAME RUST_FILE [BOUND] [TYPES_CSV RET]`  (prints JSON; run with cwd anything; it needs about 1 to 150 s).

Meaning of the answer:
- PROVEN: no input of the printed types makes them differ (unbounded). The gate may call this "proved equal".
- BOUNDED: equal only inside `bounds` (loops at most BOUND iterations; or primitive inputs only). Not a full proof: show the bound.
- REFUTED: `counterexample` = real input, with the compiled Rust result and the real node result, which differ. The gate must reject.
- UNKNOWN: `why` says what is missing (unsupported construct or solver timeout). Not a pass.

Rules for the gate: only PROVEN passes without caveat. BOUNDED passes only with the bound shown. REFUTED and UNKNOWN never pass as proven.
Needs: the function is in p2/data/terms.json (the lifted set, 181 functions); the Rust is in the ty1 typed dialect (parameters f64, &[u16], bool, Option<f64>; result f64, S, bool, Option<S>, Result<..>). Other shapes answer UNKNOWN with the reason. `rustc` must be on PATH (the Rust is compiled to re-run counterexamples).
For a new function, TYPES_CSV is like `str,num` and RET is `num|str|bool|Option<str>`.
JS to JS (restructured version): `python p2run.py I` writes data/p2out/I.json (rs1 version + planted bugs).

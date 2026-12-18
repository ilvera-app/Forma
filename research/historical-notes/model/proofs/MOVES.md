# MOVES: proven laws as rewrite moves (M12)

Each row is a Lean theorem (name in column 2, proven, standard axioms only). A move can be applied to ANY sub-expressions put in its holes (theorem `EqM.inst_law`).
Pattern holes: a0, a1.. = inputs, k0.. = constants/parameters, f0.. = a lambda body (may use the bound variable). `*` = any element type.

| move | Lean theorem | pattern (left) | becomes (right) | direction | premise | also covers |
|---|---|---|---|---|---|---|
| M001 | `P.LAW0001` | `{a: k0, b: a0}.b` | `a0` | lhs->rhs | none |  |
| M002 | `P.LAW0002` | `{a: k0, b: a0}.b` | `mul(a0, 1)` | lhs->rhs | none |  |
| M003 | `P.LAW0003` | `{a: k0, b: a0}.b` | `div(a0, 1)` | lhs->rhs | none |  |
| M004 | `P.LAW0004` | `lcat(a0, lcat(a1, a2))` | `lcat(lcat(a0, a1), a2)` | both | none | LAW0110 |
| M005 | `P.LAW0005` | `lcat(lcat(lcat([], a0), a1), a2)` | `lcat(lcat(a0, a1), a2)` | lhs->rhs | none |  |
| M006 | `P.LAW0006` | `lcat(lcat(a0, a1), lcat([], a2))` | `lcat(lcat(a0, a1), a2)` | lhs->rhs | none |  |
| M007 | `P.LAW0007` | `lcat(lcat(lcat([], a0), a1), a2)` | `lcat(lcat(a0, a1), a2)` | lhs->rhs | none |  |
| M008 | `P.LAW0008` | `lcat(lcat(lcat(a0, []), a1), a2)` | `lcat(lcat(a0, a1), a2)` | lhs->rhs | none |  |
| M009 | `P.LAW0009` | `lcat(a0, lcat(a1, lcat([], a2)))` | `lcat(lcat(a0, a1), a2)` | lhs->rhs | none |  |
| M010 | `P.LAW0010` | `lcat(map(a0, e0 => e0), lcat(a1, a2))` | `lcat(lcat(a0, a1), a2)` | lhs->rhs | none |  |
| M011 | `P.LAW0011` | `lcat(lcat(a0, a1), lcat(a2, []))` | `lcat(lcat(a0, a1), a2)` | lhs->rhs | none |  |
| M012 | `P.LAW0012` | `lcat(lcat(a0, lcat([], a1)), a2)` | `lcat(lcat(a0, a1), a2)` | lhs->rhs | none |  |
| M013 | `P.LAW0013` | `lcat(lcat(a0, a1), lcat([], a2))` | `lcat(lcat(a0, a1), a2)` | lhs->rhs | none |  |
| M014 | `P.LAW0016` | `lcat(map(a0, e0 => {a: e0, b: k0}), [])` | `map(a0, e0 => {a: e0, b: k0})` | lhs->rhs | none |  |
| M015 | `P.LAW0017` | `lcat([], map(a0, e0 => {a: e0, b: k0}))` | `map(a0, e0 => {a: e0, b: k0})` | lhs->rhs | none |  |
| M016 | `P.LAW0019` | `{a: a0, b: k0}.a` | `{a: k0, b: a0}.b` | both | none |  |
| M017 | `P.LAW0020` | `lget([], k0, a0)` | `{a: k0, b: a0}.b` | rhs->lhs | none |  |
| M018 | `P.LAW0021` | `let v0 = {a: k0, b: a0}.a in a0` | `{a: k0, b: a0}.b` | lhs->rhs | none |  |
| M019 | `P.LAW0022` | `lget([a0], k0, a0)` | `{a: k0, b: a0}.b` | rhs->lhs | none |  |
| M020 | `P.LAW0023` | `lcat([], [{a: k0, b: a0}])` | `[{a: k0, b: a0}]` | lhs->rhs | none | LAW0027 |
| M021 | `P.LAW0024` | `lcat([{a: k0, b: a0}], [])` | `[{a: k0, b: a0}]` | lhs->rhs | none | LAW0028, LAW0047 |
| M022 | `P.LAW0025` | `map([a0], e0 => {a: k0, b: e0})` | `[{a: k0, b: a0}]` | lhs->rhs | none |  |
| M023 | `P.LAW0026` | `lcat(map(a0, e0 => sat(k0, e0)), [])` | `map(a0, e0 => sat(k0, e0))` | lhs->rhs | none |  |
| M024 | `P.LAW0029` | `map([a0], x2_0 => {a: x2_0, b: k0})` | `[{a: a0, b: k0}]` | lhs->rhs | none | LAW0076, LAW0077 |
| M025 | `P.LAW0030` | `let t0 = a0 in [{a: t0, b: k0}, {a: a1, b: k1}]` | `[{a: a0, b: k0}, {a: a1, b: k1}]` | lhs->rhs | none |  |
| M026 | `P.LAW0031` | `if(not(a0), {a: k1, b: a1}, {a: k0, b: a1})` | `if(a0, {a: k0, b: a1}, {a: k1, b: a1})` | lhs->rhs | none |  |
| M027 | `P.LAW0032` | `map(map(a0, e0 => slen(e0)), e0 => e0)` | `map(a0, e0 => slen(e0))` | lhs->rhs | none |  |
| M028 | `P.LAW0037` | `filter(a0, e0 => eq(e0, k0))` | `filter(a0, e0 => eq(k0, e0))` | both | none | LAW0043 |
| M029 | `P.LAW0038` | `if(lt(k0, a0), a2, a1)` | `if(le(a0, k0), a1, a2)` | both | none | LAW0052 |
| M030 | `P.LAW0039` | `if(le(a0, k0), a1, lcat(a2, []))` | `if(le(a0, k0), a1, a2)` | lhs->rhs | none |  |
| M031 | `P.LAW0040` | `if(le(a0, k0), lcat(a1, []), a2)` | `if(le(a0, k0), a1, a2)` | lhs->rhs | none |  |
| M032 | `P.LAW0041` | `if(not(le(a0, k0)), a2, a1)` | `if(le(a0, k0), a1, a2)` | lhs->rhs | none |  |
| M033 | `P.LAW0042` | `lcat(filter(a0, e0 => eq(e0, a1)), [])` | `filter(a0, e0 => eq(a1, e0))` | lhs->rhs | none |  |
| M034 | `P.LAW0045` | `map([if(a0, a1, {a: a2, b: k0}), a3], e0 => e0)` | `[if(a0, a1, {a: a2, b: k0}), a3]` | lhs->rhs | none |  |
| M035 | `P.LAW0046` | `[a0, let t0 = sat(k0, a1) in t0]` | `[a0, sat(k0, a1)]` | lhs->rhs | none |  |
| M036 | `P.LAW0049` | `div(floor(llen(a0)), a1)` | `div(llen(a0), a1)` | lhs->rhs | none |  |
| M037 | `P.LAW0051` | `div(floor(slen(a0)), a1)` | `div(slen(a0), a1)` | lhs->rhs | none |  |
| M038 | `P.LAW0053` | `if(le(a0, a1), a2, lcat([], a3))` | `if(le(a0, a1), a2, a3)` | lhs->rhs | none |  |
| M039 | `P.LAW0054` | `if(a0, lcat(a1, []), lcat(a2, a3))` | `if(a0, a1, lcat(a2, a3))` | lhs->rhs | none |  |
| M040 | `P.LAW0055` | `if(a0, lcat([], a1), lcat(a2, a3))` | `if(a0, a1, lcat(a2, a3))` | lhs->rhs | none |  |
| M041 | `P.LAW0056` | `if(not(a0), lcat(a2, a3), a1)` | `if(a0, a1, lcat(a2, a3))` | lhs->rhs | none |  |
| M042 | `P.LAW0057` | `if(not(a0), lcat(lcat(a2, []), a3), a1)` | `if(a0, a1, lcat(a2, a3))` | lhs->rhs | none |  |
| M043 | `P.LAW0058` | `floor(neg(floor(a0)))` | `neg(floor(a0))` | lhs->rhs | none |  |
| M044 | `P.LAW0059` | `add(a2, add(a0, a1))` | `add(add(a0, a1), a2)` | both | none | LAW0083 |
| M045 | `P.LAW0060` | `mul(a0, neg(a1))` | `mul(neg(a0), a1)` | both | none | LAW0080 |
| M046 | `P.LAW0061` | `lcat(lcat([], a0), [a1, a2])` | `lcat(a0, [a1, a2])` | lhs->rhs | none |  |
| M047 | `P.LAW0062` | `lcat(a0, [a1, let t0 = a2 in t0])` | `lcat(a0, [a1, a2])` | lhs->rhs | none |  |
| M048 | `P.LAW0063` | `lcat(lcat([], [a0]), a1)` | `lcat([a0], a1)` | lhs->rhs | none |  |
| M049 | `P.LAW0064` | `{a: k0, b: {a: k1, b: a0}.b}.b` | `a0` | lhs->rhs | none |  |
| M050 | `P.LAW0065` | `{a: k0, b: {a: k0, b: a0}.b}.b` | `a0` | lhs->rhs | none |  |
| M051 | `P.LAW0066` | `neg(floor(neg(slen(a0))))` | `slen(a0)` | lhs->rhs | none |  |
| M052 | `P.LAW0067` | `neg(neg(slen(a0)))` | `slen(a0)` | lhs->rhs | none |  |
| M053 | `P.LAW0068` | `neg(floor(neg(floor(a0))))` | `floor(a0)` | lhs->rhs | none |  |
| M054 | `P.LAW0069` | `neg(neg(floor(a0)))` | `floor(a0)` | lhs->rhs | none |  |
| M055 | `P.LAW0070` | `neg(mul(neg(a0), a1))` | `mul(a0, a1)` | lhs->rhs | none |  |
| M056 | `P.LAW0071` | `not(not(le(a0, a1)))` | `le(a0, a1)` | lhs->rhs | none |  |
| M057 | `P.LAW0072` | `mul(neg(neg(a1)), a0)` | `mul(a0, a1)` | lhs->rhs | none |  |
| M058 | `P.LAW0073` | `mul(neg(a0), neg(a1))` | `mul(a0, a1)` | lhs->rhs | none |  |
| M059 | `P.LAW0074` | `{a: floor(slen(a0)), b: a1}` | `{a: slen(a0), b: a1}` | lhs->rhs | none |  |
| M060 | `P.LAW0075` | `neg(floor(slen(a0)))` | `neg(slen(a0))` | lhs->rhs | none |  |
| M061 | `P.LAW0078` | `neg(neg(a0))` | `a0` | lhs->rhs | none |  |
| M062 | `P.LAW0084` | `neg(mul(a0, a1))` | `mul(neg(a0), a1)` | both | none |  |
| M063 | `P.LAW0086` | `not(not(a0))` | `a0` | lhs->rhs | none |  |
| M064 | `P.LAW0104` | `and(and(a0, a1), a2)` | `and(a0, and(a1, a2))` | both | none |  |
| M065 | `P.LAW0106` | `or(or(a0, a1), a2)` | `or(a0, or(a1, a2))` | both | none |  |
| M066 | `P.LAW0108` | `cat(cat(a0, a1), a2)` | `cat(a0, cat(a1, a2))` | both | none |  |
| G001 | `P.lcat_nil_l` | `lcat([], a)` | `a` | lhs->rhs | none |  |
| G002 | `P.lcat_nil_r` | `lcat(a, [])` | `a` | lhs->rhs | none |  |
| G003 | `P.lcat_assoc` | `lcat(lcat(a,b),c)` | `lcat(a,lcat(b,c))` | both | none |  |
| G004 | `P.map_nil` | `map([], f)` | `[]` | lhs->rhs | none |  |
| G005 | `P.filter_nil` | `filter([], p)` | `[]` | lhs->rhs | none |  |
| G006 | `P.fold_nil` | `fold([], i, f)` | `i` | lhs->rhs | none |  |
| G007 | `P.map_lcat_e` | `map(lcat(a,b), f)` | `lcat(map(a,f), map(b,f))` | lhs->rhs | none |  |
| G008 | `P.filter_lcat` | `filter(lcat(a,b), p)` | `lcat(filter(a,p), filter(b,p))` | lhs->rhs | none |  |
| G009 | `P.fold_lcat` | `fold(lcat(a,b), i, f)` | `fold(b, fold(a, i, f), f)` | lhs->rhs | none |  |
| G010 | `P.filter_filter_e` | `filter(filter(a,p),q)` | `filter(a, p and q)` | lhs->rhs | none |  |
| G011 | `P.getA_mkRec` | `{a: x, b: y}.a` | `x` | lhs->rhs | none |  |
| G012 | `P.getB_mkRec` | `{a: x, b: y}.b` | `y` | lhs->rhs | none |  |
| G013 | `P.mkRec_eta` | `{a: r.a, b: r.b}` | `r` | lhs->rhs | none |  |
| G014 | `P.mkRec_ite` | `if c then {a: x, b: y} else {a: x2, b: y}` | `{a: if c then x else x2, b: y}` | both | none |  |
| G015 | `P.ite_not` | `if not c then a else b` | `if c then b else a` | lhs->rhs | none |  |
| G016 | `P.lget_nil` | `lget([], i, d)` | `d` | lhs->rhs | none |  |
| G017 | `P.llen_map_e` | `llen(map(a, f))` | `llen(a)` | lhs->rhs | none |  |
| G018 | `P.llen_lcat_e` | `llen(lcat(a,b))` | `llen(a) + llen(b)   [needs: result shorter than 2^53]` | lhs->rhs | Small: lengths < 2^53 |  |

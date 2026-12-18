# MOVES18: the new proven moves (each = a Lean theorem; checked by check.py)

kind: mined-gap-* = from places where a spec and a built program differ; mined-ruler = enumerated small terms with equal behaviour that occur in real code; hand = M18Lib theorems asked for by innov E89; seed = templates proposed after reading the gap list (Lean decides).
premise: none = all values; small = lengths < 2^53 (true for every JS string/array); nn = the holes must be numbers that can never be NaN.

| id | theorem | rule | premise | kind |
|---|---|---|---|---|
| N001 | `P.K00010` | `lget(list({"rec": [["a", "num"], ["b", "str"]]}, rec([["a", ["var", "#h0"]], ["b", ["var", "#h1"]]])), a0, rec([["a", ["lit", 10]], ["b", ["var", "#h1"]]]))  =  rec([["a", ["lget", ["list", "num", ["var", "#h0"]], ["var", "#h0"], ["lit", 10]]], ["b", ["var", "#h1"]]])` | none | mined-gap-vars |
| N002 | `P.K00018` | `lcat(list("str", sat(" ", a0)), list("str", sat("-", a0)))  =  list("str", sat(" ", a0), sat("-", a0))` | none | mined-gap-vars |
| N003 | `P.K00019` | `lcat(list("str", a0), list("str", a1))  =  list("str", a0, a1)` | none | mined-gap-common |
| N004 | `P.K00022` | `div(a0, 1)  =  a0` | none | mined-ruler |
| N005 | `P.K00024` | `if(a0, a1, a1)  =  a1` | none | mined-ruler |
| N006 | `P.K00025` | `cat(a0, "")  =  a0` | none | mined-ruler |
| N007 | `P.K00026` | `cat("", a0)  =  a0` | none | mined-ruler |
| N008 | `P.K00028` | `and(true, a0)  =  a0` | none | mined-ruler |
| N009 | `P.K00029` | `or(a0, false)  =  a0` | none | mined-ruler |
| N010 | `P.K00030` | `lcat(a0, list("num"))  =  a0` | none | mined-ruler |
| N011 | `P.K00031` | `lcat(list("num"), a0)  =  a0` | none | mined-ruler |
| N012 | `P.K00032` | `if(false, list("num"), a0)  =  a0` | none | mined-ruler |
| N013 | `P.K00043` | `floor(floor(a0))  =  floor(a0)` | none | mined-ruler |
| N014 | `P.K00045` | `if(a0, false, true)  =  not(a0)` | none | mined-ruler |
| N015 | `P.K00046` | `lcat(list("num"), list("num", a0))  =  list("num", a0)` | none | mined-ruler |
| N016 | `P.K00047` | `lcat(list("num", a0), list("num"))  =  list("num", a0)` | none | mined-ruler |
| N017 | `P.K00051` | `neg(neg(add(a0, a1)))  =  add(a0, a1)` | none | mined-ruler |
| N018 | `P.K00064` | `cat(cat(a0, a0), "")  =  cat(a0, a0)` | none | mined-ruler |
| N019 | `P.K00065` | `cat("", cat(a0, a1))  =  cat(a0, a1)` | none | mined-ruler |
| N020 | `P.K00066` | `cat(cat(a0, a1), "")  =  cat(a0, a1)` | none | mined-ruler |
| N021 | `P.K00067` | `cat("", cat("a", a0))  =  cat("a", a0)` | none | mined-ruler |
| N022 | `P.K00068` | `cat(sat(a0, a1), "")  =  sat(a0, a1)` | none | mined-ruler |
| N023 | `P.K00071` | `cat(sat("a", a0), "")  =  sat("a", a0)` | none | mined-ruler |
| N024 | `P.K00073` | `sat(sat("-", a0), a0)  =  sat("-", a0)` | none | mined-ruler |
| N025 | `P.K00074` | `not(not(lt(a0, a1)))  =  lt(a0, a1)` | none | mined-ruler |
| N026 | `P.K00075` | `or(lt(a0, a1), false)  =  lt(a0, a1)` | none | mined-ruler |
| N027 | `P.K00079` | `and(true, lt("-", a0))  =  lt("-", a0)` | none | mined-ruler |
| N028 | `P.K00081` | `or(le(a0, a1), false)  =  le(a0, a1)` | none | mined-ruler |
| N029 | `P.K00083` | `not(not(le(0.5, a0)))  =  le(0.5, a0)` | none | mined-ruler |
| N030 | `P.K00085` | `and(true, le(a0, "a"))  =  le(a0, "a")` | none | mined-ruler |
| N031 | `P.K00086` | `and(true, eq(a0, a1))  =  eq(a0, a1)` | none | mined-ruler |
| N032 | `P.K00087` | `and(true, eq(a0, 0))  =  eq(a0, 0)` | none | mined-ruler |
| N033 | `P.K00088` | `lcat(list("num"), lcat(a0, a1))  =  lcat(a0, a1)` | none | mined-ruler |
| N034 | `P.K00089` | `lcat(lcat(a0, a1), list("num"))  =  lcat(a0, a1)` | none | mined-ruler |
| N035 | `P.K00090` | `lcat(list("num", floor(a0)), list("num"))  =  list("num", floor(a0))` | none | mined-ruler |
| N036 | `P.K00097` | `floor(floor(sub(a0, a1)))  =  floor(sub(a0, a1))` | none | mined-ruler |
| N037 | `P.K00098` | `floor(floor(sub(a0, 10)))  =  floor(sub(a0, 10))` | none | mined-ruler |
| N038 | `P.S00001` | `map(a0, "x", x)  =  a0` | none | seed |
| N039 | `P.S00002` | `filter(a0, "x", true)  =  a0` | none | seed |
| N040 | `P.S00003` | `filter(a0, "x", false)  =  list("num")` | none | seed |
| N041 | `P.S00004` | `lcat(list("num", a0), list("num", a1))  =  list("num", a0, a1)` | none | seed |
| N042 | `P.S00005` | `lcat(list("num", a0), list("num", a1, a2))  =  list("num", a0, a1, a2)` | none | seed |
| N043 | `P.S00006` | `lcat(list("num", a0, a1), list("num", a2))  =  list("num", a0, a1, a2)` | none | seed |
| N044 | `P.S00007` | `lcat(list("num", a0, a1), list("num", a2, a3))  =  list("num", a0, a1, a2, a3)` | none | seed |
| N045 | `P.S00008` | `lcat(list("num", a0), list("num", a1, a2, a3))  =  list("num", a0, a1, a2, a3)` | none | seed |
| N046 | `P.S00009` | `lcat(list("num", a0, a1, a2), list("num", a3))  =  list("num", a0, a1, a2, a3)` | none | seed |
| N047 | `P.S00010` | `if(a0, list("num", a1), list("num", a2))  =  list("num", if(a0, a1, a2))` | none | seed |
| N048 | `P.S00011` | `if(a0, list("num", a1, a2), list("num", a3, a4))  =  list("num", if(a0, a1, a3), if(a0, a2, a4))` | none | seed |
| N049 | `P.S00012` | `if(a0, list("num", a1, a2, a3), list("num", a4, a5, a6))  =  list("num", if(a0, a1, a4), if(a0, a2, a5), if(a0, a3, a6))` | none | seed |
| N050 | `P.S00013` | `lcat(if(a0, a1, a2), a3)  =  if(a0, lcat(a1, a3), lcat(a2, a3))` | none | seed |
| N051 | `P.S00014` | `lcat(a3, if(a0, a1, a2))  =  if(a0, lcat(a3, a1), lcat(a3, a2))` | none | seed |
| N052 | `P.S00017` | `filter(a0, "x", false)  =  list("str")` | none | seed |
| N053 | `P.S00019` | `lcat(list("str", a0), list("str", a1, a2))  =  list("str", a0, a1, a2)` | none | seed |
| N054 | `P.S00020` | `lcat(list("str", a0, a1), list("str", a2))  =  list("str", a0, a1, a2)` | none | seed |
| N055 | `P.S00021` | `lcat(list("str", a0, a1), list("str", a2, a3))  =  list("str", a0, a1, a2, a3)` | none | seed |
| N056 | `P.S00022` | `lcat(list("str", a0), list("str", a1, a2, a3))  =  list("str", a0, a1, a2, a3)` | none | seed |
| N057 | `P.S00023` | `lcat(list("str", a0, a1, a2), list("str", a3))  =  list("str", a0, a1, a2, a3)` | none | seed |
| N058 | `P.S00024` | `if(a0, list("str", a1), list("str", a2))  =  list("str", if(a0, a1, a2))` | none | seed |
| N059 | `P.S00025` | `if(a0, list("str", a1, a2), list("str", a3, a4))  =  list("str", if(a0, a1, a3), if(a0, a2, a4))` | none | seed |
| N060 | `P.S00026` | `if(a0, list("str", a1, a2, a3), list("str", a4, a5, a6))  =  list("str", if(a0, a1, a4), if(a0, a2, a5), if(a0, a3, a6))` | none | seed |
| N061 | `P.S00031` | `filter(a0, "x", false)  =  list("bool")` | none | seed |
| N062 | `P.S00032` | `lcat(list("bool", a0), list("bool", a1))  =  list("bool", a0, a1)` | none | seed |
| N063 | `P.S00033` | `lcat(list("bool", a0), list("bool", a1, a2))  =  list("bool", a0, a1, a2)` | none | seed |
| N064 | `P.S00034` | `lcat(list("bool", a0, a1), list("bool", a2))  =  list("bool", a0, a1, a2)` | none | seed |
| N065 | `P.S00035` | `lcat(list("bool", a0, a1), list("bool", a2, a3))  =  list("bool", a0, a1, a2, a3)` | none | seed |
| N066 | `P.S00036` | `lcat(list("bool", a0), list("bool", a1, a2, a3))  =  list("bool", a0, a1, a2, a3)` | none | seed |
| N067 | `P.S00037` | `lcat(list("bool", a0, a1, a2), list("bool", a3))  =  list("bool", a0, a1, a2, a3)` | none | seed |
| N068 | `P.S00038` | `if(a0, list("bool", a1), list("bool", a2))  =  list("bool", if(a0, a1, a2))` | none | seed |
| N069 | `P.S00039` | `if(a0, list("bool", a1, a2), list("bool", a3, a4))  =  list("bool", if(a0, a1, a3), if(a0, a2, a4))` | none | seed |
| N070 | `P.S00040` | `if(a0, list("bool", a1, a2, a3), list("bool", a4, a5, a6))  =  list("bool", if(a0, a1, a4), if(a0, a2, a5), if(a0, a3, a6))` | none | seed |
| N071 | `P.S00045` | `filter(a0, "x", false)  =  list({"rec": [["a", "num"], ["b", "str"]]})` | none | seed |
| N072 | `P.S00046` | `lcat(list({"rec": [["a", "num"], ["b", "str"]]}, a0), list({"rec": [["a", "num"], ["b", "str"]]}, a1))  =  list({"rec": [["a", "num"], ["b", "str"]]}, a0, a1)` | none | seed |
| N073 | `P.S00047` | `lcat(list({"rec": [["a", "num"], ["b", "str"]]}, a0), list({"rec": [["a", "num"], ["b", "str"]]}, a1, a2))  =  list({"rec": [["a", "num"], ["b", "str"]]}, a0, a1, a2)` | none | seed |
| N074 | `P.S00048` | `lcat(list({"rec": [["a", "num"], ["b", "str"]]}, a0, a1), list({"rec": [["a", "num"], ["b", "str"]]}, a2))  =  list({"rec": [["a", "num"], ["b", "str"]]}, a0, a1, a2)` | none | seed |
| N075 | `P.S00049` | `lcat(list({"rec": [["a", "num"], ["b", "str"]]}, a0, a1), list({"rec": [["a", "num"], ["b", "str"]]}, a2, a3))  =  list({"rec": [["a", "num"], ["b", "str"]]}, a0, a1, a2, a3)` | none | seed |
| N076 | `P.S00050` | `lcat(list({"rec": [["a", "num"], ["b", "str"]]}, a0), list({"rec": [["a", "num"], ["b", "str"]]}, a1, a2, a3))  =  list({"rec": [["a", "num"], ["b", "str"]]}, a0, a1, a2, a3)` | none | seed |
| N077 | `P.S00051` | `lcat(list({"rec": [["a", "num"], ["b", "str"]]}, a0, a1, a2), list({"rec": [["a", "num"], ["b", "str"]]}, a3))  =  list({"rec": [["a", "num"], ["b", "str"]]}, a0, a1, a2, a3)` | none | seed |
| N078 | `P.S00052` | `if(a0, list({"rec": [["a", "num"], ["b", "str"]]}, a1), list({"rec": [["a", "num"], ["b", "str"]]}, a2))  =  list({"rec": [["a", "num"], ["b", "str"]]}, if(a0, a1, a2))` | none | seed |
| N079 | `P.S00053` | `if(a0, list({"rec": [["a", "num"], ["b", "str"]]}, a1, a2), list({"rec": [["a", "num"], ["b", "str"]]}, a3, a4))  =  list({"rec": [["a", "num"], ["b", "str"]]}, if(a0, a1, a3), if(a0, a2, a4))` | none | seed |
| N080 | `P.S00054` | `if(a0, list({"rec": [["a", "num"], ["b", "str"]]}, a1, a2, a3), list({"rec": [["a", "num"], ["b", "str"]]}, a4, a5, a6))  =  list({"rec": [["a", "num"], ["b", "str"]]}, if(a0, a1, a4), if(a0, a2, a5), if(a0, a3, a6))` | none | seed |
| N081 | `P.S00057` | `if(a0, rec([["a", ["var", "#h1"]], ["b", ["var", "#h2"]]]), rec([["a", ["var", "#h3"]], ["b", ["var", "#h4"]]]))  =  rec([["a", ["if", ["var", "#h0"], ["var", "#h1"], ["var", "#h3"]]], ["b", ["if", ["var", "#h0"], ["var", "#h2"], ["var", "#h4"]]]])` | none | seed |
| N082 | `P.S00059` | `if(true, a0, a1)  =  a0` | none | seed |
| N083 | `P.S00060` | `if(false, a0, a1)  =  a1` | none | seed |
| N084 | `P.S00067` | `eq(a0, a0)  =  true` | none | seed |
| N085 | `P.S00068` | `and(a0, a0)  =  a0` | none | seed |
| N086 | `P.S00069` | `or(a0, a0)  =  a0` | none | seed |
| N087 | `P.S00070` | `and(a0, false)  =  false` | none | seed |
| N088 | `P.S00071` | `or(a0, true)  =  true` | none | seed |
| N089 | `P.m18_str_not_le` | `not(le(a0, a1))  =  lt(a1, a0)   [text order is total: not(a<=b) = (b<a)]` | none | hand |
| N090 | `P.m18_str_not_lt` | `not(lt(a0, a1))  =  le(a1, a0)   [text order is total: not(a<b) = (b<=a)]` | none | hand |
| N091 | `P.m18_num_not_le_nn` | `not(le(a0, a1))  =  lt(a1, a0)   [numbers that are never NaN (lengths, finite literals): not(a<=b) = (b<a). FALSE for NaN.]` | nn | hand |
| N092 | `P.m18_num_not_lt_nn` | `not(lt(a0, a1))  =  le(a1, a0)   [same, for <]` | nn | hand |
| N093 | `P.m18_eq_empty_slen` | `eq(slen(a0), 0)  =  eq("", a0)   [slen(a) = 0 iff a is the empty text (lengths < 2^53, true for every JS string)]` | small | hand |
| N094 | `P.m18_div2_mul_half` | `div(a0, 2)  =  mul(a0, 0.5)   [a/2 and a*0.5 are the same exact value rounded once]` | none | hand |
| N095 | `P.m18_map_id` | `map(a0, "x", x)  =  a0   [map(l, x => x) = l  (any element type)]` | none | seed |
| N096 | `P.m18_filter_true` | `filter(a0, "x", true)  =  a0   [filter(l, x => true) = l]` | none | seed |
| N097 | `P.m18_ite_true` | `if(true, a0, a1)  =  a0   [if true then a else b = a]` | none | seed |
| N098 | `P.m18_ite_false` | `if(false, a0, a1)  =  a1   [if false then a else b = b]` | none | seed |
| N099 | `P.m18_ite_same` | `if(a0, a1, a1)  =  a1   [if c then a else a = a]` | none | seed |
| N100 | `P.m18_llen_one` | `llen(list("*", a0))  =  1   [length of a one-item list is 1]` | none | seed |
| N101 | `P.m18_llen_two` | `llen(list("*", a0, a1))  =  2   [length of a two-item list is 2]` | none | seed |

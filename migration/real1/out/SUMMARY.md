## Classes (180 functions)
| class | count | share |
|---|---|---|
| built (and right: 0 mismatches) | 175 | 97.2% |
| WRONG | 0 | 0.0% |
| can't | 5 | 2.8% |

## Can't reasons (ranked)
| reason | functions |
|---|---|
| size: needs more than 8 nodes (builder reaches 8) | 5 |

## Every can't, with size and parts
| id | repo | source (short) | reason |
|---|---|---|---|
| 6 | date-fns | export function isLeapYearIndex(year: number): boolean { return year % | size: needs 19 nodes (builder reaches 8); parts: ite cmp!== bin% cmp=== | ms 142093
| 12 | date-fns | function isLeapYearIndex(year: number): boolean { return year % 400 == | size: needs 19 nodes (builder reaches 8); parts: ite cmp!== bin% cmp=== | ms 105014
| 13 | date-fns | function validateWeekDate(_year: number, week: number, day: number): b | size: needs 18 nodes (builder reaches 8); parts: ite cmp<= cmp>= | ms 76295
| 14 | date-fns | function validateTime( hours: number, minutes: number, seconds: number | size: needs 40 nodes (builder reaches 8); parts: ite cmp=== cmp< cmp>= | ms 69486
| 105 | date-fns | function special(number: number): boolean { return number % 10 === 0 / | size: needs 15 nodes (builder reaches 8); parts: ite cmp< cmp> cmp=== bin% | ms 63405

## Built: structure and proof
built 175: same text as the original (core form) 12; different structure 163 (of these use a call to another rebuilt function: 161)
prover verdicts on built: {"PROVEN-EQUAL":174,"UNKNOWN":1}  proven share 99.4%
different structure, by kind: {"other shape":2,"uses a rebuilt function (call)":161}

## Time
mean READ+REBUILD per function: all 3.06 s; built 0.54 s; can't 91.26 s; total 9.2 min
queries to the old code: mean 6070 per function (READ scans included)
tier that built it: {"tier 1":172,"tier 3":2,"tier 2":1}

## Check
functions checked 175; cases per language 508187; mismatches: JavaScript 0, Python 0, core evaluator 0; min cases per function 2218

## Must-fail control
mutants 45; truly different (prover + confirmed witness) 45; caught by check inputs 42; missed 3; equivalent mutants (prover) 0; unknown 0
MISSED {"id":15,"mutant":"[\"lt\",[\"lit\",1],[\"div\",[\"lit\",58.00000000000001],[\"call\",9,[\"var\",\"p1\"]]]]","witness":"{\"$num\":\"NaN\"} ; 59"}
MISSED {"id":15,"mutant":"[\"lt\",[\"lit\",1],[\"div\",[\"lit\",60.00000000000001],[\"call\",9,[\"var\",\"p1\"]]]]","witness":"{\"$num\":\"NaN\"} ; 60"}
MISSED {"id":15,"mutant":"[\"lt\",[\"lit\",1],[\"div\",[\"lit\",60.00000000000001],[\"call\",9,[\"var\",\"p1\"]]]]","witness":"{\"$num\":\"NaN\"} ; 60"}

## Gap list over all 8,435 real functions (metadata of slice/coverage_all.json, NOT rebuilt)
all 8435; in the 180 180 (2.1%); outside 8255
| first blocking reason | functions | share of all |
|---|---|---|
| param:object | 2190 | 26.0% |
| param:dynamic | 1653 | 19.6% |
| param:string | 982 | 11.6% |
| param:mixed | 553 | 6.6% |
| ret:nullish | 533 | 6.3% |
| ret:object | 458 | 5.4% |
| ret:dynamic | 441 | 5.2% |
| param:generic | 302 | 3.6% |
| param:array | 214 | 2.5% |
| param:function | 163 | 1.9% |
| param:other | 141 | 1.7% |
| ret:function | 122 | 1.4% |
| ret:string | 115 | 1.4% |
| funcvalue | 68 | 0.8% |
functions touched by each blocking part (a function can have several): outer 6185, object 6113, prop 5777, funcvalue 5567, string 4632, dynamic 4326, methodcall 4265, callouter 3421, param:object 2844, array 2023, ret:object 2018, no-params 1777, ret:dynamic 1767, param:dynamic 1757

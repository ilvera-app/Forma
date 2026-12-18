| construct family | functions that use it (of 181) | old language could express all its uses |
|---|---|---|
| calls to other functions / module constants | 118 | 118 of 118 |
| objects as values | 80 | 38 of 80 |
| string methods | 66 | 55 of 66 |
| Math / JSON / Date / number | 65 | 20 of 65 |
| loose equality / coercion | 52 | 28 of 52 |
| closures / lambdas | 46 | 1 of 46 |
| general loops, break/continue | 32 | 0 of 32 |
| regex | 26 | 0 of 26 |
| try / throw | 24 | 20 of 24 |
| array mutation | 19 | 0 of 19 |
| bit ops | 12 | 0 of 12 |
| dependency black box (bn.js, buffer-pipe) | 9 | 0 of 9 |

| single construct (top 40) | functions |
|---|---|
| ctl.return | 167 |
| ctl.if | 91 |
| op.plus | 83 |
| call.other-fn | 82 |
| op.strict-eq | 78 |
| op.logical | 74 |
| assign.local | 69 |
| ref.module-const | 69 |
| obj.computed-member | 55 |
| op.typeof | 39 |
| op.incdec | 38 |
| op.neg | 38 |
| arr.literal | 36 |
| obj.literal | 33 |
| op.not | 33 |
| op.ternary | 31 |
| loop.while | 25 |
| op.compound-assign | 25 |
| assign.member | 24 |
| loop.for | 23 |
| call.method.slice | 21 |
| err.throw | 20 |
| op.loose-eq | 18 |
| regex.literal | 18 |
| call.local-fn | 16 |
| call.method.charCodeAt | 14 |
| ref.other-fn-value | 13 |
| new.Error | 13 |
| call.method.push | 13 |
| call.method.substring | 11 |
| call.method.join | 11 |
| call.method.split | 10 |
| ctl.break | 10 |
| closure.function-expr | 9 |
| str.template | 9 |
| call.method.replace | 9 |
| bit.& | 9 |
| call.method.indexOf | 9 |
| call.free-cos | 9 |
| call.method.match | 8 |

Before (old language, upper bound by construct census): 49 of 181
After, every construct expressible: 181 of 181
After, lifted + 0 mismatches vs node: 181 of 181

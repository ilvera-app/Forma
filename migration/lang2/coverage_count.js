'use strict';
// COVERAGE_COUNT (lang2): how many of the 8,435 real functions in tsmeasure/cov_all.json fit, before and after Math calls.
// Only the saved metadata is used (the repos are not on disk): sig (parameter kinds), ret (return kind), flags (features seen by tsmeasure/tools/coverage.js).
// How coverage.js flags a call Math.floor(x): 'math' (call on Math), 'funcvalue' (the callee Math.floor has a function type), 'object' (the name Math has an object type).
// BEFORE: >= 1 parameter, all number/boolean, return number/boolean, flags only from {div, mod, floatlit}   (what the old lifter handles).
// AFTER (upper bound): same, flags only from {div, mod, floatlit, math, funcvalue, object}, and math/funcvalue/object either all absent or all present.
//   Upper bound because 'math' also means Math.pow/log/random/PI-calls, isNaN, parseInt, Number(...), and 'object'/'funcvalue' could have other causes.
const all = require((process.env.FORMA_MIGRATION_ROOT + '/tsmeasure/cov_all.json'));
const isNB = t => t === 'number' || t === 'boolean';
const sub = (fl, ok) => fl.every(f => ok.has(f));
const B = new Set(['div', 'mod', 'floatlit']);
const A = new Set([...B, 'math', 'funcvalue', 'object']);
const mathTriple = fl => { const n = ['math', 'funcvalue', 'object'].filter(f => fl.includes(f)).length; return n === 0 || n === 3; };
function count(minParams) {
  const nb = all.filter(x => x.sig.length >= minParams && x.sig.every(isNB) && isNB(x.ret));
  const before = nb.filter(x => sub(x.flags, B));
  const after = nb.filter(x => sub(x.flags, A) && mathTriple(x.flags));
  return { nb, before, after };
}
console.log('functions in cov_all.json', all.length);
for (const mp of [1, 0]) {
  const { nb, before, after } = count(mp);
  console.log(`\nparameters >= ${mp}: number/boolean signature ${nb.length} | fit BEFORE ${before.length} (${(100 * before.length / all.length).toFixed(2)}%) | fit AFTER at most ${after.length} (${(100 * after.length / all.length).toFixed(2)}%) | new ${after.length - before.length}`);
  for (const x of after.filter(x => !before.includes(x))) console.log('   new:', x.repo, x.file + ':' + x.start, x.name, JSON.stringify(x.sig), '->', x.ret, x.flags.join(','));
}
// what else blocks the number/boolean functions that use Math
const nbm = all.filter(x => x.sig.length >= 1 && x.sig.every(isNB) && isNB(x.ret) && x.flags.includes('math'));
const extra = {};
for (const x of nbm) for (const f of x.flags) if (!A.has(f)) extra[f] = (extra[f] || 0) + 1;
console.log(`\nnumber/boolean functions (>=1 parameter) that use 'math': ${nbm.length}; other blocking features among them:`, JSON.stringify(extra));
const anyMath = all.filter(x => x.flags.includes('math')).length;
console.log(`all functions with 'math': ${anyMath}; of these, with math as the ONLY blocker besides funcvalue/object/div/mod/floatlit (any signature): ${all.filter(x => x.flags.includes('math') && sub(x.flags, A)).length}`);

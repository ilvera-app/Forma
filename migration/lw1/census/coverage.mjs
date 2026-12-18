// Census table + coverage before/after. Reads out/census.json (constructs per function), out/funcs.json (LW1 vs node), out/rust_results.json, out/cases.json.
// writes out/coverage.json and out/CENSUS.md
import { readFileSync, writeFileSync, existsSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
const here = dirname(fileURLToPath(import.meta.url)); const O = join(here, '..', 'out');
const census = JSON.parse(readFileSync(join(O, 'census.json'), 'utf8'));
const funcs = existsSync(join(O, 'funcs.json')) ? JSON.parse(readFileSync(join(O, 'funcs.json'), 'utf8')) : [];
const rust = existsSync(join(O, 'rust_results.json')) ? JSON.parse(readFileSync(join(O, 'rust_results.json'), 'utf8')) : [];
const key = (r) => r.lib + '|' + r.file + '|' + r.name;
const fMap = new Map(); funcs.forEach((r, i) => fMap.set(key(r) + '|' + (fMap.has(key(r)) ? 2 : 1), r));
// ---- families
const FAM = [
  ['regex', (t) => /^(regex\.|call\.regex\.|call\.method\.(match|matchAll|test|exec|search)$|call\.module-object\.(test|exec)$|new\.RegExp$|call\.RegExp$)/.test(t)],
  ['string methods', (t) => /^(call\.method\.(charAt|charCodeAt|codePointAt|substring|substr|slice|toLowerCase|toUpperCase|trim|split|replace|replaceAll|repeat|padStart|padEnd|indexOf|includes|concat|join|toString|toFixed)|call\.String(\.fromCharCode)?|str\.template|call\.module-object\.(charAt|slice|indexOf|join))$/.test(t)],
  ['objects as values', (t) => /^(obj\.|assign\.member|spread\.object|destructure\.|op\.in$|call\.Object\.|new\.NullObject|call\.module-object\.call|optchain|op\.nullish)/.test(t)],
  ['closures / lambdas', (t) => /^(closure\.|call\.local-fn|ref\.other-fn-value|call\.fn-|call\.method\.(map|filter|forEach|reduce|some|every|find|findIndex)|this$|this\.arguments|param\.(default|rest))/.test(t)],
  ['try / throw', (t) => /^(err\.|new\.(Error|TypeError|RangeError|SyntaxError))/.test(t)],
  ['general loops, break/continue', (t) => /^(loop\.(while|do-while|for-in)|ctl\.(continue|break-label|continue-label|labelled|switch))/.test(t)],
  ['bit ops', (t) => /^bit\./.test(t)],
  ['Math / JSON / Date / number', (t) => /^(call\.(Math\.|JSON\.|free-(sin|cos|tan|asin|acos|atan|sqrt|round|abs|floor)|Number|parseInt|parseFloat|isNaN|Array\.|Boolean|decodeURIComponent|encodeURIComponent|Buffer)|new\.Date|call\.method\.(valueOf|toJSON)|math\.)/.test(t)],
  ['array mutation', (t) => /^(call\.method\.(push|pop|shift|unshift|splice)|call\.module-object\.push|new\.Array)/.test(t)],
  ['dependency black box (bn.js, buffer-pipe)', (t) => /^(new\.(Bn|Pipe)|call\.method\.(ior|shln|maskn|ishrn|isZero|toNumber|read|write|setn|fromTwos|toTwos|bitLength|isNeg)|call\.method\.(isBuffer))$/.test(t)],
  ['loose equality / coercion', (t) => /^(op\.loose-eq|op\.void|coerce\.|op\.instanceof|op\.typeof)$/.test(t)],
  ['calls to other functions / module constants', (t) => /^(call\.other-fn|ref\.module-const|recursion\.self)$/.test(t)],
];
// ---- BEFORE (mg2 language + 46 primitives): UPPER BOUND. A tag is "old-ok" if mg2 could express it at all.
const OLD_METHODS = new Set(['slice', 'substring', 'trim', 'trimStart', 'trimEnd', 'toUpperCase', 'toLowerCase', 'indexOf', 'lastIndexOf', 'includes', 'startsWith', 'endsWith', 'split', 'replace', 'replaceAll', 'padStart', 'padEnd', 'repeat', 'charAt', 'charCodeAt', 'concat', 'join', 'reverse', 'sort', 'at', 'flat', 'fill', 'map', 'filter', 'some', 'every', 'find', 'findIndex', 'reduce']);
const OLD_MATH = new Set(['min', 'max', 'abs', 'round', 'trunc', 'ceil', 'floor', 'sign', 'sqrt']);
const OLD_TAGS = new Set(['ctl.return', 'ctl.if', 'op.plus', 'op.strict-eq', 'op.logical', 'op.not', 'op.neg', 'op.ternary', 'op.typeof', 'obj.computed-member', 'arr.literal', 'obj.literal', 'assign.local', 'op.incdec', 'op.compound-assign', 'loop.for', 'loop.for-of', 'ctl.break', 'recursion.self', 'call.other-fn', 'err.throw', 'new.Error', 'new.TypeError', 'ref.module-const', 'str.template', 'call.Number', 'call.String', 'call.Number.isInteger', 'call.Number.isNaN', 'call.Object.keys', 'call.isNaN', 'obj.delete-no']);
const oldOk = (t) => OLD_TAGS.has(t) || (t.startsWith('call.method.') && OLD_METHODS.has(t.slice(12))) || (t.startsWith('call.Math.') && OLD_MATH.has(t.slice(10)));
// ---- AFTER: what LW1 does not have
const LW_NO = (t) => /^(class\.|generator\.|async\.|str\.tagged-template)/.test(t);
const rows = census.filter(r => r.found);
const famNeed = FAM.map(([n, f]) => ({ name: n, fns: rows.filter(r => Object.keys(r.tags).some(f)).length, oldOk: rows.filter(r => Object.keys(r.tags).some(f) && Object.keys(r.tags).filter(f).every(oldOk)).length }));
const tagCount = {}; for (const r of rows) for (const t of Object.keys(r.tags)) tagCount[t] = (tagCount[t] || 0) + 1;
const before = rows.filter(r => Object.keys(r.tags).every(oldOk));
const afterExpr = rows.filter(r => !Object.keys(r.tags).some(LW_NO));
const lwPass = new Set(funcs.filter(f => f.status === 'pass').map(f => f.lib + '|' + f.file + '|' + f.name + '|' + f.cmp.n));
const proven = funcs.filter(f => f.status === 'pass');
const weak = proven.filter(f => f.cmp.bothValue < 20);
const blockers = {}; for (const r of rows) { const bad = Object.keys(r.tags).filter(t => !oldOk(t)); const fam = new Set(); for (const t of bad) { const f = FAM.find(([n, p]) => p(t)); fam.add(f ? f[0] : 'other:' + t); } for (const f of fam) blockers[f] = (blockers[f] || 0) + 1; }
const sizes = { n: rows.length, before: before.length, afterExpr: afterExpr.length, afterProven: proven.length, weak: weak.length, mismatch: funcs.filter(f => f.status === 'MISMATCH').length, other: funcs.filter(f => !['pass', 'MISMATCH'].includes(f.status)).length };
const rustPrint = rust.filter(r => r.status === 'printed-pass'), rustBad = rust.filter(r => r.status === 'PRINTED-MISMATCH' || r.status === 'error');
const rustWhy = {}; for (const r of rust.filter(r => r.status === 'not-printable')) { const k = r.reason.replace(/\d+/g, 'N').replace(/ \(.*/, '').slice(0, 70); rustWhy[k] = (rustWhy[k] || 0) + 1; }
const out = { sizes, famNeed, blockers, topTags: Object.entries(tagCount).sort((a, b) => b[1] - a[1]).slice(0, 60), rust: { printedPass: rustPrint.length, mismatch: rustBad.length, notPrintable: rust.filter(r => r.status === 'not-printable').length, why: rustWhy, list: rustPrint.map(r => r.lib + '/' + r.name) } };
writeFileSync(join(O, 'coverage.json'), JSON.stringify(out, null, 1));
let md = '| construct family | functions that use it (of ' + rows.length + ') | old language could express all its uses |\n|---|---|---|\n';
for (const f of famNeed.sort((a, b) => b.fns - a.fns)) md += `| ${f.name} | ${f.fns} | ${f.oldOk} of ${f.fns} |\n`;
md += '\n| single construct (top 40) | functions |\n|---|---|\n' + out.topTags.slice(0, 40).map(([t, n]) => `| ${t} | ${n} |`).join('\n') + '\n';
md += '\nBefore (old language, upper bound by construct census): ' + sizes.before + ' of ' + sizes.n + '\nAfter, every construct expressible: ' + sizes.afterExpr + ' of ' + sizes.n + '\nAfter, lifted + 0 mismatches vs node: ' + sizes.afterProven + ' of ' + sizes.n + '\n';
writeFileSync(join(O, 'CENSUS.md'), md);
console.log(JSON.stringify({ sizes, blockers, rust: out.rust }, null, 1));

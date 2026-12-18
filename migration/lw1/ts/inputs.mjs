// Aimed + random input generation for a function node (hints from how each parameter is used) and structural comparison.
import { ts } from './lift.mjs';
const K = ts.SyntaxKind;
export function mkRng(seed) { let s = seed >>> 0 || 1; const next = () => { s ^= s << 13; s >>>= 0; s ^= s >>> 17; s ^= s << 5; s >>>= 0; return s / 4294967296; }; return { r: next, int: (n) => Math.floor(next() * n), pick: (a) => a[Math.floor(next() * a.length)] }; }

const STR_M = new Set(['charAt', 'charCodeAt', 'codePointAt', 'substring', 'substr', 'trim', 'trimEnd', 'trimStart', 'toLowerCase', 'toUpperCase', 'split', 'replace', 'replaceAll', 'match', 'matchAll', 'startsWith', 'endsWith', 'padStart', 'padEnd', 'repeat', 'localeCompare', 'normalize', 'search']);
const ARR_M = new Set(['push', 'pop', 'shift', 'unshift', 'splice', 'join', 'map', 'filter', 'forEach', 'reduce', 'some', 'every', 'findIndex', 'find', 'reverse', 'sort', 'flat', 'fill']);
const BOTH_M = new Set(['slice', 'indexOf', 'lastIndexOf', 'concat', 'includes', 'at']);
export function paramHints(fnNode, sf) {
  const out = [];
  for (const p of fnNode.parameters) {
    const hints = new Set(); const keys = new Set();
    if (!ts.isIdentifier(p.name)) { hints.add('obj'); if (ts.isArrayBindingPattern(p.name)) { hints.clear(); hints.add('arr'); } out.push({ hints, keys, name: p.getText(sf), def: !!p.initializer }); continue; }
    const nm = p.name.text;
    const isP = (x) => ts.isIdentifier(x) && x.text === nm;
    const visit = (n) => {
      if (ts.isPropertyAccessExpression(n) && isP(n.expression)) {
        const m = n.name.text; const par = n.parent;
        if (ts.isCallExpression(par) && par.expression === n) { if (STR_M.has(m)) hints.add('str'); else if (ARR_M.has(m)) hints.add('arr'); else if (BOTH_M.has(m)) { hints.add('str'); hints.add('arr'); } else if (m === 'test' || m === 'exec') hints.add('re'); else if (m === 'call' || m === 'apply') hints.add('fn'); else { hints.add('obj'); keys.add(m); } }
        else if (m === 'length') { hints.add('str'); hints.add('arr'); } else { hints.add('obj'); keys.add(m); }
      }
      if (ts.isElementAccessExpression(n) && isP(n.expression)) { hints.add('arr'); hints.add('obj'); hints.add('str'); if (ts.isStringLiteral(n.argumentExpression)) keys.add(n.argumentExpression.text); }
      if (ts.isCallExpression(n) && isP(n.expression)) hints.add('fn');
      if (ts.isBinaryExpression(n)) {
        const o = n.operatorToken.kind, a = isP(n.left) ? n.right : isP(n.right) ? n.left : null;
        if (a) {
          if ([K.MinusToken, K.AsteriskToken, K.SlashToken, K.PercentToken, K.AmpersandToken, K.BarToken, K.CaretToken, K.LessThanLessThanToken, K.GreaterThanGreaterThanToken, K.GreaterThanGreaterThanGreaterThanToken, K.AsteriskAsteriskToken].includes(o)) hints.add('num');
          else if (o === K.PlusToken) { if (ts.isNumericLiteral(a)) hints.add('num'); else if (ts.isStringLiteral(a)) hints.add('str'); }
          else if ([K.LessThanToken, K.GreaterThanToken, K.LessThanEqualsToken, K.GreaterThanEqualsToken].includes(o)) hints.add('num');
          else if ([K.EqualsEqualsEqualsToken, K.ExclamationEqualsEqualsToken, K.EqualsEqualsToken, K.ExclamationEqualsToken].includes(o)) { if (ts.isStringLiteral(a)) hints.add('str'); if (ts.isNumericLiteral(a)) hints.add('num'); }
          if (o === K.InKeyword && isP(n.right)) { hints.add('obj'); if (ts.isStringLiteral(n.left)) keys.add(n.left.text); }
          if (o === K.InstanceOfKeyword) hints.add('obj');
        }
        if (o === K.InKeyword && isP(n.left)) hints.add('str');
      }
      if (ts.isTypeOfExpression(n) && isP(n.expression) && n.parent && ts.isBinaryExpression(n.parent)) { const o = n.parent.right; if (ts.isStringLiteral(o)) { const t = o.text; hints.add(t === 'string' ? 'str' : t === 'number' ? 'num' : t === 'function' ? 'fn' : t === 'boolean' ? 'bool' : 'obj'); } }
      if (ts.isPrefixUnaryExpression(n) && isP(n.operand) && (n.operator === K.MinusToken || n.operator === K.TildeToken || n.operator === K.PlusToken)) hints.add('num');
      if (ts.isCallExpression(n) && ts.isPropertyAccessExpression(n.expression) && n.expression.expression.getText(sf) === 'Math' && n.arguments.some(isP)) hints.add('num');
      if (ts.isForOfStatement(n) && isP(n.expression)) { hints.add('arr'); }
      ts.forEachChild(n, visit);
    };
    if (fnNode.body) visit(fnNode.body);
    out.push({ hints, keys, name: nm, def: !!p.initializer });
  }
  return out;
}
export function literalPool(text) {
  const strs = new Set(), nums = new Set();
  const sf = ts.createSourceFile('x.js', text, ts.ScriptTarget.ES2022, true, ts.ScriptKind.JS);
  const v = (n) => {
    if (ts.isStringLiteral(n) || ts.isNoSubstitutionTemplateLiteral(n)) { if (n.text.length <= 40) strs.add(n.text); }
    else if (ts.isTemplateExpression(n)) { if (n.head.text) strs.add(n.head.text); }
    else if (ts.isNumericLiteral(n)) { nums.add(Number(n.text.replace(/_/g, ''))); }
    else if (ts.isRegularExpressionLiteral(n)) { for (const ch of n.text.replace(/\\[dwsbDWSB]/g, '')) if (!/[\w]/.test(ch) || /[a-f]/.test(ch)) strs.add(ch); const lit = n.text.match(/[A-Za-z0-9 ]{1,6}/g); if (lit) lit.slice(0, 6).forEach(x => strs.add(x)); }
    ts.forEachChild(n, v);
  };
  v(sf);
  return { strs: [...strs].filter(x => x.length < 60), nums: [...nums].filter(Number.isFinite) };
}
const ALPHA = 'abcdefXYZ019 _-.,;:/\\"\'()[]{}<>=!?*+#%&|~^$@\t\n\r';
const UNI = ['é', 'ß', '\u{1F600}', '\ud800', ' ', 'İ', 'Σ', ' '];
export function genValue(kind, R, pool, keys, depth = 0) {
  switch (kind) {
    case 'str': {
      const u = R.r();
      if (pool.strs.length && u < 0.45) return R.pick(pool.strs);
      if (pool.strs.length && u < 0.65) return R.pick(pool.strs) + R.pick(pool.strs) + (R.r() < 0.3 ? R.pick(pool.strs) : '');
      if (u < 0.69) return '';
      if (u < 0.73) return R.pick(UNI) + (R.r() < 0.5 ? 'a' : '');
      let n = R.int(14); let s = ''; const al = R.r() < 0.5 && pool.strs.length ? pool.strs.join('').slice(0, 40) + 'ab1' : ALPHA; for (let i = 0; i < n; i++) s += al[R.int(al.length)]; return s;
    }
    case 'num': {
      const u = R.r(); const E = [0, -0, 1, -1, 2, 3, 0.5, -0.5, 10, 255, 256, 1000, 1e21, 0.1, 2 ** 31, 2 ** 32, -(2 ** 31), 2 ** 53, NaN, Infinity, -Infinity, 100, 360, 90, -90, 180, -180, 5, 7, 16];
      if (u < 0.35) return R.pick(E);
      if (pool.nums.length && u < 0.55) { const b = R.pick(pool.nums); return b + R.pick([0, 0, 1, -1, 0.5]); }
      if (u < 0.8) return R.int(2000) - 1000;
      if (u < 0.9) return (R.r() - 0.5) * 720;
      return R.int(40);
    }
    case 'bool': return R.r() < 0.5;
    case 'arr': {
      if (depth > 1) return [];
      const n = R.r() < 0.15 ? 0 : 1 + R.int(5); const ek = R.pick(['str', 'num', 'str', 'num', 'any']); const a = [];
      for (let i = 0; i < n; i++) a.push(genValue(ek, R, pool, keys, depth + 1)); return a;
    }
    case 'obj': {
      if (depth > 1) return {};
      const o = {}; const ks = [...keys]; const n = R.r() < 0.15 ? 0 : 1 + R.int(3);
      for (let i = 0; i < n; i++) { const k = ks.length && R.r() < 0.8 ? R.pick(ks) : R.pick(['a', 'b', 'x', 'id']); o[k] = genValue(R.pick(['str', 'num', 'bool', 'any', 'null']), R, pool, keys, depth + 1); }
      return o;
    }
    case 'fn': return R.pick([(x) => x, () => true, () => false, (a, b) => a < b ? -1 : a > b ? 1 : 0, function () { return 0; }]);
    case 're': return R.pick([/a/, /\d+/g, /[a-z]/i]);
    case 'null': return null;
    case 'undef': return undefined;
    default: { const k = R.pick(['str', 'str', 'num', 'num', 'bool', 'null', 'undef', 'arr', 'obj']); return genValue(k, R, pool, keys, depth); }
  }
}
export function genArgs(hs, R, pool) {
  return hs.map(h => {
    const u = R.r();
    if (u < 0.05) return undefined;
    if (u < 0.1) return R.pick([null, 0, '', NaN, true, false, [], {}]);
    const ks = h.hints.size ? [...h.hints] : ['any'];
    return genValue(R.pick(ks), R, pool, h.keys);
  });
}
export function clone(v, seen = new Map()) {
  if (v === null || typeof v !== 'object') return v;
  if (seen.has(v)) return seen.get(v);
  if (Array.isArray(v)) { const a = []; seen.set(v, a); v.forEach((x, i) => a[i] = clone(x, seen)); a.length = v.length; return a; }
  if (v instanceof RegExp) { const r = new RegExp(v.source, v.flags); r.lastIndex = v.lastIndex; return r; }
  if (v instanceof Map) { const m = new Map(); seen.set(v, m); v.forEach((x, k) => m.set(clone(k, seen), clone(x, seen))); return m; }
  if (v instanceof Set) { const m = new Set(); seen.set(v, m); v.forEach(x => m.add(clone(x, seen))); return m; }
  if (v instanceof Date) return new Date(v.getTime());
  if (ArrayBuffer.isView(v)) return Buffer.isBuffer(v) ? Buffer.from(v) : new v.constructor(v);
  const o = Object.create(Object.getPrototypeOf(v)); seen.set(v, o);
  for (const k of Reflect.ownKeys(v)) { const d = Object.getOwnPropertyDescriptor(v, k); if ('value' in d) d.value = clone(d.value, seen); Object.defineProperty(o, k, d); }
  return o;
}
export function same(a, b, seen = new Set(), path = '$') {
  if (Object.is(a, b)) return true;
  if (typeof a !== typeof b) return false;
  if (typeof a === 'function') return a.length === b.length;   // closures: shape only
  if (a === null || b === null || typeof a !== 'object') return false;
  if (seen.has(a)) return true; seen.add(a);
  if (Array.isArray(a) !== Array.isArray(b)) return false;
  if (a instanceof RegExp) return b instanceof RegExp && a.source === b.source && a.flags === b.flags && a.lastIndex === b.lastIndex;
  if (ArrayBuffer.isView(a)) return ArrayBuffer.isView(b) && a.constructor === b.constructor && Buffer.compare(Buffer.from(a.buffer, a.byteOffset, a.byteLength), Buffer.from(b.buffer, b.byteOffset, b.byteLength)) === 0;
  if (a instanceof Date) return b instanceof Date && Object.is(a.getTime(), b.getTime());
  if (a instanceof Map) { if (!(b instanceof Map) || a.size !== b.size) return false; const ea = [...a], eb = [...b]; return ea.every(([k, v], i) => same(k, eb[i][0], seen) && same(v, eb[i][1], seen)); }
  if (a instanceof Set) { if (!(b instanceof Set) || a.size !== b.size) return false; const ea = [...a], eb = [...b]; return ea.every((v, i) => same(v, eb[i], seen)); }
  if (a instanceof Error) return b instanceof Error && a.name === b.name && a.message === b.message;
  if (Object.getPrototypeOf(a) !== Object.getPrototypeOf(b)) { if (protoSig(a) !== protoSig(b)) return false; }
  const ka = Reflect.ownKeys(a), kb = Reflect.ownKeys(b);
  if (ka.length !== kb.length) return false;
  for (let i = 0; i < ka.length; i++) { if (ka[i] !== kb[i]) return false; const da = Object.getOwnPropertyDescriptor(a, ka[i]), db = Object.getOwnPropertyDescriptor(b, kb[i]); if ('value' in da !== 'value' in db) return false; if ('value' in da && !same(da.value, db.value, seen)) return false; }
  return true;
}

function protoSig(o) { const parts = []; for (let p = Object.getPrototypeOf(o); p; p = Object.getPrototypeOf(p)) { if (p === Object.prototype) { parts.push('Object.prototype'); break; } parts.push(Object.getOwnPropertyNames(p).sort().join(',')); } return parts.join('|'); }

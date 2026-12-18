'use strict';
// Hand-made cases with KNOWN answers.  The analyzer is only trusted if every one of these passes.
const ts = require('typescript');
const fp = require('./footprint.js');

function parse(code) { return ts.createSourceFile('t.ts', code, ts.ScriptTarget.Latest, true); }

function labelOf(r) {
  if (r.label !== 'shared') return r.label;
  return 'shared:' + r.sub + (r.commSure ? ':commSure' : r.commAll ? ':commMaybe' : '');
}

// Analyze the body of the first function in `code`; return { 'i,j': label } per mode.
function pairsOf(code) {
  const sf = parse(code);
  let out = null;
  fp.forEachBlock(sf, (block, ctx, kind) => {
    if (out || kind !== 'fn-body') return;
    const res = fp.analyzeBlock([...block.statements], ctx);
    out = {};
    for (const mode of ['OPT', 'MID', 'PES']) {
      out[mode] = {};
      for (const p of res[mode].pairs) out[mode][p.i + ',' + p.j] = labelOf(p.r);
    }
  });
  return out;
}
const F = (body) => `function f(x, y, o, p, arr) { ${body} }`;

// [name, body, [[pair, OPT, MID, PES], ...]]   (optional 4th element of a case: function signature)
const I = 'independent', H = 'shared:heap', ML = 'shared:mutable-local', G = 'shared:global';
const cases = [
  ['two calls on separate inputs', 'const a = g(x); const b = h(y);', [['0,1', I, I, H]]],
  ['dataflow through a const', 'const a = g(x); const b = h(a);', [['0,1', 'dataflow', 'dataflow', 'dataflow']]],
  ['read-only sharing is fine', 'const a = x + 1; const b = x * 2;', [['0,1', I, I, I]]],
  ['distinct fields of one object', 'o.a = 1; o.b = 2;', [['0,1', I, I, I]]],
  ['same field twice', 'o.a = 1; o.a = 2;', [['0,1', H, H, H]]],
  ['write a field, then pass the whole object', 'o.a = 1; const t = g(o);', [['0,1', H, H, H]]],
  ['same field name on two different objects', 'o.a = 1; p.a = 2;', [['0,1', I, I, H]]],
  ['fresh objects never alias', 'const u = {}; const v = {}; u.a = 1; v.a = 2;',
    [['2,3', I, I, I], ['0,2', 'dataflow', 'dataflow', 'dataflow']]],
  ['global counter twice', 'counter++; counter++;', [['0,1', G + ':commSure', G + ':commSure', G + ':commSure']]],
  ['local counter += literal', 'let n = 0; n += 1; n += 2;', [['1,2', ML + ':commSure', ML + ':commSure', ML + ':commSure']]],
  ['string concat is not order-insensitive', "let s = ''; s += 'a'; s += 'b';", [['1,2', ML, ML, ML]]],
  ['+= unknown operand is only maybe', 'let n = 0; n += x; n += y;', [['1,2', ML + ':commMaybe', ML + ':commMaybe', ML + ':commMaybe']]],
  ['push order matters', 'arr.push(1); arr.push(2);', [['0,1', H, H, H]]],
  ['push into different arrays', 'arr.push(1); o.items.push(2);', [['0,1', I, I, H]]],
  ['early throw is a barrier', "if (!x) throw new Error('bad'); o.a = 1;", [['0,1', 'barrier', 'barrier', 'barrier']]],
  ['pure Math calls', 'const a = Math.max(x, y); const b = Math.min(x, y);', [['0,1', I, I, I]]],
  ['this fields, distinct', 'this.a = 1; this.b = 2;', [['0,1', I, I, I]]],
  ['this field write then read', 'this.a = 1; const z = this.a;', [['0,1', H, H, H]]],
  ['global write then read', 'counter = 5; const z = counter;', [['0,1', G, G, G]]],
  // the initial `= 0` and the final plain read are NOT order-insensitive updates, so neither pair is commutative-only
  ['callback accumulates into a local', 'let total = 0; arr.forEach(v => { total += v; }); const t2 = total;',
    [['0,1', ML, ML, ML], ['1,2', ML, ML, ML]]],
  ['nested function definition does not run', 'function inner() { counter++; } const z = x + 1;', [['0,1', I, I, I]]],
  ['destructuring then use', 'const { a, b } = o; const c = a + 1;', [['0,1', 'dataflow', 'dataflow', 'dataflow']]],
  ['reassigned parameter', 'x = x + 1; const q = x;', [['0,1', ML, ML, ML]]],
  ['delete then read', 'delete o.a; const t = o.a;', [['0,1', H, H, H]]],
  ['Object.assign into two objects', 'Object.assign(o, { a: 1 }); Object.assign(p, { b: 2 });', [['0,1', I, I, H]]],
  ['two awaits on separate inputs', 'const a = await g(x); const b = await h(y);', [['0,1', I, I, H]]],
  ['two pure maps over the same array', 'const a = arr.map(v => v + 1); const b = arr.filter(v => v > 0);', [['0,1', I, I, I]]],
  ['array element write vs read', 'for (let i = 0; i < 3; i++) { arr[i] = i; } const t = arr[0];', [['0,1', H, H, H]]],
  // PES: `arr` and `o` are two non-fresh parameters, so they might be the same object
  ['break inside its own loop is not an escape', 'for (const v of arr) { if (v) break; } o.a = 1;', [['0,1', I, I, H]]],
  ['return inside a loop is an escape', 'for (const v of arr) { if (v) return v; } o.a = 1;', [['0,1', 'barrier', 'barrier', 'barrier']]],
  ['throw caught inside its own statement', 'try { throw new Error(); } catch (e) {} o.a = 1;', [['0,1', I, I, I]]],
  // MID: an unknown method may change the object it is called on (here `this`)
  ['two unknown method calls on this', 'this.helper(x); this.other(y);', [['0,1', I, H, H]]],
  ['x++ then read x', 'let k = 0; k++; const m = k;', [['1,2', ML, ML, ML]]],
  // found by hand-checking real code: two calls that are both handed the same object
  ['two unknown calls handed the same object', 'g(o); h(o);', [['0,1', I, H, H]]],
  ['two methods called on the same outer object', 'observer.next(1); observer.complete();', [['0,1', I, H, H]]],
  ['two methods called on two different outer objects', 'a1.next(1); b1.complete();', [['0,1', I, I, H]]],
  ['React hooks keep their order', 'const a = useFoo(); useEffect(() => {}, []);', [['0,1', G, G, G]]],
  // found by hand-checking real code: `let r;` has no initializer but is still a definition
  ['let without initializer, then a write in a callback', 'let r; arr.forEach((v) => { r = v; });', [['0,1', 'dataflow', 'dataflow', 'dataflow']]],
  // found by hand-checking real code: an options bag still hands the objects inside it to the callee
  ['an options bag hands over what is inside it', 'g({ o, k: 1 }); const t = o.a;', [['0,1', I, H, H]]],
  ['an options bag with a nested field', 'g({ q: p.inner }); const t = p.inner.z;', [['0,1', I, H, H]]],
  // found by hand-checking real code: a stored function holds on to what it mentions, and calling a local function runs its body
  ['a stored function uses an earlier result', 'const a = g(x); const f = () => h(a);', [['0,1', 'dataflow', 'dataflow', 'dataflow']]],
  ['a stored function uses a skipped-slot destructured name', 'const [, s] = g(x); const nx = (e) => { s({ e }); };', [['0,1', 'dataflow', 'dataflow', 'dataflow']]],
  ['a stored function that only reads others', 'const f = () => o.a; const t = p.b;', [['0,1', I, I, I]]],
  ['storing a function does not run it', 'const f = () => { o.a = 1; }; const t = o.b;', [['0,1', I, I, I]]],
  ['calling a local function that writes o.a, then reading o.a', 'const f = () => { o.a = 1; }; f(); const t = o.a;', [['1,2', H, H, H]]],
  ['calling a local function that writes o.a, then touching p.b', 'const f = () => { o.a = 1; }; f(); p.b = 2;', [['1,2', I, I, I]]],
  ['super() must come before using this', 'super(x); this.a = 1;', [['0,1', H, H, H]]],
  ['calls handed a primitive cannot change it', 'g(n); h(n);', [['0,1', I, I, 'opaque']], 'function f(n: number, o: any, p: any, arr: any[])'],
  ['calls handed a primitive-initialized local', 'const k = 5; g(k); h(k);', [['1,2', I, I, 'opaque']]],
];

let pass = 0, fail = 0;
for (const [name, body, exps, sig] of cases) {
  const got = pairsOf(sig ? `${sig} { ${body} }` : F(body));
  for (const [pair, eo, em, ep] of exps) {
    const go = got && got.OPT[pair], gm = got && got.MID[pair], gp = got && got.PES[pair];
    const ok = go === eo && gm === em && gp === ep;
    if (ok) pass++; else { fail++; console.log(`FAIL  ${name}  pair ${pair}\n   OPT expected ${eo}  got ${go}\n   MID expected ${em}  got ${gm}\n   PES expected ${ep}  got ${gp}`); }
  }
}

// Coarse parts: methods of a class, functions of a file.
function coarse(code, kind) {
  const sf = parse(code);
  const units = [];
  function walk(n) {
    if (kind === 'class' && n.kind === ts.SyntaxKind.ClassDeclaration) {
      for (const m of n.members) if (m.kind === ts.SyntaxKind.MethodDeclaration && m.body) units.push([m.name.getText(sf), fp.unitFootprint(m)]);
    }
    if (kind === 'file' && n === sf) {
      for (const s of n.statements) if (s.kind === ts.SyntaxKind.FunctionDeclaration && s.body) units.push([s.name.text, fp.unitFootprint(s)]);
    }
    ts.forEachChild(n, walk);
  }
  walk(sf);
  const out = {};
  for (let j = 0; j < units.length; j++) for (let i = 0; i < j; i++) {
    const f = (mode) => { const r = fp.classifyCoarse(units[i][1], units[j][1], mode); return r.label + (r.sub ? ':' + r.sub : ''); };
    out[units[i][0] + ',' + units[j][0]] = [f('OPT'), f('MID'), f('PES')];
  }
  return out;
}
const classCode = `class C { a = 0; b = 0;
  incA() { this.a++; } incB() { this.b++; } getA() { return this.a; } reset() { this.a = 0; this.b = 0; }
  pure(v) { return v + 1; } }`;
const TF = 'shared:this-field';
const cexp = {
  'incA,incB': ['independent', 'independent', 'independent'],
  'incA,getA': [TF, TF, TF],
  'incA,reset': [TF, TF, TF],
  'incB,getA': ['independent', 'independent', 'independent'],
  'incB,reset': [TF, TF, TF],
  'getA,reset': [TF, TF, TF],
  // PES: parameter `v` might be the object itself, so reading it may touch this.a
  'incA,pure': ['independent', 'independent', 'shared:param-heap'],
  'getA,pure': ['independent', 'independent', 'independent'],
};
const cg = coarse(classCode, 'class');
for (const [k, exp] of Object.entries(cexp)) {
  const got = cg[k] || [];
  if (JSON.stringify(got) === JSON.stringify(exp)) pass++; else { fail++; console.log(`FAIL  class pair ${k}: expected ${exp}, got ${got}`); }
}
const fileCode = `let n = 0;
function inc() { n++; } function get() { return n; } function pure(a) { return a + 1; }
function callsUnknown(a) { return mystery(a); } function writesParam(o) { o.z = 1; } function readsParam(o) { return o.z; }`;
const fexp = {
  'inc,get': ['shared:global', 'shared:global', 'shared:global'],
  'inc,pure': ['independent', 'independent', 'independent'],
  'get,pure': ['independent', 'independent', 'independent'],
  // PES: both take a parameter that might be the same object, and callsUnknown may change what it is given
  'pure,callsUnknown': ['independent', 'independent', 'shared:param-heap'],
  'inc,callsUnknown': ['independent', 'independent', 'opaque'],
  'writesParam,readsParam': ['independent', 'independent', 'shared:param-heap'],
};
const fg = coarse(fileCode, 'file');
for (const [k, exp] of Object.entries(fexp)) {
  const got = fg[k] || [];
  if (JSON.stringify(got) === JSON.stringify(exp)) pass++; else { fail++; console.log(`FAIL  file pair ${k}: expected ${exp}, got ${got}`); }
}
console.log(`\n${pass} checks passed, ${fail} failed`);
process.exit(fail ? 1 : 0);

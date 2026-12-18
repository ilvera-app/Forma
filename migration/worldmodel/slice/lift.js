'use strict';
// LIFT: real TypeScript function -> object (typed expression tree) or "can't" with the reason.
// Usage: NODE_PATH=... node lift.js out.json
const ts = require('typescript');
const fs = require('fs');
const path = require('path');
const K = ts.SyntaxKind;
const ROOT = (process.env.FORMA_MIGRATION_ROOT + '/tsmeasure/repos');
const all = require((process.env.FORMA_MIGRATION_ROOT + '/tsmeasure/cov_all.json'));
const okf = new Set(['math', 'mod', 'div', 'floatlit', 'pow', 'loop']);
const isNB = t => t === 'number' || t === 'boolean';
const cand = all.filter(x => x.sig.length >= 1 && x.sig.every(isNB) && isNB(x.ret) && (x.flags || []).every(f => okf.has(f)));

class Cant extends Error {}
const cant = (m) => { throw new Cant(m); };

const isFn = n => ts.isFunctionDeclaration(n) || ts.isMethodDeclaration(n) || ts.isArrowFunction(n) || ts.isFunctionExpression(n);

function findFn(sf, rec) {
  let hit = null;
  const visit = node => {
    if (isFn(node) && node.body) {
      const nm = node.name ? node.name.getText(sf) : '<anon>';
      const st = sf.getLineAndCharacterOfPosition(node.getStart(sf)).line + 1;
      const en = sf.getLineAndCharacterOfPosition(node.getEnd()).line + 1;
      if (nm === rec.name && st === rec.start && en - st + 1 === rec.lines && !hit) hit = node;
    }
    ts.forEachChild(node, visit);
  };
  visit(sf);
  return hit;
}

// Types: 'num' | 'bool'.  Terms: {k, t, ...}
function lift(fn, sf, sig) {
  const env = new Map();               // name -> term
  const params = fn.parameters;
  params.forEach((p, i) => {
    if (!ts.isIdentifier(p.name)) cant('destructured parameter');
    if (p.initializer || p.dotDotDotToken || p.questionToken) cant('optional/default/rest parameter');
    const tn = p.type ? p.type.getText(sf) : sig[i];   // contextually typed parameters take the checker's type
    let t = null;
    if (tn === 'number') t = 'num'; else if (tn === 'boolean') t = 'bool';
    else cant('parameter type ' + tn);
    env.set(p.name.text, { k: 'param', i, t });
  });
  const mk = (o) => o;
  const need = (term, t, what) => { if (term.t !== t) cant(what + ': expected ' + t + ' got ' + term.t); return term; };
  function expr(e) {
    switch (e.kind) {
      case K.ParenthesizedExpression: return expr(e.expression);
      case K.NumericLiteral: {
        const v = Number(e.text.replace(/_/g, ''));
        return mk({ k: 'num', v, t: 'num' });
      }
      case K.TrueKeyword: return { k: 'bool', v: true, t: 'bool' };
      case K.FalseKeyword: return { k: 'bool', v: false, t: 'bool' };
      case K.Identifier: {
        if (e.text === 'NaN') return { k: 'num', v: NaN, t: 'num' };
        if (e.text === 'Infinity') return { k: 'num', v: Infinity, t: 'num' };
        const b = env.get(e.text);
        if (!b) cant('outer or unknown name ' + e.text);
        return b;
      }
      case K.PrefixUnaryExpression: {
        const a = expr(e.operand);
        if (e.operator === K.MinusToken) return { k: 'neg', a: need(a, 'num', 'unary -'), t: 'num' };
        if (e.operator === K.PlusToken) return need(a, 'num', 'unary +');
        if (e.operator === K.ExclamationToken) return { k: 'not', a: asBool(a), t: 'bool' };
        cant('prefix operator ' + ts.tokenToString(e.operator));
      }
      case K.ConditionalExpression: {
        const c = asBool(expr(e.condition));
        const a = expr(e.whenTrue), b = expr(e.whenFalse);
        if (a.t !== b.t) cant('branches of different types');
        return { k: 'ite', c, a, b, t: a.t };
      }
      case K.BinaryExpression: {
        const op = e.operatorToken.kind;
        const a = expr(e.left), b = expr(e.right);
        const arith = { [K.PlusToken]: '+', [K.MinusToken]: '-', [K.AsteriskToken]: '*', [K.SlashToken]: '/', [K.PercentToken]: '%' };
        if (arith[op]) return { k: 'bin', o: arith[op], a: need(a, 'num', 'arith'), b: need(b, 'num', 'arith'), t: 'num' };
        const cmp = { [K.LessThanToken]: '<', [K.LessThanEqualsToken]: '<=', [K.GreaterThanToken]: '>', [K.GreaterThanEqualsToken]: '>=' };
        if (cmp[op]) return { k: 'cmp', o: cmp[op], a: need(a, 'num', 'cmp'), b: need(b, 'num', 'cmp'), t: 'bool' };
        const eq = { [K.EqualsEqualsEqualsToken]: '===', [K.EqualsEqualsToken]: '===', [K.ExclamationEqualsEqualsToken]: '!==', [K.ExclamationEqualsToken]: '!==' };
        if (eq[op]) {
          if (a.t !== b.t) cant('equality of different types');
          return { k: 'cmp', o: eq[op], a, b, t: 'bool' };
        }
        if (op === K.AmpersandAmpersandToken) {
          if (a.t !== 'bool' || b.t !== 'bool') cant('&& on non-booleans');
          return { k: 'ite', c: a, a: b, b: { k: 'bool', v: false, t: 'bool' }, t: 'bool' };
        }
        if (op === K.BarBarToken) {
          if (a.t !== 'bool' || b.t !== 'bool') cant('|| on non-booleans');
          return { k: 'ite', c: a, a: { k: 'bool', v: true, t: 'bool' }, b, t: 'bool' };
        }
        cant('binary operator ' + ts.tokenToString(op));
      }
      case K.AsExpression: case K.NonNullExpression: case K.TypeAssertionExpression: return expr(e.expression);
      default: cant('expression kind ' + K[e.kind]);
    }
  }
  function asBool(t) { if (t.t === 'bool') return t; cant('number used as condition'); }
  // statements -> one expression (all paths must return)
  function stmts(list, i) {
    if (i >= list.length) cant('falls off the end without return');
    const s = list[i];
    if (ts.isReturnStatement(s)) { if (!s.expression) cant('return without value'); return expr(s.expression); }
    if (ts.isVariableStatement(s)) {
      if (!(s.declarationList.flags & ts.NodeFlags.Const)) cant('let/var');
      for (const d of s.declarationList.declarations) {
        if (!ts.isIdentifier(d.name) || !d.initializer) cant('destructuring or no initializer');
        env.set(d.name.text, expr(d.initializer));
      }
      return stmts(list, i + 1);
    }
    if (ts.isIfStatement(s)) {
      const c = asBool(expr(s.expression));
      const save = new Map(env);
      const branch = (b) => {
        const l = ts.isBlock(b) ? [...b.statements] : [b];
        return stmts(l, 0);
      };
      const thenT = branch(s.thenStatement);
      const rest = s.elseStatement ? null : null;
      let elseT;
      if (s.elseStatement) elseT = branch(s.elseStatement);
      else elseT = stmts(list, i + 1);
      env.clear(); for (const [k, v] of save) env.set(k, v);
      if (thenT.t !== elseT.t) cant('branches of different types');
      return { k: 'ite', c, a: thenT, b: elseT, t: thenT.t };
    }
    if (ts.isBlock(s)) return stmts([...s.statements, ...list.slice(i + 1)], 0);
    cant('statement kind ' + K[s.kind]);
  }
  let body;
  if (ts.isBlock(fn.body)) body = stmts([...fn.body.statements], 0);
  else body = expr(fn.body);
  return { nparams: params.length, ptypes: [...params].map((p, i) => env.get(p.name.text).t), body };
}

function size(t) { switch (t.k) { case 'param': case 'num': case 'bool': return 1; case 'neg': case 'not': return 1 + size(t.a); case 'bin': case 'cmp': return 1 + size(t.a) + size(t.b); case 'ite': return 1 + size(t.c) + size(t.a) + size(t.b); } }

const out = [];
let parseNs = 0n, liftNs = 0n;
const t0 = process.hrtime.bigint();
const sfCache = new Map();
for (const rec of cand) {
  const fp = path.join(ROOT, rec.repo, rec.file);
  let sf = sfCache.get(fp);
  if (!sf) { const p0 = process.hrtime.bigint(); sf = ts.createSourceFile(fp, fs.readFileSync(fp, 'utf8'), ts.ScriptTarget.ES2022, true, ts.ScriptKind.TS); sfCache.set(fp, sf); parseNs += process.hrtime.bigint() - p0; }
  const fn = findFn(sf, rec);
  const row = { repo: rec.repo, file: rec.file, name: rec.name, start: rec.start, lines: rec.lines, sig: rec.sig, ret: rec.ret };
  if (!fn) { row.cant = 'function not found by position'; out.push(row); continue; }
  row.src = fn.getText(sf);
  const l0 = process.hrtime.bigint();
  try {
    // arrow functions / expressions might have untyped params: use declared sig types if missing
    const ob = lift(fn, sf, rec.sig);
    row.obj = ob; row.size = size(ob.body);
    const rt = rec.ret === 'number' ? 'num' : 'bool';
    if (ob.body.t !== rt) cant('result type ' + ob.body.t + ' vs declared ' + rec.ret);
  } catch (e) {
    if (e instanceof Cant) { row.cant = e.message; delete row.obj; } else throw e;
  }
  liftNs += process.hrtime.bigint() - l0;
  out.push(row);
}
const t1 = process.hrtime.bigint();
fs.writeFileSync(process.argv[2] || 'lifted.json', JSON.stringify(out, (k, v) => (typeof v === 'number' && !Number.isFinite(v)) ? { $num: String(v) } : v));
const ok = out.filter(r => r.obj).length;
const why = {};
for (const r of out) if (r.cant) why[r.cant] = (why[r.cant] || 0) + 1;
console.log('candidates', out.length, 'lifted', ok, 'cant', out.length - ok);
console.log('reasons', JSON.stringify(why, null, 1));
console.log('files parsed', sfCache.size, 'parse ms', Number(parseNs) / 1e6, '| lift only ms', Number(liftNs) / 1e6, 'per function us', Number(liftNs) / 1e3 / out.length);
console.log('lift time total ms', Number(t1 - t0) / 1e6, 'per function us', Number(t1 - t0) / 1e3 / out.length);

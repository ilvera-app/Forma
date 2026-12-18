'use strict';
// LIFTLIB (lang2 copy: adds Math.floor/ceil/round/trunc/abs/sign/sqrt/min/max): the real lifter as a library (same code as slice/lift.js), plus the input normalizer for the model.
const ts = require('typescript');
const K = ts.SyntaxKind;
class Cant extends Error {}
const UNARY = new Set(['floor', 'ceil', 'round', 'trunc', 'abs', 'sign', 'sqrt']);
const cant = (m) => { throw new Cant(m); };

const isFn = n => ts.isFunctionDeclaration(n) || ts.isMethodDeclaration(n) || ts.isArrowFunction(n) || ts.isFunctionExpression(n);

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
      case K.CallExpression: return mathCall(e);
      default: cant('expression kind ' + K[e.kind]);
    }
  }
  function asBool(t) { if (t.t === 'bool') return t; cant('number used as condition'); }
  // LANG2: built-in Math calls.  Object node: {k:'call', f:NAME, a:child[, b:child], t:'num'}.
  // Unary: floor ceil round trunc abs sign sqrt (exactly 1 argument).  min/max: n-ary, folded to the left
  // (exact: JS Math.max/min is associative and commutative on doubles, NaN wins, +0 > -0); 1 argument = the argument; 0 arguments = -Infinity/Infinity.
  function mathCall(e) {
    const c = e.expression;
    if (e.questionDotToken || !ts.isPropertyAccessExpression(c) || c.questionDotToken || !ts.isIdentifier(c.expression) || c.expression.text !== 'Math') cant('call to something other than Math.*');
    if (env.has('Math')) cant('Math is shadowed by a local name');
    const f = c.name.text;
    if (e.arguments.some(x => ts.isSpreadElement(x))) cant('spread argument in Math.' + f);
    const args = [...e.arguments].map(x => need(expr(x), 'num', 'Math.' + f + ' argument'));
    if (UNARY.has(f)) { if (args.length !== 1) cant('Math.' + f + ' with ' + args.length + ' arguments'); return { k: 'call', f, a: args[0], t: 'num' }; }
    if (f === 'min' || f === 'max') {
      if (args.length === 0) return { k: 'num', v: f === 'max' ? -Infinity : Infinity, t: 'num' };
      let acc = args[0];
      for (let i = 1; i < args.length; i++) acc = { k: 'call', f, a: acc, b: args[i], t: 'num' };
      return acc;
    }
    cant('Math.' + f + ' is not in the language yet');
  }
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


function findFirstFn(sf) {
  let hit = null;
  const visit = node => { if (!hit && isFn(node) && node.body) { hit = node; return; } ts.forEachChild(node, visit); };
  visit(sf);
  return hit;
}

// NORMALIZE: rename parameters P0.., local constants L0.., function name NAME; drop type annotations, casts, export.
function normalize(fn, sf) {
  const base = fn.getStart(sf);
  const text = fn.getText(sf);
  const edits = [];
  const pnames = new Map();
  fn.parameters.forEach((p, i) => { if (ts.isIdentifier(p.name)) pnames.set(p.name.text, 'P' + i); });
  const lnames = new Map();
  let nl = 0;
  const declare = node => {
    if (ts.isVariableDeclaration(node) && ts.isIdentifier(node.name) && !lnames.has(node.name.text)) lnames.set(node.name.text, 'L' + (nl++));
    ts.forEachChild(node, declare);
  };
  declare(fn.body);
  const rm = n => { if (n) edits.push([n.getStart(sf) - base, n.getEnd() - base, '']); };
  const visit = node => {
    if (ts.isIdentifier(node)) {
      const par = node.parent;
      if (par === fn && fn.name === node) edits.push([node.getStart(sf) - base, node.getEnd() - base, 'NAME']);
      else if (pnames.has(node.text) && !(ts.isParameter(par) && par.type === node)) edits.push([node.getStart(sf) - base, node.getEnd() - base, pnames.get(node.text)]);
      else if (lnames.has(node.text)) edits.push([node.getStart(sf) - base, node.getEnd() - base, lnames.get(node.text)]);
    }
    if (ts.isParameter(node) && node.type) { edits.push([node.name.getEnd() - base, node.type.getEnd() - base, '']); }
    else if (ts.isVariableDeclaration(node) && node.type) { edits.push([node.name.getEnd() - base, node.type.getEnd() - base, '']); }
    else if (node === fn && fn.type) { edits.push([fn.type.getFullStart() - base - 1, fn.type.getEnd() - base, '']); }
    else if (ts.isAsExpression(node)) { edits.push([node.expression.getEnd() - base, node.getEnd() - base, '']); }
    ts.forEachChild(node, visit);
  };
  visit(fn);
  // drop nested edits (identifier inside removed range), apply right to left
  edits.sort((a, b) => a[0] - b[0] || b[1] - a[1]);
  const kept = [];
  for (const e of edits) { if (kept.length && e[0] < kept[kept.length - 1][1]) continue; kept.push(e); }
  let out = text;
  for (let i = kept.length - 1; i >= 0; i--) out = out.slice(0, kept[i][0]) + kept[i][2] + out.slice(kept[i][1]);
  return out.replace(/^\s*export\s+(default\s+)?/, '');
}

const TOK = /\s+|\/\/[^\n]*|\/\*[\s\S]*?\*\/|(0[xX][0-9a-fA-F_]+|\d[\d_]*\.?[\d_]*(?:[eE][+-]?\d+)?|\.\d[\d_]*(?:[eE][+-]?\d+)?)|([A-Za-z_$][\w$]*)|(===|!==|==|!=|<=|>=|&&|\|\||=>|\*\*|[-+*/%<>!?:=(){},;.\[\]])|(.)/gy;
const KEYW = new Set(['return', 'const', 'if', 'else', 'function', 'true', 'false', 'NaN', 'Infinity', 'let', 'var', 'async', 'new']);
function tokenize(norm) {
  const toks = [], nums = [];
  TOK.lastIndex = 0;
  let m;
  while (TOK.lastIndex < norm.length && (m = TOK.exec(norm)) !== null) {
    if (m[1] !== undefined) { toks.push('NUM'); nums.push(Number(m[1].replace(/_/g, ''))); }
    else if (m[2] !== undefined) {
      const w = m[2];
      if (/^P\d+$/.test(w) || /^L\d+$/.test(w) || w === 'NAME' || KEYW.has(w)) toks.push(w); else toks.push('OTHER');
    }
    else if (m[3] !== undefined) toks.push(m[3]);
    else if (m[4] !== undefined) toks.push('UNK');
    if (m[0].length === 0) break;
  }
  return { toks, nums };
}

// Lift a function given as source text.  sig: parameter kinds ['number'|'boolean'].
function liftSource(src, sig, ret) {
  const text = /^\s*(export\s+)?(async\s+)?function\b/.test(src) ? src : 'const __f = ' + src + ';';
  const sf = ts.createSourceFile('x.ts', text, ts.ScriptTarget.ES2022, true, ts.ScriptKind.TS);
  const fn = findFirstFn(sf);
  if (!fn) return { cant: 'no function' };
  try {
    const ob = lift(fn, sf, sig);
    const rt = ret === 'number' ? 'num' : 'bool';
    if (ob.body.t !== rt) cant('result type');
    const norm = normalize(fn, sf);
    const { toks, nums } = tokenize(norm);
    return { obj: ob, norm, toks, nums };
  } catch (e) { if (e instanceof Cant) return { cant: e.message }; throw e; }
}
module.exports = { lift, findFirstFn, normalize, tokenize, liftSource, Cant };

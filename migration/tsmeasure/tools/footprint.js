'use strict';
// Footprint analyzer: for sibling parts of real TypeScript code, which cells does each part READ and WRITE,
// and would the "parts touch separate data" rule (see WorldModel2.lean, `Indep`) allow them to run in parallel?
//
// Two modes (the truth is between them):
//   OPT  "optimistic": only effects you can SEE count: assignments, ++/--, delete, and the standard-library
//        mutators (push, pop, set, add, ...).  Calls to unknown functions/methods are assumed to only read.
//        Different variable names never alias.  This is an UPPER bound on how much code fits the rule.
//   PES  "pessimistic": a call to anything that is not a known-pure standard function is OPAQUE (may read/write
//        any shared data); two property accesses on different non-fresh objects may alias.
//        This is a LOWER bound.
//
// Every pair of sibling statements gets exactly one label:
//   independent | barrier (return/throw/break/continue/yield inside one of them) |
//   dataflow (one reads a single-assignment local the other defines: inherent order) |
//   shared (conflict on mutable shared state: heap property, global, or a local assigned more than once) |
//   opaque (PES only: conflict only because of an unknown call)
// A "shared" pair is also flagged commutative-only when every conflicting access is an order-insensitive update
// of the same kind (x++, x += n, ...).
const ts = require('typescript');
const K = ts.SyntaxKind;

const STD_MUTATORS = new Set(['push', 'pop', 'shift', 'unshift', 'splice', 'sort', 'reverse', 'fill', 'copyWithin',
  'set', 'add', 'delete', 'clear']);
const OBJ_STATIC_MUTATORS = new Set(['assign', 'defineProperty', 'defineProperties', 'setPrototypeOf', 'freeze', 'seal',
  'preventExtensions', 'set', 'deleteProperty']);
const PURE_NAMESPACES = new Set(['Math', 'JSON', 'Number', 'Boolean', 'String', 'Symbol', 'Array', 'Object', 'Reflect',
  'Intl', 'Date', 'Promise', 'BigInt', 'Atomics', 'Error']);
const PURE_GLOBAL_FUNCS = new Set(['parseInt', 'parseFloat', 'isNaN', 'isFinite', 'String', 'Number', 'Boolean', 'Symbol',
  'BigInt', 'encodeURIComponent', 'decodeURIComponent', 'encodeURI', 'decodeURI', 'structuredClone', 'Array', 'Object',
  'Error', 'TypeError', 'RangeError', 'SyntaxError', 'ReferenceError', 'Date', 'RegExp', 'Map', 'Set', 'WeakMap', 'WeakSet',
  'Promise', 'URL', 'URLSearchParams', 'Uint8Array', 'Uint16Array', 'Uint32Array', 'Int8Array', 'Int16Array',
  'Int32Array', 'Float32Array', 'Float64Array', 'ArrayBuffer', 'Headers', 'Request', 'Response', 'AbortController',
  'TextEncoder', 'TextDecoder', 'Proxy', 'WeakRef', 'String']);
const PURE_METHODS = new Set(['map', 'filter', 'reduce', 'reduceRight', 'forEach', 'some', 'every', 'find', 'findIndex',
  'findLast', 'findLastIndex', 'slice', 'concat', 'join', 'indexOf', 'lastIndexOf', 'includes', 'flat', 'flatMap', 'keys',
  'values', 'entries', 'at', 'toString', 'valueOf', 'toUpperCase', 'toLowerCase', 'trim', 'trimStart', 'trimEnd', 'split',
  'substring', 'substr', 'charAt', 'charCodeAt', 'codePointAt', 'padStart', 'padEnd', 'repeat', 'startsWith', 'endsWith',
  'replace', 'replaceAll', 'match', 'matchAll', 'search', 'localeCompare', 'normalize', 'get', 'has', 'toISOString',
  'getTime', 'getFullYear', 'getMonth', 'getDate', 'getDay', 'getHours', 'getMinutes', 'getSeconds', 'getMilliseconds',
  'getUTCFullYear', 'getUTCMonth', 'getUTCDate', 'getUTCDay', 'getUTCHours', 'getUTCMinutes', 'getUTCSeconds',
  'getUTCMilliseconds', 'getTimezoneOffset', 'toFixed', 'toLocaleString', 'toLocaleDateString', 'toLocaleTimeString',
  'test', 'exec', 'then', 'catch', 'finally', 'hasOwnProperty', 'isPrototypeOf', 'toJSON', 'toSorted', 'toReversed',
  'toSpliced', 'with', 'startsWith', 'bind']);

function skipOuter(n) {
  while (n && (n.kind === K.ParenthesizedExpression || n.kind === K.NonNullExpression || n.kind === K.AsExpression ||
    n.kind === K.TypeAssertionExpression || n.kind === K.SatisfiesExpression)) n = n.expression;
  return n;
}
function isFunctionLike(n) {
  return n.kind === K.FunctionDeclaration || n.kind === K.MethodDeclaration || n.kind === K.ArrowFunction ||
    n.kind === K.FunctionExpression || n.kind === K.Constructor || n.kind === K.GetAccessor || n.kind === K.SetAccessor;
}
function bindingNames(name, out) {
  if (!name) return out;
  if (ts.isIdentifier(name)) out.push(name.text);
  else if (ts.isObjectBindingPattern(name) || ts.isArrayBindingPattern(name)) {
    for (const el of name.elements) if (ts.isBindingElement(el)) bindingNames(el.name, out);
  }
  return out;
}

// Names declared directly in a function (params, var/let/const, nested function/class names, catch variables).
function declaredNames(fn) {
  const names = new Set();
  for (const p of fn.parameters || []) for (const n of bindingNames(p.name, [])) names.add(n);
  if (fn.kind === K.FunctionExpression && fn.name) names.add(fn.name.text);
  function walk(n) {
    if (n.kind === K.VariableDeclaration) for (const x of bindingNames(n.name, [])) names.add(x);
    if (n.kind === K.FunctionDeclaration && n.name) { names.add(n.name.text); return; }
    if (n.kind === K.ClassDeclaration && n.name) { names.add(n.name.text); return; }
    if (isFunctionLike(n) || n.kind === K.ClassExpression) return;
    ts.forEachChild(n, walk);
  }
  if (fn.body) ts.forEachChild(fn.body, walk);
  if (fn.body && fn.body.kind !== K.Block) walk(fn.body);
  return names;
}

// How many times is each local written inside the function (including closures)?  <=1 means single-assignment.
function countWrites(fn) {
  const counts = new Map();
  const bump = (name) => counts.set(name, (counts.get(name) || 0) + 1);
  for (const p of fn.parameters || []) for (const n of bindingNames(p.name, [])) bump(n);
  const shadow = [];
  const shadowed = (name) => shadow.some((s) => s.has(name));
  const bumpTarget = (t) => {
    t = skipOuter(t);
    if (!t) return;
    if (ts.isIdentifier(t)) { if (!shadowed(t.text)) bump(t.text); }
    else if (t.kind === K.ArrayLiteralExpression) t.elements.forEach(bumpTarget);
    else if (t.kind === K.ObjectLiteralExpression) {
      for (const pr of t.properties) {
        if (pr.kind === K.ShorthandPropertyAssignment) bumpTarget(pr.name);
        else if (pr.kind === K.PropertyAssignment) bumpTarget(pr.initializer);
        else if (pr.kind === K.SpreadAssignment) bumpTarget(pr.expression);
      }
    } else if (t.kind === K.SpreadElement) bumpTarget(t.expression);
    else if (t.kind === K.BinaryExpression && t.operatorToken.kind === K.EqualsToken) bumpTarget(t.left);
  };
  function walk(n) {
    if (isFunctionLike(n) && n !== fn) {
      shadow.push(declaredNames(n));
      if (n.kind === K.FunctionDeclaration && n.name && !shadowed(n.name.text)) bump(n.name.text);
      ts.forEachChild(n, walk);
      shadow.pop();
      return;
    }
    if (n.kind === K.VariableDeclaration) {
      const inHead = n.parent && n.parent.parent &&
        (n.parent.parent.kind === K.ForOfStatement || n.parent.parent.kind === K.ForInStatement);
      if (n.initializer || inHead) for (const x of bindingNames(n.name, [])) if (!shadowed(x)) bump(x);
    } else if (n.kind === K.BinaryExpression && n.operatorToken.kind >= K.FirstAssignment &&
      n.operatorToken.kind <= K.LastAssignment) bumpTarget(n.left);
    else if ((n.kind === K.PrefixUnaryExpression || n.kind === K.PostfixUnaryExpression) &&
      (n.operator === K.PlusPlusToken || n.operator === K.MinusMinusToken)) bumpTarget(n.operand);
    else if ((n.kind === K.ForOfStatement || n.kind === K.ForInStatement) && n.initializer &&
      n.initializer.kind !== K.VariableDeclarationList) bumpTarget(n.initializer);
    ts.forEachChild(n, walk);
  }
  if (fn.body) walk(fn.body);
  return counts;
}

function isFreshInit(e) {
  e = skipOuter(e);
  if (!e) return false;
  switch (e.kind) {
    case K.ObjectLiteralExpression: case K.ArrayLiteralExpression: case K.NewExpression: case K.ArrowFunction:
    case K.FunctionExpression: case K.NumericLiteral: case K.StringLiteral: case K.TemplateExpression:
    case K.NoSubstitutionTemplateLiteral: case K.TrueKeyword: case K.FalseKeyword: case K.NullKeyword:
    case K.RegularExpressionLiteral: case K.BigIntLiteral:
      return true;
  }
  return false;
}

function isPrimType(t) {
  if (!t) return false;
  switch (t.kind) {
    case K.NumberKeyword: case K.StringKeyword: case K.BooleanKeyword: case K.BigIntKeyword: case K.SymbolKeyword:
    case K.UndefinedKeyword: case K.NullKeyword: case K.VoidKeyword: case K.NeverKeyword: case K.LiteralType:
      return true;
    case K.UnionType: return t.types.every(isPrimType);
    case K.ParenthesizedType: return isPrimType(t.type);
  }
  return false;
}
function isPrimInit(e) {
  e = skipOuter(e);
  if (!e) return false;
  switch (e.kind) {
    case K.NumericLiteral: case K.StringLiteral: case K.TemplateExpression: case K.NoSubstitutionTemplateLiteral:
    case K.TrueKeyword: case K.FalseKeyword: case K.NullKeyword: case K.BigIntLiteral: return true;
    case K.PrefixUnaryExpression: return true; // -x, !x, +x, ~x, ++x
    case K.BinaryExpression: return [K.PlusToken, K.MinusToken, K.AsteriskToken, K.SlashToken, K.PercentToken, K.LessThanToken,
      K.GreaterThanToken, K.LessThanEqualsToken, K.GreaterThanEqualsToken, K.EqualsEqualsEqualsToken, K.ExclamationEqualsEqualsToken,
      K.EqualsEqualsToken, K.ExclamationEqualsToken, K.AmpersandAmpersandToken, K.InKeyword, K.InstanceOfKeyword].includes(e.operatorToken.kind) &&
      e.operatorToken.kind !== K.PlusToken ? true : (e.operatorToken.kind === K.PlusToken && (isNumericExpr(e) || isPrimInit(e.left) || isPrimInit(e.right)));
    case K.PropertyAccessExpression: return e.name.text === 'length';
    case K.TypeOfExpression: return true;
  }
  return isNumericExpr(e);
}

const closureCache = new WeakMap();
const topNamesCache = new WeakMap();
function topLevelNames(sf) {
  if (topNamesCache.has(sf)) return topNamesCache.get(sf);
  const out = new Set();
  for (const st of sf.statements) {
    if (st.kind === K.FunctionDeclaration && st.name) out.add(st.name.text);
    else if (st.kind === K.ClassDeclaration && st.name) out.add(st.name.text);
    else if (st.kind === K.VariableStatement) for (const d of st.declarationList.declarations) for (const x of bindingNames(d.name, [])) out.add(x);
  }
  topNamesCache.set(sf, out);
  return out;
}
// name -> function node, for functions that are defined once and never reassigned
function collectClosures(fn) {
  if (closureCache.has(fn)) return closureCache.get(fn);
  const closures = new Map();
  if (fn.kind === K.SourceFile) {
    const decl = new Map();
    for (const st of fn.statements) {
      if (st.kind === K.FunctionDeclaration && st.name && st.body) decl.set(st.name.text, (decl.get(st.name.text) || []).concat([st]));
      else if (st.kind === K.VariableStatement && (st.declarationList.flags & ts.NodeFlags.Const)) {
        for (const d of st.declarationList.declarations) {
          const e = d.initializer && skipOuter(d.initializer);
          if (ts.isIdentifier(d.name) && e && (e.kind === K.ArrowFunction || e.kind === K.FunctionExpression)) decl.set(d.name.text, (decl.get(d.name.text) || []).concat([e]));
        }
      }
    }
    for (const [k, v] of decl) if (v.length === 1) closures.set(k, v[0]);
  } else {
    const writes = countWrites(fn);
    (function walkC(n) {
      if (isFunctionLike(n) && n !== fn) {
        if (n.kind === K.FunctionDeclaration && n.name && (writes.get(n.name.text) || 0) <= 1) closures.set(n.name.text, n);
        return;
      }
      if (n.kind === K.VariableDeclaration && ts.isIdentifier(n.name) && n.initializer && (writes.get(n.name.text) || 0) <= 1) {
        const e = skipOuter(n.initializer);
        if (e && (e.kind === K.ArrowFunction || e.kind === K.FunctionExpression)) closures.set(n.name.text, e);
      }
      ts.forEachChild(n, walkC);
    })(fn.body || fn);
  }
  closureCache.set(fn, closures);
  return closures;
}

function makeCtx(fn) {
  const names = declaredNames(fn);
  const writes = countWrites(fn);
  const fresh = new Set();
  const prims = new Set();
  for (const p of fn.parameters || []) if (ts.isIdentifier(p.name) && isPrimType(p.type)) prims.add(p.name.text);
  (function walkP(n) {
    if (isFunctionLike(n) && n !== fn) return;
    if (n.kind === K.VariableDeclaration && ts.isIdentifier(n.name) && (isPrimType(n.type) || (!n.type && n.initializer && isPrimInit(n.initializer)))) prims.add(n.name.text);
    ts.forEachChild(n, walkP);
  })(fn.body || fn);
  function walk(n) {
    if (isFunctionLike(n) && n !== fn) return;
    if (n.kind === K.VariableDeclaration && ts.isIdentifier(n.name) && n.initializer && isFreshInit(n.initializer) &&
      (writes.get(n.name.text) || 0) <= 1) fresh.add(n.name.text);
    ts.forEachChild(n, walk);
  }
  if (fn.body) walk(fn.body);
  // functions defined here (or in an enclosing function, or at the top of the file) and never reassigned:
  // calling one of them runs a body we can read
  const closures = collectClosures(fn);
  const lookupClosure = (name) => {
    if (names.has(name)) return closures.get(name) || null;
    for (let a = fn.parent; a; a = a.parent) {
      if (a.kind === K.SourceFile) {
        if (topLevelNames(a).has(name)) return collectClosures(a).get(name) || null;
        return null;
      }
      if (isFunctionLike(a)) {
        if (declaredNames(a).has(name)) return collectClosures(a).get(name) || null;
      }
    }
    return null;
  };
  return { fn, names, writes, fresh, prims, closures, lookupClosure };
}

// ---------------------------------------------------------------------------------------------------------
// Footprint of one statement (or one whole function body)
// ---------------------------------------------------------------------------------------------------------
const COMM_OPS = new Map([
  [K.PlusEqualsToken, 'add'], [K.MinusEqualsToken, 'add'], [K.AsteriskEqualsToken, 'mul'], [K.BarEqualsToken, 'or'],
  [K.AmpersandEqualsToken, 'and'], [K.CaretEqualsToken, 'xor'],
]);

function isNumericExpr(e) {
  e = skipOuter(e);
  if (!e) return false;
  if (e.kind === K.NumericLiteral) return true;
  if (e.kind === K.PrefixUnaryExpression && (e.operator === K.MinusToken || e.operator === K.PlusToken)) return isNumericExpr(e.operand);
  if (e.kind === K.PropertyAccessExpression && e.name.text === 'length') return true;
  if (e.kind === K.BinaryExpression && [K.MinusToken, K.AsteriskToken, K.SlashToken, K.PercentToken].includes(e.operatorToken.kind)) return true;
  if (e.kind === K.CallExpression) {
    const c = skipOuter(e.expression);
    if (c.kind === K.PropertyAccessExpression && ts.isIdentifier(c.expression) && c.expression.text === 'Math') return true;
  }
  return false;
}

class State {
  constructor(ctx) {
    this.ctx = ctx;
    this.scopes = [ctx.names];
    this.acc = [];
    this.opaque = false;
    this.opaqueNames = [];
    this.running = new Set();
  }
  resolve(name) {
    for (let i = this.scopes.length - 1; i >= 1; i--) if (this.scopes[i].has(name)) return 'inner';
    return this.scopes[0].has(name) ? 'local' : 'global';
  }
  // record an access to variable `name`
  varAcc(kind, name, extra) {
    const cls = this.resolve(name);
    if (cls === 'inner') return;
    this.acc.push(Object.assign({ k: kind, t: 'var', cls, name, path: [] }, extra || {}));
  }
  // record an access to a heap location rooted at `root` with property path `path`
  heapAcc(kind, root, path, extra) {
    if (path.length === 0 && this.ctx.prims.has(root) && this.scopes[0].has(root) && this.resolve(root) === 'local') return;
    let cls;
    if (root === 'this') cls = 'this';
    else if (root === '?') cls = 'global';
    else { cls = this.resolve(root); if (cls === 'inner') return; }
    this.acc.push(Object.assign({ k: kind, t: 'heap', cls, name: root, path }, extra || {}));
  }
}

// Turn  a.b[i].c  into { root:'a', path:['b','[]','c'] }, visiting index expressions on the way.
function readChain(node, st) {
  node = skipOuter(node);
  const segs = [];
  let n = node;
  while (n && (n.kind === K.PropertyAccessExpression || n.kind === K.ElementAccessExpression)) {
    if (n.kind === K.PropertyAccessExpression) segs.unshift(n.name.text);
    else {
      const idx = skipOuter(n.argumentExpression);
      if (idx && (idx.kind === K.StringLiteral || idx.kind === K.NumericLiteral || idx.kind === K.NoSubstitutionTemplateLiteral)) segs.unshift(idx.text);
      else { segs.unshift('[]'); visit(n.argumentExpression, st); }
    }
    n = skipOuter(n.expression);
  }
  if (n && ts.isIdentifier(n)) return { root: n.text, path: segs, base: n };
  if (n && n.kind === K.ThisKeyword) return { root: 'this', path: segs, base: n };
  if (n) visit(n, st);
  return { root: '?', path: segs, base: null };
}

// React hooks keep their state in a hidden global slot table: two hook calls must stay in order.
function hookEffect(st) {
  st.acc.push({ k: 'W', t: 'var', cls: 'global', name: '$hooks', path: [], via: 'hook' });
  st.acc.push({ k: 'R', t: 'var', cls: 'global', name: '$hooks', path: [] });
}

function visitClosure(fn, st) {
  const names = declaredNames(fn);
  st.scopes.push(names);
  if (fn.body) {
    if (fn.body.kind === K.Block) fn.body.statements.forEach((s) => visit(s, st));
    else visit(fn.body, st);
  }
  st.scopes.pop();
}

// Defining a function does not run it, but the function takes hold of every outer thing it mentions.
// Count those as reads at the place of definition (writes and calls happen only when it is called).
function visitCapture(fn, st) {
  const before = st.acc.length, op = st.opaque, opN = st.opaqueNames.length;
  visitClosure(fn, st);
  const added = st.acc.splice(before);
  st.opaque = op; st.opaqueNames.length = opN;
  for (const a of added) if (a.k === 'R' && a.name !== '$hooks') st.acc.push(Object.assign({}, a, { cap: true }));
}

// a chain like a.b.c or this.x or plain identifier, WITHOUT visiting anything (used to say "this call may change it")
function peekChain(node) {
  node = skipOuter(node);
  const segs = [];
  let n = node;
  while (n && (n.kind === K.PropertyAccessExpression || n.kind === K.ElementAccessExpression)) {
    if (n.kind === K.PropertyAccessExpression) segs.unshift(n.name.text);
    else {
      const idx = skipOuter(n.argumentExpression);
      segs.unshift(idx && (idx.kind === K.StringLiteral || idx.kind === K.NumericLiteral) ? idx.text : '[]');
    }
    n = skipOuter(n.expression);
  }
  if (n && ts.isIdentifier(n)) return { root: n.text, path: segs };
  if (n && n.kind === K.ThisKeyword) return { root: 'this', path: segs };
  return null;
}
// An unknown call may change the object it is called on and any object it is given (MID and PES, not OPT).
// objects/arrays handed over as `{ a, b: c.d }` hand over what is inside them
function argTargets(node, out) {
  const n = skipOuter(node);
  if (!n) return out;
  if (n.kind === K.ObjectLiteralExpression) {
    for (const p of n.properties) {
      if (p.kind === K.ShorthandPropertyAssignment) out.push(p.name);
      else if (p.kind === K.PropertyAssignment) argTargets(p.initializer, out);
      else if (p.kind === K.SpreadAssignment) argTargets(p.expression, out);
    }
  } else if (n.kind === K.ArrayLiteralExpression) n.elements.forEach((e) => argTargets(e, out));
  else if (n.kind === K.SpreadElement) argTargets(n.expression, out);
  else out.push(n);
  return out;
}
function mayMutate(recvNode, args, st) {
  const targets = [];
  if (recvNode) targets.push(recvNode);
  for (const a of args || []) argTargets(a, targets);
  for (const t of targets) {
    const c = peekChain(t);
    if (!c || c.root === 'undefined') continue;
    st.heapAcc('W', c.root, c.path, { mid: true, via: 'unknown-call' });
  }
}

function visitArgs(args, st) {
  for (const a of args || []) {
    const e = skipOuter(a);
    if (e && (e.kind === K.ArrowFunction || e.kind === K.FunctionExpression)) visitClosure(e, st);
    else visit(a, st);
  }
}

function writeTarget(t, st, extra) {
  t = skipOuter(t);
  if (!t) return;
  if (ts.isIdentifier(t)) {
    st.varAcc('W', t.text, extra);
    if (extra && extra.update) st.varAcc('R', t.text, extra);
  } else if (t.kind === K.PropertyAccessExpression || t.kind === K.ElementAccessExpression) {
    const c = readChain(t, st);
    if (c.root !== '?' && c.root !== 'this') st.varAcc('R', c.root);
    st.heapAcc('W', c.root, c.path, extra);
    if (extra && extra.update) st.heapAcc('R', c.root, c.path, extra);
  } else if (t.kind === K.ArrayLiteralExpression) {
    t.elements.forEach((e) => writeTarget(e, st));
  } else if (t.kind === K.ObjectLiteralExpression) {
    for (const p of t.properties) {
      if (p.kind === K.ShorthandPropertyAssignment) writeTarget(p.name, st);
      else if (p.kind === K.PropertyAssignment) writeTarget(p.initializer, st);
      else if (p.kind === K.SpreadAssignment) writeTarget(p.expression, st);
    }
  } else if (t.kind === K.SpreadElement) writeTarget(t.expression, st);
  else if (t.kind === K.BinaryExpression && t.operatorToken.kind === K.EqualsToken) {
    visit(t.right, st);
    writeTarget(t.left, st);
  } else visit(t, st);
}

function visit(node, st) {
  if (!node) return;
  if (ts.isTypeNode(node) && node.kind !== K.ExpressionWithTypeArguments) return;
  switch (node.kind) {
    case K.Identifier: {
      if (node.text === 'undefined') return;
      st.varAcc('R', node.text);
      st.heapAcc('R', node.text, []);
      return;
    }
    case K.ThisKeyword: st.heapAcc('R', 'this', []); return;
    case K.ParenthesizedExpression: case K.NonNullExpression: case K.AsExpression: case K.TypeAssertionExpression:
    case K.SatisfiesExpression:
      visit(node.expression, st); return;
    case K.PropertyAccessExpression: case K.ElementAccessExpression: {
      const c = readChain(node, st);
      if (c.root !== '?' && c.root !== 'this') st.varAcc('R', c.root);
      st.heapAcc('R', c.root, c.path);
      return;
    }
    case K.CallExpression: {
      const callee = skipOuter(node.expression);
      if (callee.kind === K.PropertyAccessExpression || callee.kind === K.ElementAccessExpression) {
        const m = callee.kind === K.PropertyAccessExpression ? callee.name.text : '[]';
        const recv = skipOuter(callee.expression);
        // static namespace call like Math.max(...) or Object.assign(target, ...)
        if (ts.isIdentifier(recv) && st.resolve(recv.text) === 'global' && PURE_NAMESPACES.has(recv.text)) {
          if ((recv.text === 'Object' || recv.text === 'Reflect') && OBJ_STATIC_MUTATORS.has(m) && node.arguments.length) {
            const a0 = skipOuter(node.arguments[0]);
            const c = readChain(a0, st);
            if (c.root !== '?' && c.root !== 'this') st.varAcc('R', c.root);
            st.heapAcc('W', c.root, c.path, { via: recv.text + '.' + m });
            st.heapAcc('R', c.root, c.path, { via: recv.text + '.' + m });
            visitArgs(node.arguments.slice(1), st);
          } else visitArgs(node.arguments, st);
          return;
        }
        const c = readChain(recv, st);
        if (c.root !== '?' && c.root !== 'this') st.varAcc('R', c.root);
        if (STD_MUTATORS.has(m)) {
          st.heapAcc('W', c.root, c.path, { via: m });
          st.heapAcc('R', c.root, c.path, { via: m });
        } else st.heapAcc('R', c.root, c.path);
        if (!STD_MUTATORS.has(m) && !PURE_METHODS.has(m)) {
          st.opaque = true; st.opaqueNames.push(m);
          mayMutate(recv, node.arguments, st);
        }
        if (/^use[A-Z]/.test(m)) hookEffect(st);
        visitArgs(node.arguments, st);
        return;
      }
      if (ts.isIdentifier(callee)) {
        st.varAcc('R', callee.text);
        const local = st.resolve(callee.text) === 'inner' ? null : st.ctx.lookupClosure(callee.text);
        if (local && !st.running.has(callee.text)) {
          st.running.add(callee.text);
          visitClosure(local, st);
          st.running.delete(callee.text);
          mayMutate(null, node.arguments, st);
          if (/^use[A-Z]/.test(callee.text)) hookEffect(st);
          visitArgs(node.arguments, st);
          return;
        }
        if (!(PURE_GLOBAL_FUNCS.has(callee.text) && st.resolve(callee.text) === 'global')) {
          st.opaque = true; st.opaqueNames.push(callee.text);
          mayMutate(null, node.arguments, st);
        }
        if (/^use[A-Z]/.test(callee.text)) hookEffect(st);
        visitArgs(node.arguments, st);
        return;
      }
      if (callee.kind === K.SuperKeyword) {
        st.heapAcc('W', 'this', [], { via: 'super()' }); st.heapAcc('R', 'this', []);
        visitArgs(node.arguments, st);
        return;
      }
      // IIFE or computed callee
      if (callee.kind === K.ArrowFunction || callee.kind === K.FunctionExpression) visitClosure(callee, st);
      else visit(callee, st);
      st.opaque = true; st.opaqueNames.push('<expr>');
      visitArgs(node.arguments, st);
      return;
    }
    case K.NewExpression: {
      const callee = skipOuter(node.expression);
      if (!(ts.isIdentifier(callee) && PURE_GLOBAL_FUNCS.has(callee.text) && st.resolve(callee.text) === 'global')) {
        st.opaque = true; st.opaqueNames.push('new ' + (ts.isIdentifier(callee) ? callee.text : '<expr>'));
      }
      visitArgs(node.arguments, st);
      return;
    }
    case K.TaggedTemplateExpression:
      visit(node.tag, st); st.opaque = true; st.opaqueNames.push('<tag>'); visit(node.template, st); return;
    case K.ArrowFunction: case K.FunctionExpression:
      visitCapture(node, st); return;
    case K.ClassExpression:
      return;
    case K.BinaryExpression: {
      const op = node.operatorToken.kind;
      if (op === K.EqualsToken) { visit(node.right, st); writeTarget(node.left, st); return; }
      if (op >= K.FirstAssignment && op <= K.LastAssignment) {
        visit(node.right, st);
        const comm = COMM_OPS.get(op) || null;
        let sure = comm !== null;
        let commKind = comm;
        if (op === K.PlusEqualsToken) {
          const r = skipOuter(node.right);
          // string concatenation is NOT order-insensitive
          if (r && (r.kind === K.StringLiteral || r.kind === K.TemplateExpression || r.kind === K.NoSubstitutionTemplateLiteral)) commKind = null;
          sure = commKind !== null && isNumericExpr(node.right);
        }
        writeTarget(node.left, st, { update: true, comm: commKind, sure });
        return;
      }
      visit(node.left, st); visit(node.right, st); return;
    }
    case K.PrefixUnaryExpression: case K.PostfixUnaryExpression:
      if (node.operator === K.PlusPlusToken || node.operator === K.MinusMinusToken) {
        writeTarget(node.operand, st, { update: true, comm: 'add', sure: true });
      } else visit(node.operand, st);
      return;
    case K.DeleteExpression: {
      const t = skipOuter(node.expression);
      if (t.kind === K.PropertyAccessExpression || t.kind === K.ElementAccessExpression) {
        const c = readChain(t, st);
        if (c.root !== '?' && c.root !== 'this') st.varAcc('R', c.root);
        st.heapAcc('W', c.root, c.path, { via: 'delete' });
      } else visit(t, st);
      return;
    }
    case K.VariableDeclaration: {
      if (node.initializer) visit(node.initializer, st);
      const isHead = node.parent && node.parent.parent &&
        (node.parent.parent.kind === K.ForOfStatement || node.parent.parent.kind === K.ForInStatement);
      for (const n of bindingNames(node.name, [])) st.varAcc('W', n, { def: true });
      // default values inside binding patterns
      (function walkB(nm) {
        if (nm && (ts.isObjectBindingPattern(nm) || ts.isArrayBindingPattern(nm))) {
          for (const el of nm.elements) if (ts.isBindingElement(el)) { if (el.initializer) visit(el.initializer, st); walkB(el.name); }
        }
      })(node.name);
      return;
    }
    case K.FunctionDeclaration:
      if (node.name) st.varAcc('W', node.name.text, { def: true });
      visitCapture(node, st);
      return;
    case K.ClassDeclaration:
      if (node.name) st.varAcc('W', node.name.text, { def: true });
      return;
    case K.PropertyAssignment:
      if (node.name.kind === K.ComputedPropertyName) visit(node.name.expression, st);
      visit(node.initializer, st); return;
    case K.ShorthandPropertyAssignment:
      st.varAcc('R', node.name.text); st.heapAcc('R', node.name.text, []); return;
    case K.MethodDeclaration: case K.GetAccessor: case K.SetAccessor: return;
    case K.SpreadElement: case K.SpreadAssignment: visit(node.expression, st); return;
    case K.BreakStatement: case K.ContinueStatement: return;
    case K.LabeledStatement: visit(node.statement, st); return;
    case K.JsxAttribute: visit(node.initializer, st); return;
    case K.JsxClosingElement: return;
    case K.TypeAliasDeclaration: case K.InterfaceDeclaration: case K.EnumDeclaration: case K.ModuleDeclaration: return;
    default: ts.forEachChild(node, (c) => visit(c, st));
  }
}

// Does executing this statement possibly leave the statement early (return / throw / break / continue / yield)?
function hasEscape(stmt) {
  let found = false;
  function walk(n, loopDepth, switchDepth, tryDepth, labels) {
    if (found) return;
    if (isFunctionLike(n) || n.kind === K.ClassDeclaration || n.kind === K.ClassExpression) return;
    switch (n.kind) {
      case K.ReturnStatement: found = true; return;
      case K.YieldExpression: found = true; return;
      case K.ThrowStatement: if (tryDepth === 0) { found = true; return; } break;
      case K.BreakStatement:
        if (n.label) { if (!labels.has(n.label.text)) { found = true; return; } }
        else if (loopDepth === 0 && switchDepth === 0) { found = true; return; }
        return;
      case K.ContinueStatement:
        if (n.label) { if (!labels.has(n.label.text)) { found = true; return; } }
        else if (loopDepth === 0) { found = true; return; }
        return;
    }
    let ld = loopDepth, sd = switchDepth, td = tryDepth, lb = labels;
    if (n.kind === K.ForStatement || n.kind === K.ForInStatement || n.kind === K.ForOfStatement ||
      n.kind === K.WhileStatement || n.kind === K.DoStatement) ld++;
    if (n.kind === K.SwitchStatement) sd++;
    if (n.kind === K.LabeledStatement) { lb = new Set(labels); lb.add(n.label.text); }
    if (n.kind === K.TryStatement && n.catchClause) {
      walk(n.tryBlock, ld, sd, td + 1, lb);
      walk(n.catchClause, ld, sd, td, lb);
      if (n.finallyBlock) walk(n.finallyBlock, ld, sd, td, lb);
      return;
    }
    ts.forEachChild(n, (c) => walk(c, ld, sd, td, lb));
  }
  walk(stmt, 0, 0, 0, new Set());
  return found;
}

function stmtFootprint(stmt, ctx) {
  const st = new State(ctx);
  visit(stmt, st);
  return { acc: st.acc, opaque: st.opaque, opaqueNames: st.opaqueNames, escape: hasEscape(stmt), node: stmt };
}

// ---------------------------------------------------------------------------------------------------------
// Conflicts between two footprints
// ---------------------------------------------------------------------------------------------------------
function pathsOverlap(p, q) {
  const n = Math.min(p.length, q.length);
  for (let i = 0; i < n; i++) if (p[i] !== q[i] && p[i] !== '[]' && q[i] !== '[]') return false;
  return true;
}
function isFreshRoot(a, ctx) { return a.cls === 'local' && ctx.fresh.has(a.name); }
function isSingle(name, ctx) { return (ctx.writes.get(name) || 0) <= 1; }
function commCompat(a, b) { return a.comm && b.comm && a.comm === b.comm; }

// Returns the list of conflicts between footprints A and B.  Each: {cat, comm, commSure, via}
function conflicts(A, B, ctx, mode) {
  const out = [];
  for (const a of A.acc) {
    if (a.mid && mode === 'OPT') continue;
    for (const b of B.acc) {
      if (b.mid && mode === 'OPT') continue;
      if (a.k !== 'W' && b.k !== 'W') continue;
      if (a.t === 'var' && b.t === 'var') {
        if (a.name !== b.name || a.cls !== b.cls) continue;
        const cat = a.cls === 'local' ? (isSingle(a.name, ctx) ? 'dataflow' : 'mutable-local') : 'global';
        out.push({ cat, comm: commCompat(a, b), commSure: commCompat(a, b) && a.sure && b.sure, via: a.via || b.via });
      } else if (a.t === 'heap' && b.t === 'heap') {
        let hit = false;
        if (a.name === b.name && a.cls === b.cls) hit = pathsOverlap(a.path, b.path);
        else if (mode === 'PES') {
          // different roots may alias unless one of them is a fresh local; if they do alias, the field paths must still overlap
          const af = isFreshRoot(a, ctx), bf = isFreshRoot(b, ctx);
          hit = !af && !bf && pathsOverlap(a.path, b.path);
        }
        if (hit) out.push({ cat: 'heap', comm: commCompat(a, b), commSure: commCompat(a, b) && a.sure && b.sure, via: a.via || b.via });
      }
    }
  }
  if (mode === 'PES') {
    const shared = (F) => F.acc.some((x) => (x.t === 'heap' && !isFreshRoot(x, ctx) && x.cls !== 'inner') || (x.t === 'var' && x.cls === 'global'));
    if ((A.opaque && (B.opaque || shared(B))) || (B.opaque && shared(A))) out.push({ cat: 'opaque', comm: false, commSure: false });
  }
  return out;
}

// One label per pair.
function classifyPair(A, B, ctx, mode) {
  if (A.escape || B.escape) return { label: 'barrier' };
  const cs = conflicts(A, B, ctx, mode);
  if (cs.length === 0) return { label: 'independent' };
  if (cs.some((c) => c.cat === 'dataflow')) return { label: 'dataflow' };
  const sh = cs.filter((c) => c.cat === 'heap' || c.cat === 'global' || c.cat === 'mutable-local');
  if (sh.length) {
    const sub = sh.some((c) => c.cat === 'heap') ? 'heap' : sh.some((c) => c.cat === 'global') ? 'global' : 'mutable-local';
    const commAll = sh.every((c) => c.comm);
    const commSure = sh.every((c) => c.commSure);
    const vias = sh.map((c) => c.via).filter(Boolean);
    return { label: 'shared', sub, commAll, commSure, vias };
  }
  return { label: 'opaque' };
}

// All statements of one block: pair labels + critical paths.
function analyzeBlock(stmts, ctx) {
  const fps = stmts.map((s) => stmtFootprint(s, ctx));
  const n = fps.length;
  const res = {};
  for (const mode of ['OPT', 'MID', 'PES']) {
    const pairs = [];
    const cnt = { independent: 0, barrier: 0, dataflow: 0, shared: 0, opaque: 0, sharedHeap: 0, sharedGlobal: 0, sharedLocal: 0,
      commSure: 0, commMaybe: 0 };
    const vias = {};
    // longest chain with all conflicts, and with inherent (barrier + dataflow) conflicts only
    const lenAll = new Array(n).fill(1), lenInh = new Array(n).fill(1);
    for (let j = 0; j < n; j++) {
      for (let i = 0; i < j; i++) {
        const r = classifyPair(fps[i], fps[j], ctx, mode);
        pairs.push({ i, j, r });
        cnt[r.label]++;
        if (r.label === 'shared') {
          if (r.sub === 'heap') cnt.sharedHeap++; else if (r.sub === 'global') cnt.sharedGlobal++; else cnt.sharedLocal++;
          if (r.commSure) cnt.commSure++; else if (r.commAll) cnt.commMaybe++;
          for (const v of r.vias) vias[v] = (vias[v] || 0) + 1;
        }
        if (r.label !== 'independent') lenAll[j] = Math.max(lenAll[j], lenAll[i] + 1);
        if (r.label === 'barrier' || r.label === 'dataflow') lenInh[j] = Math.max(lenInh[j], lenInh[i] + 1);
      }
    }
    res[mode] = { pairs, cnt, vias, critAll: Math.max(...lenAll), critInh: Math.max(...lenInh) };
  }
  res.fps = fps;
  return res;
}

// ---------------------------------------------------------------------------------------------------------
// Walk a source file: every block with >= 2 statements
// ---------------------------------------------------------------------------------------------------------
function forEachBlock(sf, cb) {
  function walk(n, ctx) {
    if (isFunctionLike(n) && n.body) {
      ctx = makeCtx(n);
      if (n.body.kind === K.Block && n.body.statements.length >= 2) cb(n.body, ctx, 'fn-body', n);
      ts.forEachChild(n.body, (c) => walk(c, ctx));
      return;
    }
    if (n.kind === K.Block && ctx && n.parent && !isFunctionLike(n.parent) && n.statements.length >= 2) cb(n, ctx, 'nested', null);
    ts.forEachChild(n, (c) => walk(c, ctx));
  }
  walk(sf, null);
}

// ---------------------------------------------------------------------------------------------------------
// Coarse parts: sibling methods of a class, sibling top-level functions of a file
// ---------------------------------------------------------------------------------------------------------
function unitFootprint(fn) {
  const ctx = makeCtx(fn);
  const st = new State(ctx);
  if (fn.body) {
    if (fn.body.kind === K.Block) fn.body.statements.forEach((s) => visit(s, st));
    else visit(fn.body, st);
  }
  // keep only data that outlives the call: this.*, globals, and heap reached through non-fresh locals/params
  const keep = [];
  for (const a of st.acc) {
    if (a.t === 'var' && a.cls === 'local') continue;
    if (a.t === 'heap' && a.cls === 'local') {
      if (ctx.fresh.has(a.name)) continue;
      keep.push(Object.assign({}, a, { cls: 'param', name: '*param' }));
    } else keep.push(a);
  }
  return { acc: keep, opaque: st.opaque, opaqueNames: st.opaqueNames, ctx };
}
function classifyCoarse(A, B, mode) {
  let sharedKind = null, comm = true, commSure = true;
  for (const a of A.acc) for (const b of B.acc) {
    if (mode === 'OPT' && (a.mid || b.mid)) continue;
    if (a.k !== 'W' && b.k !== 'W') continue;
    let hit = false, kind = null;
    if (a.t === 'var' && b.t === 'var') { hit = a.name === b.name && a.cls === b.cls; kind = 'global'; }
    else if (a.t === 'heap' && b.t === 'heap') {
      if (a.cls === 'param' || b.cls === 'param') {
        hit = mode === 'PES'; kind = 'param-heap';
      } else { hit = a.name === b.name && a.cls === b.cls && pathsOverlap(a.path, b.path); kind = a.cls === 'this' ? 'this-field' : 'global'; }
    }
    if (hit) {
      sharedKind = sharedKind || kind;
      if (!commCompat(a, b)) comm = false;
      if (!(commCompat(a, b) && a.sure && b.sure)) commSure = false;
    }
  }
  if (sharedKind) return { label: 'shared', sub: sharedKind, commAll: comm, commSure };
  if (mode === 'PES') {
    const sh = (F) => F.acc.length > 0;
    if ((A.opaque && (B.opaque || sh(B))) || (B.opaque && sh(A))) return { label: 'opaque' };
  }
  return { label: 'independent' };
}

module.exports = { analyzeBlock, forEachBlock, unitFootprint, classifyCoarse, makeCtx, isFunctionLike, stmtFootprint, K };

'use strict';
// COVERAGE: which real functions use which language features?  (ledger rows Q4, S1 scope)
// Usage: node coverage.js out.json repoDir...
const ts = require('typescript');
const fs = require('fs');
const path = require('path');
const K = ts.SyntaxKind;
const F = ts.TypeFlags;

function listFiles(dir, out = []) {
  for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
    if (e.name.startsWith('.') || e.name === 'node_modules' || e.name === 'dist' || e.name === 'build') continue;
    const p = path.join(dir, e.name);
    if (e.isDirectory()) {
      if (/^(__tests__|tests?|test-d|benchmarks?|examples?|e2e|fixtures?|tmp|docs?|dev|codemods|scripts|tools|playground|__mocks__|mocks?)$/i.test(e.name)) continue;
      listFiles(p, out);
    } else if (/\.(ts|tsx)$/.test(e.name) && !/\.d\.ts$/.test(e.name) &&
      !/\.(test|spec|bench|test-d|tp|gen|generated)\.tsx?$/.test(e.name) &&
      !/^(test|tests|benchmark|bench|setup|vitest\.config|jest\.config)\.tsx?$/.test(e.name)) out.push(p);
  }
  return out;
}

const isFn = n => ts.isFunctionDeclaration(n) || ts.isMethodDeclaration(n) || ts.isArrowFunction(n) ||
  ts.isFunctionExpression(n) || ts.isConstructorDeclaration(n) || ts.isGetAccessor(n) || ts.isSetAccessor(n);

const BUILTIN_GLOBALS = new Set(['Math', 'Number', 'Boolean', 'undefined', 'NaN', 'Infinity', 'isNaN', 'isFinite', 'parseInt', 'parseFloat']);
const OTHER_GLOBALS = new Set(['Array', 'Object', 'String', 'JSON', 'Date', 'Map', 'Set', 'WeakMap', 'WeakSet', 'Promise', 'Error', 'TypeError', 'RangeError', 'console', 'Symbol', 'RegExp', 'BigInt', 'globalThis', 'window', 'document', 'process', 'Intl', 'Reflect', 'Proxy', 'setTimeout', 'clearTimeout', 'structuredClone', 'URL', 'Headers', 'Request', 'Response', 'AbortController', 'fetch']);

function typeKind(t, checker) {
  const f = t.flags;
  if (f & (F.Any | F.Unknown)) return 'dynamic';
  if (f & F.Union) {
    const ks = new Set(t.types.map(x => typeKind(x, checker)));
    ks.delete('nullish');
    if (ks.size === 0) return 'nullish';
    if (ks.size === 1) return [...ks][0];
    if (ks.size === 2 && ks.has('number') && ks.has('boolean')) return 'scalar';
    return 'mixed';
  }
  if (f & (F.Undefined | F.Null | F.Void | F.Never)) return 'nullish';
  if (f & (F.NumberLike)) return 'number';
  if (f & (F.BooleanLike)) return 'boolean';
  if (f & (F.StringLike)) return 'string';
  if (f & (F.BigIntLike)) return 'bigint';
  if (f & F.TypeParameter) return 'generic';
  if (f & F.Object) {
    if (checker.isArrayType(t) || checker.isTupleType(t)) {
      const el = t.typeArguments || (checker.getTypeArguments ? checker.getTypeArguments(t) : []);
      const ek = el && el[0] ? typeKind(el[0], checker) : 'dynamic';
      return 'array<' + ek + '>';
    }
    if (t.getCallSignatures && t.getCallSignatures().length) return 'function';
    return 'object';
  }
  return 'other';
}

const results = {};
for (const repo of process.argv.slice(3)) {
  const files = listFiles(repo).map(f => path.resolve(f));
  const fileSet = new Set(files);
  const program = ts.createProgram(files, { noEmit: true, skipLibCheck: true, allowJs: false, target: ts.ScriptTarget.ES2022, module: ts.ModuleKind.ESNext, moduleResolution: ts.ModuleResolutionKind.Bundler, strict: false, noResolve: false, types: [] });
  const checker = program.getTypeChecker();
  const funcs = [];
  for (const sf of program.getSourceFiles()) {
    if (!fileSet.has(path.resolve(sf.fileName))) continue;
    const visit = node => {
      if (isFn(node) && node.body) funcs.push(analyze(node, sf));
      ts.forEachChild(node, visit);
    };
    visit(sf);
  }
  function analyze(fn, sf) {
    const flags = {};
    const set = (k) => { flags[k] = true; };
    const nameOf = fn.name ? fn.name.getText(sf) : '<anon>';
    const start = sf.getLineAndCharacterOfPosition(fn.getStart(sf)).line + 1;
    const end = sf.getLineAndCharacterOfPosition(fn.getEnd()).line + 1;
    const text = fn.getText(sf);
    const sigKinds = [];
    for (const p of fn.parameters) {
      let k = typeKind(checker.getTypeAtLocation(p), checker);
      if (p.dotDotDotToken) k = 'rest:' + k;
      if (ts.isObjectBindingPattern(p.name) || ts.isArrayBindingPattern(p.name)) set('destructure');
      sigKinds.push(k);
    }
    let retKind = 'void';
    const sig = checker.getSignatureFromDeclaration(fn);
    if (sig) retKind = typeKind(checker.getReturnTypeOfSignature(sig), checker);
    if (fn.modifiers && fn.modifiers.some(m => m.kind === K.AsyncKeyword)) set('async');
    if (fn.asteriskToken) set('generator');
    const body = fn.body;
    const inFn = (decl) => decl && decl.getSourceFile() === sf && decl.pos >= fn.pos && decl.end <= fn.end;
    const walk = (n, depth) => {
      if (n !== fn && isFn(n)) { set('closure'); return; } // do not look inside nested functions
      switch (n.kind) {
        case K.ForStatement: case K.WhileStatement: case K.DoStatement: set('loop'); break;
        case K.ForOfStatement: set('loop'); set('forof'); break;
        case K.ForInStatement: set('loop'); set('forin'); break;
        case K.TryStatement: set('try'); break;
        case K.ThrowStatement: set('throw'); break;
        case K.AwaitExpression: set('async'); break;
        case K.YieldExpression: set('generator'); break;
        case K.RegularExpressionLiteral: set('regex'); break;
        case K.TemplateExpression: case K.NoSubstitutionTemplateLiteral: set('string'); break;
        case K.StringLiteral: set('string'); break;
        case K.NewExpression: set('new'); break;
        case K.ThisKeyword: set('this'); break;
        case K.SpreadElement: case K.SpreadAssignment: set('spread'); break;
        case K.ObjectBindingPattern: case K.ArrayBindingPattern: set('destructure'); break;
        case K.ObjectLiteralExpression: set('object'); break;
        case K.ArrayLiteralExpression: set('array'); break;
        case K.TypeOfExpression: case K.DeleteExpression: set('dynamicop'); break;
        case K.BigIntLiteral: set('bigint'); break;
        case K.NumericLiteral: if (!/^\d+$/.test(n.text) || Number(n.text) > 9007199254740991) set('floatlit'); break;
        case K.QuestionDotToken: set('optional'); break;
        case K.AsExpression: case K.TypeAssertionExpression: case K.NonNullExpression: case K.SatisfiesExpression: break;
        case K.BinaryExpression: {
          const op = n.operatorToken.kind;
          if (op === K.SlashToken || op === K.SlashEqualsToken) set('div');
          else if (op === K.PercentToken || op === K.PercentEqualsToken) set('mod');
          else if (op === K.AsteriskAsteriskToken) set('pow');
          else if (op === K.AmpersandToken || op === K.BarToken || op === K.CaretToken || op === K.LessThanLessThanToken || op === K.GreaterThanGreaterThanToken || op === K.GreaterThanGreaterThanGreaterThanToken ||
            op === K.AmpersandEqualsToken || op === K.BarEqualsToken || op === K.CaretEqualsToken || op === K.LessThanLessThanEqualsToken || op === K.GreaterThanGreaterThanEqualsToken) set('bitwise');
          else if (op === K.QuestionQuestionToken || op === K.QuestionQuestionEqualsToken) set('optional');
          else if (op === K.InstanceOfKeyword || op === K.InKeyword) set('dynamicop');
          else if (op === K.EqualsEqualsToken || op === K.ExclamationEqualsToken) set('looseeq');
          break;
        }
        case K.PrefixUnaryExpression: case K.PostfixUnaryExpression: break;
        case K.ElementAccessExpression: set('index'); break;
        case K.PropertyAccessExpression: {
          const name = n.name.text;
          if (name === 'length') set('length');
          else if (!(ts.isIdentifier(n.expression) && n.expression.text === 'Math')) set('prop');
          break;
        }
        case K.CallExpression: {
          const callee = n.expression;
          if (ts.isPropertyAccessExpression(callee)) {
            if (ts.isIdentifier(callee.expression) && callee.expression.text === 'Math') set('math');
            else set('methodcall');
          } else if (ts.isIdentifier(callee)) {
            const sym = checker.getSymbolAtLocation(callee);
            const decl = sym && sym.declarations && sym.declarations[0];
            if (callee.text === 'parseInt' || callee.text === 'parseFloat' || callee.text === 'isNaN' || callee.text === 'isFinite' || callee.text === 'Number' || callee.text === 'Boolean') set('math');
            else if (decl && inFn(decl)) set('calllocal');
            else set('callouter');
          } else set('calldynamic');
          break;
        }
        case K.Identifier: {
          const p = n.parent;
          if (p && ((ts.isPropertyAccessExpression(p) && p.name === n) || (ts.isPropertyAssignment(p) && p.name === n) ||
            (ts.isBindingElement(p) && p.propertyName === n) || (ts.isParameter(p) && p.name === n) ||
            (ts.isVariableDeclaration(p) && p.name === n) || (ts.isLabeledStatement(p)) || ts.isBreakOrContinueStatement(p) ||
            (ts.isPropertySignature(p)) || (ts.isTypeReferenceNode(p)) || (ts.isMethodDeclaration(p) && p.name === n) ||
            (ts.isShorthandPropertyAssignment(p) && false))) break;
          const sym = checker.getSymbolAtLocation(n);
          const decl = sym && sym.declarations && sym.declarations[0];
          if (!decl) {
            if (BUILTIN_GLOBALS.has(n.text) || n.text === 'arguments') { if (n.text === 'arguments') set('dynamicop'); }
            else if (OTHER_GLOBALS.has(n.text)) set('globalobj');
            else set('unresolved');
          } else if (inFn(decl)) { /* local */ }
          else if (decl.getSourceFile().hasNoDefaultLib || /lib\..*\.d\.ts$/.test(decl.getSourceFile().fileName)) {
            if (BUILTIN_GLOBALS.has(n.text)) {} else set('globalobj');
          } else set('outer');
          break;
        }
      }
      // type-driven flags on expressions
      if (ts.isExpression(n) && !ts.isOmittedExpression(n) && n.kind !== K.Identifier || n.kind === K.Identifier) {
        let t; try { t = checker.getTypeAtLocation(n); } catch (e) { t = null; }
        if (t) {
          const k = typeKind(t, checker);
          if (k === 'string') set('string');
          else if (k === 'dynamic') set('dynamic');
          else if (k === 'object' || k === 'generic' || k === 'mixed' || k === 'other') {
            if (!(ts.isIdentifier(n) && false)) set('object');
          }
          else if (k === 'function') set('funcvalue');
          else if (k.startsWith('array<')) set('array');
        }
      }
      ts.forEachChild(n, c => walk(c, depth + 1));
    };
    walk(body, 0);
    for (const p of fn.parameters) if (p.initializer) walk(p.initializer, 0);
    if (ts.isConstructorDeclaration(fn)) set('this');
    return { file: path.relative(repo, sf.fileName), name: nameOf, start, lines: end - start + 1, chars: text.length, sig: sigKinds, ret: retKind, flags: Object.keys(flags).sort() };
  }
  results[path.basename(repo)] = { files: files.length, funcs };
  console.error(`${path.basename(repo)}: ${files.length} files, ${funcs.length} functions`);
}
fs.writeFileSync(process.argv[2], JSON.stringify(results));

// LW1 census: parse the 20 frozen libraries (TypeScript compiler API) and tag every construct / runtime call per benchmark function.
// usage: node census.mjs   -> writes ../out/census.json
import { createRequire } from 'node:module';
import { readFileSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
const here = dirname(fileURLToPath(import.meta.url));
const AI = join(here, '..', '..');
const ts = createRequire(join(AI, 'tsmeasure/tools/package.json'))('typescript');
const table = JSON.parse(readFileSync(join(AI, 'rb1/out/table_final.json'), 'utf8'));
const K = ts.SyntaxKind;

// ---- locate function nodes of a file: top-level declarations (any depth of statements outside functions), var-assigned fns, exports.x = fn
function findFns(sf) {
  const out = []; // {name, node}
  const add = (name, node) => out.push({ name, node });
  const isFn = n => n && (ts.isFunctionDeclaration(n) || ts.isFunctionExpression(n) || ts.isArrowFunction(n));
  const unwrap = n => { while (n && (ts.isParenthesizedExpression(n) || ts.isAsExpression(n))) n = n.expression; return n; };
  const visitTop = (n) => {
    if (ts.isFunctionDeclaration(n) && n.name) { add(n.name.text, n); return; }
    if (ts.isFunctionDeclaration(n) && !n.name) { add('default', n); return; }
    if (ts.isVariableStatement(n)) for (const d of n.declarationList.declarations) { const i = unwrap(d.initializer); if (isFn(i) && ts.isIdentifier(d.name)) add(d.name.text, i); }
    if (ts.isExpressionStatement(n) && ts.isBinaryExpression(n.expression) && n.expression.operatorToken.kind === K.EqualsToken) {
      const l = n.expression.left, r = unwrap(n.expression.right);
      const ln = l.getText(sf);
      if (isFn(r)) { add(ln, r); const m = /^(?:module\.)?exports\.(\w+)$/.exec(ln); if (m) add(m[1], r); if (r.name) add(r.name.text, r); }
    }
    if (ts.isExportAssignment(n)) { const e = unwrap(n.expression); if (isFn(e)) add('default', e); }
    if (ts.isBlock(n) || ts.isModuleBlock(n)) n.statements.forEach(visitTop);
    if (ts.isExpressionStatement(n)) { // IIFE wrappers
      let e = unwrap(n.expression); if (ts.isCallExpression(e)) { const f = unwrap(e.expression); if (isFn(f) && f.body && ts.isBlock(f.body)) f.body.statements.forEach(visitTop); }
    }
  };
  sf.statements.forEach(visitTop);
  return out;
}

const BITOPS = new Set([K.AmpersandToken, K.BarToken, K.CaretToken, K.LessThanLessThanToken, K.GreaterThanGreaterThanToken, K.GreaterThanGreaterThanGreaterThanToken,
  K.AmpersandEqualsToken, K.BarEqualsToken, K.CaretEqualsToken, K.LessThanLessThanEqualsToken, K.GreaterThanGreaterThanEqualsToken, K.GreaterThanGreaterThanGreaterThanEqualsToken]);
const GLOBALS = new Set(['Math', 'JSON', 'Object', 'Array', 'Number', 'String', 'Date', 'Boolean', 'Symbol', 'Buffer', 'Error', 'TypeError', 'RangeError', 'SyntaxError', 'RegExp', 'Map', 'Set', 'WeakMap', 'parseInt', 'parseFloat', 'isNaN', 'isFinite', 'Infinity', 'NaN', 'undefined', 'console', 'require', 'BigInt', 'Uint8Array', 'Function', 'Reflect', 'Proxy', 'encodeURIComponent', 'decodeURIComponent', 'escape', 'unescape', 'process', 'module', 'exports', 'Promise', 'Intl', 'globalThis']);

function analyse(fnNode, sf, moduleNames, selfNames) {
  const tags = new Map(); // tag -> count
  const t = (k, n = 1) => tags.set(k, (tags.get(k) || 0) + n);
  const locals = new Set();
  const collectBinding = (b) => { if (ts.isIdentifier(b)) locals.add(b.text); else if (ts.isObjectBindingPattern(b) || ts.isArrayBindingPattern(b)) b.elements.forEach(e => { if (!ts.isOmittedExpression(e)) collectBinding(e.name); }); };
  const declsIn = (n) => { if (ts.isVariableDeclaration(n)) collectBinding(n.name); if (ts.isParameter(n)) collectBinding(n.name); if (ts.isFunctionDeclaration(n) && n.name) locals.add(n.name.text); if (ts.isCatchClause(n) && n.variableDeclaration) collectBinding(n.variableDeclaration.name); ts.forEachChild(n, declsIn); };
  declsIn(fnNode);
  const isStrLit = n => ts.isStringLiteral(n) || ts.isNoSubstitutionTemplateLiteral(n);
  const visit = (n, depth, inNestedFn) => {
    switch (n.kind) {
      case K.ForStatement: t('loop.for'); break;
      case K.ForOfStatement: t('loop.for-of'); break;
      case K.ForInStatement: t('loop.for-in'); break;
      case K.WhileStatement: t('loop.while'); break;
      case K.DoStatement: t('loop.do-while'); break;
      case K.BreakStatement: t(n.label ? 'ctl.break-label' : 'ctl.break'); break;
      case K.ContinueStatement: t(n.label ? 'ctl.continue-label' : 'ctl.continue'); break;
      case K.LabeledStatement: t('ctl.labelled'); break;
      case K.SwitchStatement: t('ctl.switch'); break;
      case K.TryStatement: t('err.try'); if (n.catchClause) t('err.catch'); if (n.finallyBlock) t('err.finally'); break;
      case K.ThrowStatement: t('err.throw'); break;
      case K.ConditionalExpression: t('op.ternary'); break;
      case K.IfStatement: t('ctl.if'); break;
      case K.ReturnStatement: t('ctl.return'); break;
      case K.SpreadElement: t(n.parent && ts.isCallExpression(n.parent) ? 'spread.call' : 'spread.array'); break;
      case K.SpreadAssignment: t('spread.object'); break;
      case K.ObjectBindingPattern: t('destructure.object'); break;
      case K.ArrayBindingPattern: t('destructure.array'); break;
      case K.TemplateExpression: t('str.template'); break;
      case K.TaggedTemplateExpression: t('str.tagged-template'); break;
      case K.RegularExpressionLiteral: t('regex.literal'); break;
      case K.ArrowFunction: if (depth > 0) t('closure.arrow'); break;
      case K.FunctionExpression: if (depth > 0) t('closure.function-expr'); break;
      case K.FunctionDeclaration: if (depth > 0) t('closure.nested-decl'); break;
      case K.ClassDeclaration: case K.ClassExpression: t('class.decl'); break;
      case K.GetAccessor: case K.SetAccessor: t('class.accessor'); break;
      case K.ThisKeyword: t('this'); break;
      case K.AwaitExpression: t('async.await'); break;
      case K.YieldExpression: t('generator.yield'); break;
      case K.TypeOfExpression: t('op.typeof'); break;
      case K.DeleteExpression: t('obj.delete'); break;
      case K.VoidExpression: t('op.void'); break;
      case K.NonNullExpression: break;
      case K.PrefixUnaryExpression:
        if (n.operator === K.TildeToken) t('bit.not');
        if (n.operator === K.PlusPlusToken || n.operator === K.MinusMinusToken) t('op.incdec');
        if (n.operator === K.PlusToken) t('coerce.unary-plus');
        if (n.operator === K.ExclamationToken) t('op.not');
        if (n.operator === K.MinusToken) t('op.neg');
        break;
      case K.PostfixUnaryExpression: t('op.incdec'); break;
      case K.ElementAccessExpression: t(n.questionDotToken ? 'optchain' : 'obj.computed-member'); break;
      case K.PropertyAccessExpression: if (n.questionDotToken) t('optchain'); break;
      case K.ObjectLiteralExpression: t('obj.literal'); break;
      case K.ArrayLiteralExpression: t('arr.literal'); break;
      case K.CommaListExpression: break;
      case K.NewExpression: {
        const nm = n.expression.getText(sf); t('new.' + nm); if (nm === 'RegExp') t('regex.new-RegExp');
        break;
      }
      case K.Parameter: if (n.initializer) t('param.default'); if (n.dotDotDotToken) t('param.rest'); break;
      case K.CallExpression: {
        const c = n.expression;
        if (n.questionDotToken) t('optchain');
        if (ts.isPropertyAccessExpression(c)) {
          const rcv = c.expression, nm = c.name.text;
          if (ts.isIdentifier(rcv) && GLOBALS.has(rcv.text) && !locals.has(rcv.text)) t('call.' + rcv.text + '.' + nm);
          else if (ts.isIdentifier(rcv) && moduleNames.has(rcv.text) && !locals.has(rcv.text)) t('call.module-object.' + nm);
          else if (ts.isRegularExpressionLiteral(rcv)) t('call.regex.' + nm);
          else if (isStrLit(rcv)) t('call.method.' + nm);
          else t('call.method.' + nm);
          if (nm === 'call' || nm === 'apply' || nm === 'bind') t('call.fn-' + nm);
        } else if (ts.isIdentifier(c)) {
          const nm = c.text;
          if (GLOBALS.has(nm) && !locals.has(nm)) t('call.' + nm);
          else if (selfNames.has(nm) && !locals.has(nm)) { t('call.other-fn'); }
          else if (locals.has(nm)) t('call.local-fn');
          else if (moduleNames.has(nm)) t('call.other-fn');
          else t('call.free-' + nm);
        } else t('call.dynamic');
        break;
      }
      case K.BinaryExpression: {
        const o = n.operatorToken.kind;
        if (BITOPS.has(o)) t('bit.' + ts.tokenToString(o));
        else if (o === K.InstanceOfKeyword) t('op.instanceof');
        else if (o === K.InKeyword) t('op.in');
        else if (o === K.QuestionQuestionToken || o === K.QuestionQuestionEqualsToken) t('op.nullish');
        else if (o === K.AmpersandAmpersandToken || o === K.BarBarToken) t('op.logical');
        else if (o === K.AsteriskAsteriskToken) t('math.exponent-op');
        else if (o === K.CommaToken) t('op.comma');
        else if (o === K.EqualsEqualsToken || o === K.ExclamationEqualsToken) t('op.loose-eq');
        else if (o === K.EqualsEqualsEqualsToken || o === K.ExclamationEqualsEqualsToken) t('op.strict-eq');
        else if (o === K.PlusToken) t('op.plus');
        else if (o === K.PlusEqualsToken) { t('op.compound-assign'); t('op.plus'); }
        else if (o >= K.FirstCompoundAssignment && o <= K.LastCompoundAssignment) t('op.compound-assign');
        if (o === K.EqualsToken) {
          const l = n.left;
          if (ts.isIdentifier(l)) t(locals.has(l.text) ? 'assign.local' : 'assign.outer-var');
          else if (ts.isPropertyAccessExpression(l) || ts.isElementAccessExpression(l)) t('assign.member');
          else if (ts.isObjectLiteralExpression(l) || ts.isArrayLiteralExpression(l)) t('destructure.assign');
        }
        if (o >= K.FirstCompoundAssignment && o <= K.LastCompoundAssignment) {
          const l = n.left; if (ts.isPropertyAccessExpression(l) || ts.isElementAccessExpression(l)) t('assign.member'); else if (ts.isIdentifier(l)) t(locals.has(l.text) ? 'assign.local' : 'assign.outer-var');
        }
        break;
      }
      case K.Identifier: {
        const nm = n.text;
        if (nm === 'arguments' && !locals.has(nm)) t('this.arguments');
        if (selfNames.has(nm) && !locals.has(nm) && n.parent && !(ts.isPropertyAccessExpression(n.parent) && n.parent.name === n)) {
          if (!(ts.isCallExpression(n.parent) && n.parent.expression === n)) t('ref.other-fn-value');
        }
        break;
      }
      case K.NumericLiteral: if (/^0[xXbBoO]/.test(n.text)) t('lit.radix'); break;
      case K.BigIntLiteral: t('lit.bigint'); break;
    }
    // module-level constant reads
    if (ts.isIdentifier(n) && !locals.has(n.text) && moduleNames.has(n.text) && !(n.parent && ts.isPropertyAccessExpression(n.parent) && n.parent.name === n) && !(n.parent && ts.isPropertyAssignment(n.parent) && n.parent.name === n) && !(ts.isCallExpression(n.parent) && n.parent.expression === n)) t('ref.module-const');
    ts.forEachChild(n, c => visit(c, depth + (ts.isFunctionLike(c) ? 1 : 0), inNestedFn));
  };
  ts.forEachChild(fnNode, c => visit(c, ts.isFunctionLike(c) ? 1 : 0, false));
  if (fnNode.parameters) fnNode.parameters.forEach(p => { if (ts.isObjectBindingPattern(p.name)) t('destructure.param'); if (ts.isArrayBindingPattern(p.name)) t('destructure.param'); });
  // direct recursion
  const nm = fnNode.name ? fnNode.name.text : null;
  return { tags: Object.fromEntries(tags), nParams: fnNode.parameters ? fnNode.parameters.length : 0, lines: sf.getLineAndCharacterOfPosition(fnNode.end).line - sf.getLineAndCharacterOfPosition(fnNode.getStart(sf)).line + 1, fnName: nm };
}

const results = [];
const fileCache = {};
for (const row of table) {
  const path = join(AI, 'rb1/repos', row.lib, 'package', row.file);
  let info = fileCache[path];
  if (!info) {
    const text = readFileSync(path, 'utf8');
    const sf = ts.createSourceFile(path, text, ts.ScriptTarget.ES2022, true, ts.ScriptKind.JS);
    const fns = findFns(sf);
    const moduleNames = new Set(); // module-level names that are NOT functions we know
    const walkDecl = (n) => { if (ts.isVariableStatement(n)) for (const d of n.declarationList.declarations) if (ts.isIdentifier(d.name)) moduleNames.add(d.name.text); if (ts.isImportDeclaration(n) && n.importClause) { const ic = n.importClause; if (ic.name) moduleNames.add(ic.name.text); if (ic.namedBindings && ts.isNamedImports(ic.namedBindings)) ic.namedBindings.elements.forEach(e => moduleNames.add(e.name.text)); } };
    sf.statements.forEach(walkDecl);
    const selfNames = new Set(fns.map(f => f.name));
    info = fileCache[path] = { sf, fns, moduleNames, selfNames, text };
  }
  let cands = info.fns.filter(f => f.name === row.name || (row.name === 'module.exports' && /^module\.exports$|^default$/.test(f.name)));
  if (!cands.length && row.name === 'module.exports') cands = info.fns.filter(f => f.name === 'module.exports' || f.name === 'default');
  if (!cands.length) { results.push({ lib: row.lib, file: row.file, name: row.name, found: false }); continue; }
  // choose by parameter count when several (module.exports duplicates, same-named in different scopes)
  const want = (row.types || []).length;
  let c = cands.find(x => x.node.parameters.length === want) || cands[0];
  const a = analyse(c.node, info.sf, info.moduleNames, info.selfNames);
  // recursion: function calls its own name
  const nmSelf = c.name;
  if (nmSelf && a.tags['call.other-fn']) { /* refine: self recursion check */ }
  const body = c.node.getText(info.sf);
  const rec = nmSelf && new RegExp('(?<![\\w.$])' + nmSelf.replace(/[.$]/g, '\\$&') + '\\s*\\(').test(body.slice(body.indexOf('{')));
  if (rec) a.tags['recursion.self'] = 1;
  results.push({ lib: row.lib, file: row.file, name: row.name, public: row.public, found: true, status: row.status, ...a });
}
writeFileSync(join(here, '..', 'out', 'census.json'), JSON.stringify(results, null, 1));
console.log('functions', results.length, 'found', results.filter(r => r.found).length, 'missing', results.filter(r => !r.found).map(r => r.lib + ':' + r.name).join(' '));

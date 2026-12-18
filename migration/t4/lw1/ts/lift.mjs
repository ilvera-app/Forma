// LW1 lifter (TEST TOOL): JavaScript source -> LW1 concept terms (see ../LANGUAGE.md).
// Used here to prove the language is wide enough: lift a real library, evaluate the lifted terms with lw1.mjs, compare with node.
// Anything not expressible is recorded in `unsupported` (never silently dropped); the statement then becomes ["empty"].
import { createRequire } from 'node:module';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
const here = dirname(fileURLToPath(import.meta.url));
export const ts = createRequire(join(here, '../../tsmeasure/tools/package.json'))('typescript');
const K = ts.SyntaxKind;

const BINOP = new Map([[K.PlusToken, 'add'], [K.MinusToken, 'sub'], [K.AsteriskToken, 'mul'], [K.SlashToken, 'div'], [K.PercentToken, 'mod'], [K.AsteriskAsteriskToken, 'pow'],
  [K.AmpersandToken, 'band'], [K.BarToken, 'bor'], [K.CaretToken, 'bxor'], [K.LessThanLessThanToken, 'shl'], [K.GreaterThanGreaterThanToken, 'shr'], [K.GreaterThanGreaterThanGreaterThanToken, 'ushr'],
  [K.LessThanToken, 'lt'], [K.LessThanEqualsToken, 'le'], [K.GreaterThanToken, 'gt'], [K.GreaterThanEqualsToken, 'ge'],
  [K.EqualsEqualsEqualsToken, 'seq'], [K.ExclamationEqualsEqualsToken, 'sne'], [K.EqualsEqualsToken, 'leq'], [K.ExclamationEqualsToken, 'lne'], [K.InKeyword, 'in'], [K.InstanceOfKeyword, 'instanceof']]);
const ASSIGN = new Map([[K.EqualsToken, '='], [K.PlusEqualsToken, '+='], [K.MinusEqualsToken, '-='], [K.AsteriskEqualsToken, '*='], [K.SlashEqualsToken, '/='], [K.PercentEqualsToken, '%='], [K.AsteriskAsteriskEqualsToken, '**='],
  [K.AmpersandEqualsToken, '&='], [K.BarEqualsToken, '|='], [K.CaretEqualsToken, '^='], [K.LessThanLessThanEqualsToken, '<<='], [K.GreaterThanGreaterThanEqualsToken, '>>='], [K.GreaterThanGreaterThanGreaterThanEqualsToken, '>>>='],
  [K.AmpersandAmpersandEqualsToken, '&&='], [K.BarBarEqualsToken, '||='], [K.QuestionQuestionEqualsToken, '??=']]);

export function liftSource(text, file = 'x.js') {
  const sf = ts.createSourceFile(file, text, ts.ScriptTarget.ES2022, true, ts.ScriptKind.JS);
  const unsupported = [];
  const U = (n, why) => { unsupported.push({ kind: ts.SyntaxKind[n.kind], why: why || '', text: n.getText(sf).slice(0, 80), pos: n.getStart(sf), end: n.end }); throw new Unsup(); };
  class Unsup extends Error { }
  const num = (x) => ['num', Object.is(x, -0) ? '-0' : Number.isNaN(x) ? 'NaN' : x === Infinity ? 'Infinity' : x === -Infinity ? '-Infinity' : x];
  const strKey = (n) => ts.isIdentifier(n) ? ['str', n.text] : ts.isStringLiteral(n) || ts.isNoSubstitutionTemplateLiteral(n) ? ['str', n.text] : ts.isNumericLiteral(n) ? ['str', String(Number(n.text))] : ts.isComputedPropertyName(n) ? expr(n.expression) : U(n, 'key');
  const isChain = (n) => (n.flags & ts.NodeFlags.OptionalChain) !== 0;
  const partOfChain = (n) => { const p = n.parent; return p && isChain(p) && (ts.isPropertyAccessExpression(p) || ts.isElementAccessExpression(p) || ts.isCallExpression(p)) && p.expression === n; };

  function pat(n, mode) { // binding pattern or identifier -> P
    if (ts.isIdentifier(n)) return ['pvar', n.text];
    if (ts.isObjectBindingPattern(n)) {
      const props = []; let rest = null;
      for (const el of n.elements) {
        if (el.dotDotDotToken) { rest = el.name.text; continue; }
        const key = el.propertyName ? strKey(el.propertyName) : ['str', el.name.text];
        let p = pat(el.name); if (el.initializer) p = ['pdef', p, expr(el.initializer)];
        props.push([key, p]);
      }
      return ['pobj', props, rest];
    }
    if (ts.isArrayBindingPattern(n)) {
      const els = []; let rest = null;
      for (const el of n.elements) {
        if (ts.isOmittedExpression(el)) { els.push(null); continue; }
        if (el.dotDotDotToken) { rest = pat(el.name); continue; }
        let p = pat(el.name); if (el.initializer) p = ['pdef', p, expr(el.initializer)];
        els.push(p);
      }
      return ['parr', els, rest];
    }
    return U(n, 'pattern');
  }
  function target(n) {
    while (ts.isParenthesizedExpression(n)) n = n.expression;
    if (ts.isIdentifier(n)) return ['var', n.text];
    if (ts.isPropertyAccessExpression(n)) return ['get', expr(n.expression), ['str', n.name.text], false];
    if (ts.isElementAccessExpression(n)) return ['get', expr(n.expression), expr(n.argumentExpression), false];
    return U(n, 'assign-target');
  }
  function fn(n) {
    const params = n.parameters.map(p => ({ pat: pat(p.name), def: p.initializer ? expr(p.initializer) : null, rest: !!p.dotDotDotToken }));
    if (n.asteriskToken) U(n, 'generator'); if (n.modifiers && n.modifiers.some(m => m.kind === K.AsyncKeyword)) U(n, 'async');
    const arrow = ts.isArrowFunction(n);
    if (n.body && ts.isBlock(n.body)) { const strict = n.body.statements.some(s => ts.isExpressionStatement(s) && ts.isStringLiteral(s.expression) && s.expression.text === 'use strict'); return { name: n.name ? n.name.text : null, params, body: n.body.statements.map(stmtSafe).flat(), arrow, exprBody: false, strict, selfBind: ts.isFunctionExpression(n) && !!n.name }; }
    return { name: null, params, body: expr(n.body), arrow, exprBody: true };
  }
  function srcOf(c) { const t = c.getText(sf); return t.length < 60 && /^[\w$.\[\]'"]+$/.test(t) ? t : null; }   // callee text for V8-style 'x is not a function' messages
  function args(list) { return list.map(a => ts.isSpreadElement(a) ? ['spread', expr(a.expression)] : expr(a)); }
  function expr(n) {
    let r = expr0(n);
    if (isChain(n) && !partOfChain(n) && (ts.isPropertyAccessExpression(n) || ts.isElementAccessExpression(n) || ts.isCallExpression(n))) r = ['opt-chain', r];
    return r;
  }
  function expr0(n) {
    switch (n.kind) {
      case K.ParenthesizedExpression: case K.NonNullExpression: case K.AsExpression: case K.TypeAssertionExpression: return expr(n.expression);
      case K.NumericLiteral: return num(Number(n.text.replace(/_/g, '')));
      case K.BigIntLiteral: return ['bigint', n.text.replace(/n$/, '')];
      case K.StringLiteral: case K.NoSubstitutionTemplateLiteral: return ['str', n.text];
      case K.TrueKeyword: return ['bool', true]; case K.FalseKeyword: return ['bool', false]; case K.NullKeyword: return ['null'];
      case K.ThisKeyword: return ['this'];
      case K.RegularExpressionLiteral: { const t = n.text; const i = t.lastIndexOf('/'); return ['regex', t.slice(1, i), t.slice(i + 1)]; }
      case K.Identifier: { const t = n.text; if (t === 'undefined') return ['undef']; if (t === 'NaN') return num(NaN); if (t === 'Infinity') return num(Infinity); if (t === 'arguments') return ['args']; return ['var', t]; }
      case K.TemplateExpression: { const strs = [n.head.text], es = []; for (const sp of n.templateSpans) { es.push(expr(sp.expression)); strs.push(sp.literal.text); } return ['tpl', strs, es]; }
      case K.ArrayLiteralExpression: return ['arr', n.elements.map(e => ts.isSpreadElement(e) ? ['spread', expr(e.expression)] : ts.isOmittedExpression(e) ? ['hole'] : expr(e))];
      case K.ObjectLiteralExpression: {
        const ps = [];
        for (const p of n.properties) {
          if (ts.isPropertyAssignment(p)) ps.push(['kv', strKey(p.name), expr(p.initializer), ts.isComputedPropertyName(p.name) ? 'computed' : 'plain']);
          else if (ts.isShorthandPropertyAssignment(p)) ps.push(['kv', ['str', p.name.text], ['var', p.name.text], 'plain']);
          else if (ts.isSpreadAssignment(p)) ps.push(['spread', expr(p.expression)]);
          else if (ts.isMethodDeclaration(p)) ps.push(['kv', strKey(p.name), ['fn', fn(p)], 'plain']);
          else if (ts.isGetAccessor(p)) ps.push(['getter', strKey(p.name), fn(p)]);
          else if (ts.isSetAccessor(p)) ps.push(['setter', strKey(p.name), fn(p)]);
          else U(p, 'object-member');
        }
        return ['obj', ps];
      }
      case K.FunctionExpression: case K.ArrowFunction: return ['fn', fn(n)];
      case K.PrefixUnaryExpression: {
        const o = n.operator, a = n.operand;
        if (o === K.PlusPlusToken) return ['update', '++', true, target(a)]; if (o === K.MinusMinusToken) return ['update', '--', true, target(a)];
        if (o === K.MinusToken && ts.isNumericLiteral(a)) return num(-Number(a.text.replace(/_/g, '')));
        return ['un', o === K.MinusToken ? 'neg' : o === K.PlusToken ? 'pos' : o === K.ExclamationToken ? 'not' : o === K.TildeToken ? 'bitnot' : U(n), expr(a)];
      }
      case K.PostfixUnaryExpression: return ['update', n.operator === K.PlusPlusToken ? '++' : '--', false, target(n.operand)];
      case K.TypeOfExpression: return ['un', 'typeof', expr(n.expression)];
      case K.VoidExpression: return ['un', 'void', expr(n.expression)];
      case K.DeleteExpression: return ['delete', target(n.expression)];
      case K.ConditionalExpression: return ['cond', expr(n.condition), expr(n.whenTrue), expr(n.whenFalse)];
      case K.BinaryExpression: {
        const o = n.operatorToken.kind;
        if (o === K.AmpersandAmpersandToken) return ['and', expr(n.left), expr(n.right)];
        if (o === K.BarBarToken) return ['or', expr(n.left), expr(n.right)];
        if (o === K.QuestionQuestionToken) return ['nullish', expr(n.left), expr(n.right)];
        if (o === K.CommaToken) { const parts = []; const flat = (x) => { if (ts.isBinaryExpression(x) && x.operatorToken.kind === K.CommaToken) { flat(x.left); flat(x.right); } else parts.push(expr(x)); }; flat(n); return ['seq', parts]; }
        if (ASSIGN.has(o)) {
          let t; const l = n.left;
          if (o === K.EqualsToken && (ts.isObjectLiteralExpression(l) || ts.isArrayLiteralExpression(l))) t = assignPat(l); else t = target(l);
          return ['assign', ASSIGN.get(o), t, expr(n.right)];
        }
        if (BINOP.has(o)) return ['bin', BINOP.get(o), expr(n.left), expr(n.right)];
        return U(n, 'binary op');
      }
      case K.PropertyAccessExpression: return ['get', expr(n.expression), ['str', n.name.text], !!n.questionDotToken];
      case K.ElementAccessExpression: return ['get', expr(n.expression), expr(n.argumentExpression), !!n.questionDotToken];
      case K.CallExpression: {
        let c = n.expression; while (ts.isParenthesizedExpression(c) && (ts.isPropertyAccessExpression(c.expression) || ts.isElementAccessExpression(c.expression))) c = c.expression;
        if (c.kind === K.SuperKeyword) return U(n, 'super');
        if (ts.isPropertyAccessExpression(c)) return ['mcall', expr(c.expression), c.name.text, args(n.arguments), !!c.questionDotToken || !!n.questionDotToken, srcOf(c)];
        if (ts.isElementAccessExpression(c)) return ['mcall', expr(c.expression), expr(c.argumentExpression), args(n.arguments), !!c.questionDotToken || !!n.questionDotToken, srcOf(c)];
        return ['call', expr(c), args(n.arguments), !!n.questionDotToken, srcOf(c)];
      }
      case K.NewExpression: return ['new', expr(n.expression), n.arguments ? args(n.arguments) : [], srcOf(n.expression)];
      case K.SpreadElement: return U(n, 'spread');
      case K.AwaitExpression: return U(n, 'await'); case K.YieldExpression: return U(n, 'yield');
      case K.ClassExpression: return U(n, 'class');
      case K.TaggedTemplateExpression: return U(n, 'tagged-template');
    }
    return U(n, 'expression');
  }
  function assignPat(l) { // destructuring assignment target
    if (ts.isObjectLiteralExpression(l)) {
      const ps = []; let rest = null;
      for (const p of l.properties) {
        if (ts.isShorthandPropertyAssignment(p)) { let q = ['var', p.name.text]; if (p.objectAssignmentInitializer) q = ['pdef', q, expr(p.objectAssignmentInitializer)]; ps.push([['str', p.name.text], q]); }
        else if (ts.isPropertyAssignment(p)) { let v = p.initializer, d = null; if (ts.isBinaryExpression(v) && v.operatorToken.kind === K.EqualsToken) { d = expr(v.right); v = v.left; } let q = ts.isObjectLiteralExpression(v) || ts.isArrayLiteralExpression(v) ? assignPat(v) : target(v); if (d) q = ['pdef', q, d]; ps.push([strKey(p.name), q]); }
        else U(p, 'assign-pattern');
      }
      return ['pobj', ps, rest];
    }
    const els = []; let rest = null;
    for (const e of l.elements) {
      if (ts.isOmittedExpression(e)) { els.push(null); continue; }
      if (ts.isSpreadElement(e)) { rest = target(e.expression); continue; }
      let v = e, d = null; if (ts.isBinaryExpression(v) && v.operatorToken.kind === K.EqualsToken) { d = expr(v.right); v = v.left; }
      let q = ts.isObjectLiteralExpression(v) || ts.isArrayLiteralExpression(v) ? assignPat(v) : target(v); if (d) q = ['pdef', q, d]; els.push(q);
    }
    return ['parr', els, rest];
  }
  const declKind = (list) => (list.flags & ts.NodeFlags.Const) ? 'const' : (list.flags & ts.NodeFlags.Let) ? 'let' : 'var';
  function declList(list) { const k = declKind(list); return list.declarations.map(d => [k, pat(d.name), d.initializer ? expr(d.initializer) : null]); }
  function stmtSafe(n) { const before = unsupported.length; try { const r = stmt(n); return r; } catch (e) { if (e instanceof Unsup) return [['empty']]; throw e; } }
  function one(n) { const r = stmt(n); return r.length === 1 ? r[0] : ['block', r]; }
  function oneScoped(n) { const r = stmt(n); if (r.length === 1 && r[0][0] !== 'multi') return r[0]; return ['block', r]; }
  function stmt(n) { // -> array of S
    switch (n.kind) {
      case K.VariableStatement: { const mods = (n.modifiers || []).some(m => m.kind === K.ExportKeyword); const ds = declList(n.declarationList); const out = ds.map(d => d); if (mods) { const names = []; collectNames(n.declarationList, names); out.push(['export', names.map(x => [x, x])]); } return out; }
      case K.FunctionDeclaration: {
        if (!n.body) return [['empty']];
        const nm = n.name ? n.name.text : 'default'; const f = fn(n); const out = [['fndecl', nm, f]];
        const mods = n.modifiers || []; if (mods.some(m => m.kind === K.ExportKeyword)) { if (mods.some(m => m.kind === K.DefaultKeyword)) out.push(['export-default', ['var', nm]]); else out.push(['export', [[nm, nm]]]); }
        return out;
      }
      case K.ExpressionStatement: if (ts.isStringLiteral(n.expression) && n.expression.text === 'use strict') return [['directive', 'use strict']]; return [['expr', expr(n.expression)]];
      case K.IfStatement: return [['if', expr(n.expression), oneScoped(n.thenStatement), n.elseStatement ? oneScoped(n.elseStatement) : null]];
      case K.Block: return [['block', n.statements.map(stmtSafe).flat()]];
      case K.ReturnStatement: return [['return', n.expression ? expr(n.expression) : null]];
      case K.ThrowStatement: return [['throw', expr(n.expression)]];
      case K.BreakStatement: return [['break', n.label ? n.label.text : null]];
      case K.ContinueStatement: return [['continue', n.label ? n.label.text : null]];
      case K.EmptyStatement: return [['empty']];
      case K.LabeledStatement: return [['label', n.label.text, oneScoped(n.statement)]];
      case K.WhileStatement: return [['while', expr(n.expression), oneScoped(n.statement)]];
      case K.DoStatement: return [['dowhile', oneScoped(n.statement), expr(n.expression)]];
      case K.ForStatement: {
        let init = null;
        if (n.initializer) { if (ts.isVariableDeclarationList(n.initializer)) { const ds = declList(n.initializer); init = ds.length === 1 ? ds[0] : ['multi', ds]; } else init = ['expr', expr(n.initializer)]; }
        return [['for', init, n.condition ? expr(n.condition) : null, n.incrementor ? expr(n.incrementor) : null, oneScoped(n.statement)]];
      }
      case K.ForOfStatement: case K.ForInStatement: {
        const tag = ts.isForOfStatement(n) ? 'forof' : 'forin'; if (n.awaitModifier) U(n, 'for-await');
        let kind, p;
        if (ts.isVariableDeclarationList(n.initializer)) { kind = declKind(n.initializer); p = pat(n.initializer.declarations[0].name); }
        else { kind = 'assign'; const l = n.initializer; p = ts.isIdentifier(l) ? ['var', l.text] : (ts.isObjectLiteralExpression(l) || ts.isArrayLiteralExpression(l)) ? assignPat(l) : target(l); }
        return [[tag, kind, p, expr(n.expression), oneScoped(n.statement)]];
      }
      case K.SwitchStatement: return [['switch', expr(n.expression), n.caseBlock.clauses.map(c => [ts.isCaseClause(c) ? expr(c.expression) : null, c.statements.map(stmtSafe).flat()])]];
      case K.TryStatement: return [['try', n.tryBlock.statements.map(stmtSafe).flat(), n.catchClause ? (n.catchClause.variableDeclaration ? pat(n.catchClause.variableDeclaration.name) : null) : null, n.catchClause ? n.catchClause.block.statements.map(stmtSafe).flat() : null, n.finallyBlock ? n.finallyBlock.statements.map(stmtSafe).flat() : null]];
      case K.ImportDeclaration: {
        const ic = n.importClause; const out = [];
        if (ic) { const sp = n.moduleSpecifier.text; const list = []; if (ic.name) list.push(['default', ic.name.text]); if (ic.namedBindings) { if (ts.isNamespaceImport(ic.namedBindings)) list.push(['*', ic.namedBindings.name.text]); else for (const e of ic.namedBindings.elements) list.push([e.propertyName ? e.propertyName.text : e.name.text, e.name.text]); } out.push(['import', sp, list]); }
        return out.length ? out : [['empty']];
      }
      case K.ExportDeclaration: { if (n.moduleSpecifier || !n.exportClause || !ts.isNamedExports(n.exportClause)) return U(n, 'export-from'); return [['export', n.exportClause.elements.map(e => [e.propertyName ? e.propertyName.text : e.name.text, e.name.text])]]; }
      case K.ExportAssignment: return [['export-default', expr(n.expression)]];
      case K.ClassDeclaration: return U(n, 'class');
      case K.InterfaceDeclaration: case K.TypeAliasDeclaration: return [['empty']];
    }
    return U(n, 'statement');
  }
  function collectNames(list, out) { const f = (p) => { if (ts.isIdentifier(p)) out.push(p.text); else if (ts.isObjectBindingPattern(p) || ts.isArrayBindingPattern(p)) for (const e of p.elements) if (!ts.isOmittedExpression(e)) f(e.name); }; list.declarations.forEach(d => f(d.name)); }
  const prog = [];
  for (const st of sf.statements) prog.push(...stmtSafe(st));
  return { prog, unsupported, sf };
}
// list every unsupported construct within one function node (for the coverage table): lift the node alone
export function liftFunctionNode(n, sf) { /* the module lift records unsupported statements; per-function coverage is decided by lifting its own text */ }

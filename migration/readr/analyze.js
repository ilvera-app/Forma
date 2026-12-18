'use strict';
// ANALYZE: TypeScript compiler API pass over one module.
// For every EXPORTED name: is it a function, its parameter and return types (as FORMAT.md type descriptors),
// the code it can reach inside the module (helpers, constants), the constants found there, and any outside-world use.
const ts = require('typescript');
const path = require('path');

// Globals a pure function may use. Anything else global is "outside world" (or not handled yet).
const ALLOWED_GLOBALS = new Set(['Math', 'Number', 'String', 'Array', 'Object', 'JSON', 'Boolean', 'Error', 'TypeError', 'RangeError',
  'SyntaxError', 'ReferenceError', 'URIError', 'EvalError', 'parseInt', 'parseFloat', 'isNaN', 'isFinite', 'Infinity', 'NaN', 'undefined',
  'Map', 'Set', 'WeakMap', 'WeakSet', 'RegExp', 'Symbol', 'encodeURIComponent', 'decodeURIComponent', 'encodeURI', 'decodeURI',
  'Uint8Array', 'Int32Array', 'Uint32Array', 'Float64Array', 'ArrayBuffer']);
const BAD_MEMBERS = { random: 'Math.random', localeCompare: 'localeCompare (locale)', toLocaleString: 'toLocaleString (locale)',
  toLocaleUpperCase: 'toLocaleUpperCase (locale)', toLocaleLowerCase: 'toLocaleLowerCase (locale)', toLocaleDateString: 'toLocaleDateString (locale)',
  constructor: '.constructor (reflection)', __proto__: '__proto__ (reflection)' };

function makeProgram(files) {
  const options = { strict: true, target: ts.ScriptTarget.ES2022, module: ts.ModuleKind.CommonJS, moduleResolution: ts.ModuleResolutionKind.Node10,
    noEmit: true, types: [], skipLibCheck: true };
  const program = ts.createProgram(files, options);
  return { program, checker: program.getTypeChecker() };
}

function analyzeModule(mod) {
  const { program, checker } = makeProgram(mod.files);
  const own = new Set(mod.files.map(f => path.resolve(f).toLowerCase()));
  const isOwn = sf => own.has(path.resolve(sf.fileName).toLowerCase());
  const diags = ts.getPreEmitDiagnostics(program).filter(d => d.category === ts.DiagnosticCategory.Error)
    .map(d => (d.file ? path.basename(d.file.fileName) + ':' + (d.file.getLineAndCharacterOfPosition(d.start).line + 1) + ' ' : '') + ts.flattenDiagnosticMessageText(d.messageText, ' '));

  // ---- types -> descriptors
  function typeDesc(t, node, depth, isReturn) {
    if (depth > 4) throw new Error('type nested too deep (recursive type?) not handled yet');
    const F = ts.TypeFlags;
    if (t.flags & (F.Any | F.Unknown)) throw new Error('type any/unknown not handled yet');
    if (t.flags & F.TypeParameter) throw new Error('generic type parameter not handled yet');
    if (t.flags & F.EnumLike) throw new Error('enum type not handled yet');
    if (t.flags & F.Boolean) return { t: 'boolean' };
    if (t.flags & F.Number) return { t: 'number' };
    if (t.flags & F.String) return { t: 'string' };
    if (t.flags & F.NumberLiteral) return { t: 'lit', v: { n: hexOf(t.value) } };
    if (t.flags & F.StringLiteral) return { t: 'lit', v: { s: [...Array(t.value.length)].map((_, i) => t.value.charCodeAt(i)) } };
    if (t.flags & F.BooleanLiteral) return { t: 'lit', v: { b: t.intrinsicName === 'true' } };
    if (t.flags & F.Null) return { t: 'null' };
    if (t.flags & F.Undefined) return { t: 'undefined' };
    if (t.flags & F.Void) { if (isReturn) return { t: 'void' }; throw new Error('void parameter'); }
    if (t.flags & F.Never) return { t: 'never' };
    if (t.flags & (F.BigInt | F.BigIntLiteral | F.ESSymbol | F.UniqueESSymbol)) throw new Error('bigint/symbol not handled yet');
    if (t.flags & F.Union) {
      let parts = t.types.map(x => typeDesc(x, node, depth + 1, isReturn));
      const isB = v => p => p.t === 'lit' && p.v.b === v;
      if (parts.some(isB(true)) && parts.some(isB(false))) parts = parts.filter(p => !(p.t === 'lit' && 'b' in p.v)).concat([{ t: 'boolean' }]);
      return parts.length === 1 ? parts[0] : { t: 'union', of: parts };
    }
    if (t.flags & F.Intersection) throw new Error('intersection type not handled yet');
    if (checker.isTupleType(t)) return { t: 'tuple', of: checker.getTypeArguments(t).map(x => typeDesc(x, node, depth + 1, isReturn)) };
    if (checker.isArrayType(t)) return { t: 'array', of: typeDesc(checker.getTypeArguments(t)[0], node, depth + 1, isReturn) };
    if (t.flags & F.Object) {
      const name = t.symbol && t.symbol.name;
      if (t.getCallSignatures().length || t.getConstructSignatures().length) throw new Error('function value (callback) not handled yet');
      if (checker.getIndexInfosOfType(t).length) throw new Error('index signature / dictionary type not handled yet');
      if (name && ['Map', 'Set', 'Date', 'Promise', 'RegExp', 'WeakMap', 'WeakSet', 'Uint8Array', 'Float64Array', 'ArrayBuffer'].includes(name))
        throw new Error(name + ' not handled yet');
      const decl = t.symbol && t.symbol.declarations && t.symbol.declarations[0];
      if (decl && ts.isClassDeclaration(decl)) throw new Error('class instance not handled yet');
      const fields = [];
      for (const p of checker.getPropertiesOfType(t)) {
        const pt = checker.getTypeOfSymbolAtLocation(p, node);
        const optional = !!(p.flags & ts.SymbolFlags.Optional);
        fields.push({ name: p.name, type: typeDesc(pt, node, depth + 1, isReturn), optional });
      }
      return { t: 'record', fields };
    }
    throw new Error('type "' + checker.typeToString(t) + '" not handled yet');
  }

  // ---- reachability + outside-world scan
  function topStatement(n) { while (n.parent && !ts.isSourceFile(n.parent)) n = n.parent; return n; }
  function isWriteTarget(id) {
    let n = id; while (n.parent && (ts.isPropertyAccessExpression(n.parent) && n.parent.expression === n || ts.isElementAccessExpression(n.parent) && n.parent.expression === n || ts.isParenthesizedExpression(n.parent))) n = n.parent;
    const p = n.parent;
    if (!p) return false;
    if (ts.isBinaryExpression(p) && p.left === n && p.operatorToken.kind >= ts.SyntaxKind.FirstAssignment && p.operatorToken.kind <= ts.SyntaxKind.LastAssignment) return n === id ? 'assign' : 'member';
    if ((ts.isPrefixUnaryExpression(p) || ts.isPostfixUnaryExpression(p)) && (p.operator === ts.SyntaxKind.PlusPlusToken || p.operator === ts.SyntaxKind.MinusMinusToken)) return n === id ? 'assign' : 'member';
    return false;
  }
  const MUTATORS = new Set(['push', 'pop', 'shift', 'unshift', 'splice', 'sort', 'reverse', 'fill', 'copyWithin', 'set', 'add', 'delete', 'clear']);
  function reach(startNode) {
    const seen = new Set([topStatement(startNode)]);
    const queue = [topStatement(startNode)];
    const notes = new Set(), outside = new Set(), notYet = new Set(), nums = new Set(), strs = new Set(), helpers = new Set();
    const topVars = new Map(); // top-level variable symbol -> {kind, written}
    function visit(n) {
      if (ts.isTypeNode(n) || ts.isInterfaceDeclaration(n) || ts.isTypeAliasDeclaration(n) || ts.isImportDeclaration(n) || ts.isExportDeclaration(n)) return;
      if ((ts.isFunctionLike(n)) && n.modifiers && n.modifiers.some(m => m.kind === ts.SyntaxKind.AsyncKeyword)) notYet.add('async function');
      if ((ts.isFunctionDeclaration(n) || ts.isFunctionExpression(n) || ts.isMethodDeclaration(n)) && n.asteriskToken) notYet.add('generator function');
      if (ts.isAwaitExpression(n) || ts.isYieldExpression(n)) notYet.add('await/yield');
      if (n.kind === ts.SyntaxKind.ImportKeyword && ts.isCallExpression(n.parent)) outside.add('dynamic import()');
      if (ts.isNumericLiteral(n)) nums.add(Number(n.text));
      if (ts.isStringLiteral(n) || ts.isNoSubstitutionTemplateLiteral(n)) { if (!(n.parent && (ts.isImportDeclaration(n.parent) || ts.isExternalModuleReference(n.parent)))) strs.add(n.text); }
      if (ts.isTemplateHead(n) || ts.isTemplateMiddle(n) || ts.isTemplateTail(n)) strs.add(n.text);
      if (ts.isPropertyAccessExpression(n) && BAD_MEMBERS[n.name.text]) {
        const nm = n.name.text;
        if (nm !== 'random' || (ts.isIdentifier(n.expression) && n.expression.text === 'Math')) outside.add(BAD_MEMBERS[nm]);
      }
      if (ts.isElementAccessExpression(n) && ts.isStringLiteral(n.argumentExpression) && BAD_MEMBERS[n.argumentExpression.text]) outside.add(BAD_MEMBERS[n.argumentExpression.text]);
      if (ts.isIdentifier(n)) handleId(n);
      ts.forEachChild(n, visit);
    }
    function handleId(id) {
      const p = id.parent;
      if (p && (ts.isPropertyAccessExpression(p) && p.name === id || ts.isPropertyAssignment(p) && p.name === id || ts.isPropertySignature(p) ||
          ts.isMethodDeclaration(p) && p.name === id || ts.isPropertyDeclaration(p) && p.name === id || ts.isBindingElement(p) && p.propertyName === id ||
          ts.isLabeledStatement(p) || ts.isBreakOrContinueStatement(p) || ts.isQualifiedName(p))) return;
      if (p && (ts.isVariableDeclaration(p) || ts.isFunctionDeclaration(p) || ts.isParameter(p) || ts.isClassDeclaration(p) || ts.isBindingElement(p) || ts.isEnumDeclaration(p) || ts.isEnumMember(p)) && p.name === id) return;
      if (id.text === 'undefined' && !(p && ts.isShorthandPropertyAssignment(p))) return;
      let sym = ts.isShorthandPropertyAssignment(p) && p.name === id ? checker.getShorthandAssignmentValueSymbol(p) : checker.getSymbolAtLocation(id);
      if (!sym) { if (id.text === 'undefined' || id.text === 'arguments') return; outside.add('unknown name "' + id.text + '"'); return; }
      if (sym.flags & ts.SymbolFlags.Alias) {
        const decl0 = sym.declarations && sym.declarations[0];
        const target = checker.getAliasedSymbol(sym);
        const tdecl = target && target.declarations && target.declarations[0];
        if (!tdecl || !isOwn(tdecl.getSourceFile())) {
          let spec = '?'; let d = decl0; while (d && !ts.isImportDeclaration(d) && !ts.isImportEqualsDeclaration(d)) d = d.parent;
          if (d && ts.isImportDeclaration(d)) spec = d.moduleSpecifier.text;
          outside.add('import of "' + spec + '" (library or file outside the module)');
          return;
        }
        sym = target;
      }
      const decls = sym.declarations || [];
      if (!decls.length) { outside.add('unknown name "' + id.text + '"'); return; }
      const d = decls[0]; const sf = d.getSourceFile();
      if (!isOwn(sf)) {
        if (!ALLOWED_GLOBALS.has(id.text)) outside.add('global "' + id.text + '"');
        return;
      }
      const top = topStatement(d);
      if (ts.getCombinedModifierFlags(d) & ts.ModifierFlags.Ambient) { outside.add('declared-only name "' + id.text + '" (provided by the outside world)'); return; }
      if (ts.isVariableDeclaration(d) && d.parent && d.parent.parent && d.parent.parent.parent && ts.isSourceFile(d.parent.parent.parent)) {
        const kind = (d.parent.flags & ts.NodeFlags.Const) ? 'const' : 'let/var';
        const w = isWriteTarget(id);
        let mutCall = false;
        if (p && ts.isPropertyAccessExpression(p) && p.expression === id && MUTATORS.has(p.name.text) && p.parent && ts.isCallExpression(p.parent) && p.parent.expression === p) mutCall = true;
        if (w === 'assign' && kind !== 'const') outside.add('module state: "' + id.text + '" is changed by a function');
        else if (w === 'member' || mutCall) notes.add('changes module object "' + id.text + '" (kept only if the run-order check finds no hidden state)');
      }
      if (!seen.has(top)) { seen.add(top); queue.push(top); const nm = declName(top); if (nm) helpers.add(nm); }
    }
    while (queue.length) visit(queue.pop());
    return { notes: [...notes].sort(), outside: [...outside].sort(), notYet: [...notYet].sort(), nums: [...nums], strs: [...strs], helpers: [...helpers].sort() };
  }
  function declName(top) {
    if (ts.isFunctionDeclaration(top) && top.name) return top.name.text;
    if (ts.isVariableStatement(top)) return top.declarationList.declarations.map(d => d.name.getText()).join(',');
    if (ts.isClassDeclaration(top) && top.name) return top.name.text;
    return null;
  }

  // ---- exports
  const results = [];
  const seenNames = new Set();
  for (const entry of mod.entries) {
    const sf = program.getSourceFile(entry);
    const msym = checker.getSymbolAtLocation(sf);
    if (!msym) continue; // no exports
    for (let es of checker.getExportsOfModule(msym)) {
      const name = es.name;
      if (seenNames.has(name)) continue; seenNames.add(name);
      let s = es; if (s.flags & ts.SymbolFlags.Alias) s = checker.getAliasedSymbol(s);
      const rec = { name, file: null };
      const d = s.declarations && s.declarations[0];
      if (!d) { rec.kind = 'unknown'; rec.cant = 'cannot find declaration'; results.push(rec); continue; }
      rec.file = path.relative(mod.root, d.getSourceFile().fileName).replace(/\\/g, '/');
      if (s.flags & (ts.SymbolFlags.Interface | ts.SymbolFlags.TypeAlias) && !(s.flags & ts.SymbolFlags.Value)) { rec.kind = 'type'; results.push(rec); continue; }
      if (ts.isClassDeclaration(d)) { rec.kind = 'class'; rec.cant = 'exported class not handled yet'; results.push(rec); continue; }
      const t = checker.getTypeOfSymbolAtLocation(s, d);
      const sigs = t.getCallSignatures();
      let fnNode = null;
      if (ts.isFunctionDeclaration(d)) fnNode = d;
      else if (ts.isVariableDeclaration(d) && d.initializer && (ts.isArrowFunction(d.initializer) || ts.isFunctionExpression(d.initializer))) fnNode = d.initializer;
      if (!sigs.length) { rec.kind = 'value'; rec.reach = reach(d); results.push(rec); continue; }
      rec.kind = 'function';
      const R = reach(d);
      rec.helpers = R.helpers; rec.notes = R.notes; rec.nums = R.nums; rec.strs = R.strs;
      if (R.outside.length) rec.outside = R.outside;
      if (R.notYet.length) rec.cant = R.notYet.join(', ') + ' not handled yet';
      if (sigs.length > 1) rec.cant = 'overloaded function not handled yet';
      const sig = sigs[0];
      if (!rec.cant && sig.typeParameters && sig.typeParameters.length) rec.cant = 'generic function not handled yet';
      if (!rec.cant) {
        try {
          rec.params = sig.parameters.map((p, i) => {
            const pd = p.valueDeclaration;
            if (pd && ts.isParameter(pd) && pd.dotDotDotToken) throw new Error('rest parameter not handled yet');
            let pt = checker.getTypeOfSymbolAtLocation(p, pd || d);
            const optional = !!(pd && ts.isParameter(pd) && (pd.questionToken || pd.initializer));
            return { name: p.name, type: typeDesc(pt, pd || d, 0, false), optional };
          });
          rec.returns = typeDesc(sig.getReturnType(), d, 0, true);
        } catch (e) { rec.cant = e.message; }
      }
      results.push(rec);
    }
  }
  return { results, diags };
}
const _b = Buffer.alloc(8);
function hexOf(v) { if (Number.isNaN(v)) return '7ff8000000000000'; _b.writeDoubleBE(v); return _b.toString('hex'); }
module.exports = { analyzeModule };

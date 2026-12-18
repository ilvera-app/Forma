// src1/ts/lift.ts: SOURCE -> CONCEPTS. Parses real library source (TypeScript compiler API) and lifts every function into the concept graph (IR).
// IR node = one concept: {t:kind, ...}. Kinds: fn (function / closure), loop (for/while/for-of/for-in; body = child concept), cut (if / cond / switch / && || ??),
// call edges (callfn = local concept, mcall/gcall = runtime-primitive black box, callv = unknown value), const (module-level), literals, ops.
// Anything not liftable throws Cant(reason): the concept becomes an OPEN concept (handed to the realiser).
import { createRequire } from 'node:module';
const req = createRequire(import.meta.url);
const ts = req('typescript');
const K = ts.SyntaxKind;
export class Cant extends Error { why: string; constructor(why: string) { super(why); this.why = why; } }
const GLOBALS = new Set(['Math', 'Object', 'Array', 'String', 'Number', 'Boolean', 'JSON', 'parseInt', 'parseFloat', 'isNaN', 'isFinite', 'RegExp', 'Error', 'TypeError', 'RangeError', 'SyntaxError', 'Infinity', 'NaN', 'Symbol', 'Date', 'Map', 'Set', 'Buffer', 'Uint8Array', 'encodeURIComponent', 'decodeURIComponent', 'escape', 'unescape', 'BigInt', 'console', 'Function', 'WeakMap', 'WeakSet', 'Promise', 'Int8Array', 'Uint16Array', 'Int16Array', 'Uint32Array', 'Int32Array', 'Float32Array', 'Float64Array', 'process', 'globalThis']);
export type Mod = { lib: string; files: string[]; items: any[]; names: Record<string, { kind: string; file: string }>; strict: boolean };
type FnCtx = { id: number; parent: FnCtx | null; names: Set<string>; captured: Set<string> };
type Scope = { vars: Map<string, string>; fn: FnCtx; isFn: boolean; parent: Scope | null };
let FNID = 0;
const pos = (n: any) => n.getStart() + ':' + n.getEnd();
const BIN: Record<number, string> = {
  [K.PlusToken]: '+', [K.MinusToken]: '-', [K.AsteriskToken]: '*', [K.SlashToken]: '/', [K.PercentToken]: '%', [K.AsteriskAsteriskToken]: '**',
  [K.EqualsEqualsToken]: '==', [K.ExclamationEqualsToken]: '!=', [K.EqualsEqualsEqualsToken]: '===', [K.ExclamationEqualsEqualsToken]: '!==',
  [K.LessThanToken]: '<', [K.GreaterThanToken]: '>', [K.LessThanEqualsToken]: '<=', [K.GreaterThanEqualsToken]: '>=',
  [K.AmpersandToken]: '&', [K.BarToken]: '|', [K.CaretToken]: '^', [K.LessThanLessThanToken]: '<<', [K.GreaterThanGreaterThanToken]: '>>', [K.GreaterThanGreaterThanGreaterThanToken]: '>>>',
  [K.InKeyword]: 'in', [K.InstanceOfKeyword]: 'instanceof'
};
const ASGOP: Record<number, string> = { [K.PlusEqualsToken]: '+', [K.MinusEqualsToken]: '-', [K.AsteriskEqualsToken]: '*', [K.SlashEqualsToken]: '/', [K.PercentEqualsToken]: '%', [K.AmpersandEqualsToken]: '&', [K.BarEqualsToken]: '|', [K.CaretEqualsToken]: '^', [K.LessThanLessThanEqualsToken]: '<<', [K.GreaterThanGreaterThanEqualsToken]: '>>', [K.GreaterThanGreaterThanGreaterThanEqualsToken]: '>>>', [K.AsteriskAsteriskEqualsToken]: '**' };
const LETCONST = ts.NodeFlags.Let | ts.NodeFlags.Const;

export class Lifter {
  scope!: Scope; tmp = 0; lib: string; modNames: Record<string, { kind: string; file: string }>;
  constructor(lib: string, modNames: Record<string, { kind: string; file: string }>) { this.lib = lib; this.modNames = modNames; }
  declare(name: string): string { const f = this.scope.fn; let u = name; let c = 1; while (f.names.has(u)) u = name + '_' + (c++); f.names.add(u); this.scope.vars.set(name, u); return u; }
  declareFn(name: string): string { let s = this.scope; while (!s.isFn) s = s.parent!; if (s.vars.has(name)) return s.vars.get(name)!; const save = this.scope; this.scope = s; const u = this.declare(name); this.scope = save; return u; }
  push(isFn: boolean): Scope { const s: Scope = { vars: new Map(), fn: this.scope.fn, isFn, parent: this.scope }; this.scope = s; return s; }
  pop() { this.scope = this.scope.parent!; }
  lookup(name: string): { u: string; up: number } | null {
    let s: Scope | null = this.scope;
    while (s) { const u = s.vars.get(name); if (u) { let up = 0; let f: FnCtx | null = this.scope.fn; while (f && f !== s.fn) { up++; f = f.parent; } if (up > 0) s.fn.captured.add(u); return { u, up }; } s = s.parent; }
    return null;
  }
  fresh(base: string): string { return this.declare(base + '$' + (this.tmp++)); }
  ident(n: any): any {
    const name = n.text;
    if (name === 'undefined') return { t: 'undef' };
    const l = this.lookup(name); if (l) return { t: 'var', n: l.u, up: l.up };
    if (this.modNames[name]) return { t: 'mod', n: name, kind: this.modNames[name].kind };
    if (name === 'arguments') throw new Cant('arguments object');
    if (GLOBALS.has(name)) return { t: 'glob', n: name };
    throw new Cant('unknown name ' + name);
  }
  isGlobalName(n: any): boolean { return ts.isIdentifier(n) && !this.lookup(n.text) && !this.modNames[n.text] && GLOBALS.has(n.text); }
  E(n: any): any {
    switch (n.kind) {
      case K.NumericLiteral: return { t: 'num', v: Number(n.text.replace(/_/g, '')) };
      case K.BigIntLiteral: throw new Cant('bigint');
      case K.StringLiteral: case K.NoSubstitutionTemplateLiteral: return { t: 'str', v: n.text };
      case K.TrueKeyword: return { t: 'bool', v: true }; case K.FalseKeyword: return { t: 'bool', v: false };
      case K.NullKeyword: return { t: 'null' };
      case K.RegularExpressionLiteral: { const m = /^\/(.*)\/([a-z]*)$/s.exec(n.text)!; return { t: 're', src: m[1], flags: m[2] }; }
      case K.ThisKeyword: throw new Cant('this');
      case K.Identifier: return this.ident(n);
      case K.ParenthesizedExpression: case K.NonNullExpression: case K.AsExpression: return this.E(n.expression);
      case K.TemplateExpression: return { t: 'tpl', parts: [n.head.text, ...n.templateSpans.map((s: any) => s.literal.text)], es: n.templateSpans.map((s: any) => this.E(s.expression)) };
      case K.PrefixUnaryExpression: {
        const op = n.operator;
        if (op === K.PlusPlusToken || op === K.MinusMinusToken) return { t: 'upd', op: op === K.PlusPlusToken ? '+' : '-', prefix: true, target: this.target(n.operand) };
        const a = this.E(n.operand);
        if (op === K.ExclamationToken) return { t: 'un', op: '!', a }; if (op === K.MinusToken) return { t: 'un', op: '-', a }; if (op === K.PlusToken) return { t: 'un', op: '+', a }; if (op === K.TildeToken) return { t: 'un', op: '~', a };
        throw new Cant('prefix op');
      }
      case K.PostfixUnaryExpression: return { t: 'upd', op: n.operator === K.PlusPlusToken ? '+' : '-', prefix: false, target: this.target(n.operand) };
      case K.TypeOfExpression: { const x = n.expression; if (ts.isIdentifier(x) && !this.lookup(x.text) && !this.modNames[x.text] && !GLOBALS.has(x.text) && x.text !== 'undefined') return { t: 'str', v: 'undefined' }; return { t: 'un', op: 'typeof', a: this.E(x) }; }
      case K.VoidExpression: return { t: 'un', op: 'void', a: this.E(n.expression) };
      case K.DeleteExpression: { const m = this.target(n.expression); if (m.t !== 'mem') throw new Cant('delete non-member'); return { t: 'del', o: m.o, k: m.k }; }
      case K.BinaryExpression: {
        const k = n.operatorToken.kind;
        if (k === K.EqualsToken) { if (ts.isObjectLiteralExpression(n.left) || ts.isArrayLiteralExpression(n.left)) throw new Cant('destructuring assignment'); return { t: 'asg', target: this.target(n.left), v: this.E(n.right) }; }
        if (ASGOP[k]) return { t: 'asg', target: this.target(n.left), op: ASGOP[k], v: this.E(n.right) };
        if (k === K.AmpersandAmpersandToken) return { t: 'and', a: this.E(n.left), b: this.E(n.right), cid: pos(n.left) };
        if (k === K.BarBarToken) return { t: 'or', a: this.E(n.left), b: this.E(n.right), cid: pos(n.left) };
        if (k === K.QuestionQuestionToken) return { t: 'nullish', a: this.E(n.left), b: this.E(n.right), cid: pos(n.left) };
        if (k === K.AmpersandAmpersandEqualsToken || k === K.BarBarEqualsToken || k === K.QuestionQuestionEqualsToken) return { t: 'asg', target: this.target(n.left), op: k === K.AmpersandAmpersandEqualsToken ? '&&' : k === K.BarBarEqualsToken ? '||' : '??', v: this.E(n.right) };
        if (k === K.CommaToken) return { t: 'seq', es: [this.E(n.left), this.E(n.right)] };
        const op = BIN[k]; if (!op) throw new Cant('binary op ' + ts.tokenToString(k));
        return { t: 'bin', op, a: this.E(n.left), b: this.E(n.right) };
      }
      case K.ConditionalExpression: return { t: 'cond', c: this.E(n.condition), a: this.E(n.whenTrue), b: this.E(n.whenFalse), cid: pos(n.condition) };
      case K.CallExpression: return this.call(n);
      case K.NewExpression: {
        const c = n.expression; if (!ts.isIdentifier(c)) throw new Cant('new of non-identifier');
        if (!this.isGlobalName(c)) return { t: 'newv', f: this.E(c), args: (n.arguments ?? []).map((a: any) => this.arg(a)) };
        return { t: 'new', n: c.text, args: (n.arguments ?? []).map((a: any) => this.arg(a)) };
      }
      case K.PropertyAccessExpression: return { t: 'mem', o: this.E(n.expression), k: { t: 'str', v: n.name.text }, opt: !!n.questionDotToken };
      case K.ElementAccessExpression: return { t: 'mem', o: this.E(n.expression), k: this.E(n.argumentExpression), opt: !!n.questionDotToken };
      case K.ArrayLiteralExpression: return { t: 'arr', els: n.elements.map((e: any) => { if (ts.isOmittedExpression(e)) throw new Cant('array hole'); return this.arg(e); }) };
      case K.ObjectLiteralExpression: return { t: 'obj', props: n.properties.map((p: any) => this.prop(p)) };
      case K.FunctionExpression: case K.ArrowFunction: return this.func(n, null);
      case K.ClassExpression: throw new Cant('class');
      case K.AwaitExpression: case K.YieldExpression: throw new Cant('async/generator');
      case K.TaggedTemplateExpression: throw new Cant('tagged template');
    }
    throw new Cant('expression kind ' + ts.SyntaxKind[n.kind]);
  }
  arg(a: any): any { return ts.isSpreadElement(a) ? { t: 'spread', a: this.E(a.expression) } : this.E(a); }
  prop(p: any): any {
    if (ts.isPropertyAssignment(p)) return { k: this.propKey(p.name), v: this.E(p.initializer) };
    if (ts.isShorthandPropertyAssignment(p)) return { k: { t: 'str', v: p.name.text }, v: this.ident(p.name) };
    if (ts.isSpreadAssignment(p)) return { spread: this.E(p.expression) };
    if (ts.isMethodDeclaration(p)) return { k: this.propKey(p.name), v: this.func(p, null) };
    throw new Cant('object literal member ' + ts.SyntaxKind[p.kind]);
  }
  propKey(n: any): any { if (ts.isIdentifier(n) || ts.isStringLiteral(n)) return { t: 'str', v: n.text }; if (ts.isNumericLiteral(n)) return { t: 'str', v: String(Number(n.text)) }; if (ts.isComputedPropertyName(n)) return this.E(n.expression); throw new Cant('property key'); }
  pureTarget(t: any) { const pure = (e: any): boolean => e.t === 'var' || e.t === 'mod' || e.t === 'str' || e.t === 'num' || (e.t === 'mem' && pure(e.o) && pure(e.k)) || (e.t === 'bin' && pure(e.a) && pure(e.b)) || (e.t === 'un' && pure(e.a)); if (!pure(t)) throw new Cant('compound assignment on a target with side effects'); }
  target(n: any): any {
    while (ts.isParenthesizedExpression(n)) n = n.expression;
    if (ts.isIdentifier(n)) { const l = this.lookup(n.text); if (l) return { t: 'var', n: l.u, up: l.up }; if (this.modNames[n.text] && this.modNames[n.text].kind === 'const') return { t: 'mod', n: n.text, kind: 'const' }; throw new Cant('assign to ' + n.text); }
    if (ts.isPropertyAccessExpression(n) || ts.isElementAccessExpression(n)) return this.E(n);
    throw new Cant('assignment target');
  }
  call(n: any): any {
    const c = n.expression; const rid = pos(n);
    if (n.questionDotToken) throw new Cant('optional call');
    const args = n.arguments.map((a: any) => this.arg(a));
    if (ts.isIdentifier(c)) {
      if (c.text === 'require') throw new Cant('require inside function');
      const l = this.lookup(c.text);
      if (!l && this.modNames[c.text]) { const k = this.modNames[c.text].kind; if (k === 'fn') return { t: 'callfn', n: c.text, args, rid }; if (k === 'dep') return { t: 'calldep', n: c.text, args }; return { t: 'callv', f: { t: 'mod', n: c.text, kind: k }, args }; }
      if (!l && this.isGlobalName(c)) return { t: 'gcall', n: c.text, args };
      return { t: 'callv', f: this.E(c), args };
    }
    if (ts.isPropertyAccessExpression(c)) {
      if (this.isGlobalName(c.expression)) return { t: 'gcall', n: (c.expression as any).text + '.' + c.name.text, args };
      if (ts.isIdentifier(c.expression) && !this.lookup(c.expression.text) && this.modNames[c.expression.text]?.kind === 'dep') return { t: 'calldep', n: c.expression.text + '.' + c.name.text, args };
      return { t: 'mcall', o: this.E(c.expression), m: c.name.text, args, opt: !!c.questionDotToken };
    }
    if (ts.isElementAccessExpression(c)) return { t: 'mcall', o: this.E(c.expression), mk: this.E(c.argumentExpression), args };
    return { t: 'callv', f: this.E(c), args };
  }
  func(n: any, name: string | null): any {
    const fid: FnCtx = { id: ++FNID, parent: this.scope ? this.scope.fn : null, names: new Set(), captured: new Set() };
    const saveScope = this.scope;
    this.scope = { vars: new Map(), fn: fid, isFn: true, parent: saveScope ?? null };
    const params: any[] = []; const pre: any[] = [];
    for (const [i, p] of n.parameters.entries()) {
      if (!ts.isIdentifier(p.name) && p.initializer) { const u = this.declare('arg' + i); params.push({ n: u, rest: false }); pre.push({ t: 'if', c: { t: 'bin', op: '===', a: { t: 'var', n: u, up: 0 }, b: { t: 'undef' } }, a: { t: 'expr', e: { t: 'asg', target: { t: 'var', n: u, up: 0 }, v: this.E(p.initializer) } }, b: null, cid: null }); this.pattern(p.name, { t: 'var', n: u, up: 0 }, pre); continue; }
      if (ts.isIdentifier(p.name)) { const u = this.declare(p.name.text); params.push({ n: u, rest: !!p.dotDotDotToken }); if (p.initializer) pre.push({ t: 'if', c: { t: 'bin', op: '===', a: { t: 'var', n: u, up: 0 }, b: { t: 'undef' } }, a: { t: 'expr', e: { t: 'asg', target: { t: 'var', n: u, up: 0 }, v: this.E(p.initializer) } }, b: null, cid: null }); }
      else { const u = this.declare('arg' + i); params.push({ n: u, rest: false }); this.pattern(p.name, { t: 'var', n: u, up: 0 }, pre); }
    }
    let body: any[];
    if (n.body && ts.isBlock(n.body)) { this.hoist(n.body.statements, true); body = [...pre, ...this.hoistedFns(n.body.statements), ...n.body.statements.filter((s: any) => !ts.isFunctionDeclaration(s)).map((s: any) => this.S(s))]; }
    else if (n.body) body = [...pre, { t: 'ret', e: this.E(n.body) }];
    else throw new Cant('function without body');
    const r = { t: 'fn', name: name ?? (n.name && n.name.text) ?? null, params, body, fid: fid.id, vars: [...fid.names], boxed: [...fid.captured], id: pos(n), arrow: ts.isArrowFunction(n) };
    this.scope = saveScope; return r;
  }
  hoist(stmts: any, fnLevel: boolean) {
    for (const st of stmts) {
      if (ts.isFunctionDeclaration(st) && st.name) { if (fnLevel) this.declareFn(st.name.text); else if (!this.scope.vars.has(st.name.text)) this.declare(st.name.text); }
      else if (ts.isVariableStatement(st)) { const isVar = !(st.declarationList.flags & LETCONST); for (const d of st.declarationList.declarations) this.declNames(d.name, isVar); }
    }
    if (fnLevel) this.hoistVars(stmts);
  }
  hoistVars(stmts: any) {
    const visit = (n: any) => {
      if (ts.isFunctionLike(n)) return;
      if (ts.isVariableDeclarationList(n) && !(n.flags & LETCONST)) for (const d of n.declarations) this.declNames(d.name, true);
      ts.forEachChild(n, visit);
    };
    for (const st of stmts) visit(st);
  }
  declNames(name: any, isVar: boolean) { if (ts.isIdentifier(name)) { if (isVar) this.declareFn(name.text); else if (!this.scope.vars.has(name.text)) this.declare(name.text); } else for (const e of name.elements) if (!ts.isOmittedExpression(e)) this.declNames(e.name, isVar); }
  pattern(p: any, src: any, out: any[]) {
    if (ts.isIdentifier(p)) { const u = this.scope.vars.get(p.text) ?? this.declare(p.text); out.push({ t: 'let', n: u, init: src }); return; }
    const withDef = (v: any, e: any) => e.initializer ? { t: 'cond', c: { t: 'bin', op: '===', a: v, b: { t: 'undef' } }, a: this.E(e.initializer), b: v, cid: null } : v;
    if (ts.isObjectBindingPattern(p)) {
      for (const e of p.elements) { if (e.dotDotDotToken) throw new Cant('object rest'); const key = e.propertyName ? this.propKey(e.propertyName) : { t: 'str', v: e.name.text }; this.pattern(e.name, withDef({ t: 'mem', o: src, k: key }, e), out); }
      return;
    }
    if (ts.isArrayBindingPattern(p)) {
      p.elements.forEach((e: any, i: number) => { if (ts.isOmittedExpression(e)) return; if (e.dotDotDotToken) throw new Cant('array rest'); this.pattern(e.name, withDef({ t: 'mem', o: src, k: { t: 'num', v: i } }, e), out); });
      return;
    }
    throw new Cant('pattern');
  }
  S(n: any): any {
    const id = pos(n);
    switch (n.kind) {
      case K.VariableStatement: return this.vardecl(n.declarationList);
      case K.ExpressionStatement: return { t: 'expr', e: this.E(n.expression) };
      case K.ReturnStatement: return { t: 'ret', e: n.expression ? this.E(n.expression) : null };
      case K.IfStatement: return { t: 'if', c: this.E(n.expression), a: this.S(n.thenStatement), b: n.elseStatement ? this.S(n.elseStatement) : null, cid: pos(n.expression) };
      case K.Block: { this.push(false); this.hoist(n.statements, false); const body = [...this.hoistedFns(n.statements), ...n.statements.filter((s: any) => !ts.isFunctionDeclaration(s)).map((s: any) => this.S(s))]; this.pop(); return { t: 'block', body }; }
      case K.EmptyStatement: return { t: 'block', body: [] };
      case K.ThrowStatement: return { t: 'throw', e: this.E(n.expression) };
      case K.BreakStatement: return { t: 'break', label: n.label?.text ?? null };
      case K.ContinueStatement: return { t: 'continue', label: n.label?.text ?? null };
      case K.LabeledStatement: { const b = this.S(n.statement); b.label = n.label.text; return b; }
      case K.WhileStatement: return { t: 'loop', kind: 'while', test: this.E(n.expression), body: this.S(n.statement), id, cid: pos(n.expression) };
      case K.DoStatement: return { t: 'loop', kind: 'do', test: this.E(n.expression), body: this.S(n.statement), id, cid: pos(n.expression) };
      case K.ForStatement: {
        this.push(false);
        if (n.initializer && ts.isVariableDeclarationList(n.initializer)) for (const d of n.initializer.declarations) this.declNames(d.name, !(n.initializer.flags & LETCONST));
        const init = n.initializer ? (ts.isVariableDeclarationList(n.initializer) ? this.vardecl(n.initializer) : { t: 'expr', e: this.E(n.initializer) }) : null;
        const r = { t: 'loop', kind: 'for', init, test: n.condition ? this.E(n.condition) : null, update: n.incrementor ? this.E(n.incrementor) : null, body: this.S(n.statement), id, cid: n.condition ? pos(n.condition) : null };
        this.pop(); return r;
      }
      case K.ForOfStatement: case K.ForInStatement: {
        this.push(false);
        const isOf = n.kind === K.ForOfStatement; const it = this.E(n.expression);
        let target: any; const pre: any[] = [];
        if (ts.isVariableDeclarationList(n.initializer)) {
          const d = n.initializer.declarations[0]; this.declNames(d.name, !(n.initializer.flags & LETCONST));
          if (ts.isIdentifier(d.name)) target = { t: 'var', n: this.lookup(d.name.text)!.u, up: 0 };
          else { const tn = this.fresh('it'); target = { t: 'var', n: tn, up: 0 }; this.pattern(d.name, target, pre); }
        } else target = this.target(n.initializer);
        const body = this.S(n.statement);
        const r = { t: 'loop', kind: isOf ? 'of' : 'in', it, target, pre, body, id, iid: pos(n.expression) };
        this.pop(); return r;
      }
      case K.TryStatement: {
        const b = this.S(n.tryBlock); let cv: any = null, c: any = null;
        if (n.catchClause) { this.push(false); if (n.catchClause.variableDeclaration) { const d = n.catchClause.variableDeclaration; if (!ts.isIdentifier(d.name)) throw new Cant('catch pattern'); cv = this.declare(d.name.text); } c = this.S(n.catchClause.block); this.pop(); }
        return { t: 'try', b, cv, c, f: n.finallyBlock ? this.S(n.finallyBlock) : null };
      }
      case K.SwitchStatement: {
        const d = this.E(n.expression); this.push(false);
        const allSt = n.caseBlock.clauses.flatMap((c: any) => [...c.statements]); this.hoist(allSt, false);
        const cases = n.caseBlock.clauses.map((c: any) => ({ test: c.expression ? this.E(c.expression) : null, body: c.statements.map((s: any) => this.S(s)), cid: c.expression ? pos(c.expression) : 'default' }));
        this.pop(); return { t: 'switch', d, cases, id };
      }
      case K.FunctionDeclaration: { const u = this.scope.vars.get(n.name.text) ?? this.declareFn(n.name.text); return { t: 'let', n: u, init: this.func(n, n.name.text) }; }
      case K.ClassDeclaration: throw new Cant('class');
    }
    throw new Cant('statement kind ' + ts.SyntaxKind[n.kind]);
  }
  hoistedFns(stmts: any): any[] { return stmts.filter((s: any) => ts.isFunctionDeclaration(s)).map((s: any) => this.S(s)); }
  vardecl(dl: any): any {
    const out: any[] = []; const lc = !!(dl.flags & LETCONST);
    for (const d of dl.declarations) {
      if (ts.isIdentifier(d.name)) { const u = this.scope.vars.get(d.name.text) ?? this.declare(d.name.text); if (d.initializer) out.push({ t: 'let', n: u, init: this.E(d.initializer) }); else if (lc) out.push({ t: 'let', n: u, init: { t: 'undef' } }); }
      else { if (!d.initializer) throw new Cant('pattern without init'); const tn = this.fresh('d'); out.push({ t: 'let', n: tn, init: this.E(d.initializer) }); this.pattern(d.name, { t: 'var', n: tn, up: 0 }, out); }
    }
    return out.length === 1 ? out[0] : { t: 'block', body: out, transparent: true };
  }
}
export function liftModule(lib: string, files: { rel: string; sf: any }[]): { mod: Mod; fns: Record<string, any>; open: Record<string, string> } {
  const names: Record<string, { kind: string; file: string }> = {};
  const strip = (e: any) => { while (e && ts.isParenthesizedExpression(e)) e = e.expression; return e; };
  const isFnInit = (e: any) => e && (ts.isArrowFunction(e) || ts.isFunctionExpression(e));
  const isReq = (e: any) => { e = strip(e); if (e && ts.isPropertyAccessExpression(e)) e = strip(e.expression); return e && ts.isCallExpression(e) && ts.isIdentifier(e.expression) && e.expression.text === 'require'; };
  for (const { rel, sf } of files) for (const st of sf.statements) {
    if (ts.isFunctionDeclaration(st) && st.name) names[st.name.text] = { kind: 'fn', file: rel };
    else if (ts.isVariableStatement(st)) for (const d of st.declarationList.declarations) {
      if (ts.isIdentifier(d.name)) { const ini = strip(d.initializer); names[d.name.text] = { kind: isReq(ini) ? 'dep' : isFnInit(ini) ? 'fn' : 'const', file: rel }; }
      else for (const e of d.name.elements) if (ts.isIdentifier(e.name)) names[e.name.text] = { kind: isReq(d.initializer) ? 'dep' : 'const', file: rel };
    }
  }
  for (const { rel, sf } of files) for (const st of sf.statements) if (ts.isImportDeclaration(st) && st.importClause) {
    const local = (st.moduleSpecifier as any).text.startsWith('.'); const k = local ? 'fn' : 'dep';
    const set = (nm: string) => { if (!names[nm]) names[nm] = { kind: k, file: rel }; };
    if (st.importClause.name) set(st.importClause.name.text);
    const nb = st.importClause.namedBindings; if (nb && ts.isNamedImports(nb)) for (const e of nb.elements) set(e.name.text);
  }
  const fns: Record<string, any> = {}; const open: Record<string, string> = {}; const items: any[] = [];
  const modPattern = (p: any, src: any, out: any[]) => {
    if (ts.isIdentifier(p)) { out.push({ name: p.text, e: src }); return; }
    if (ts.isObjectBindingPattern(p)) { for (const e of p.elements) { if (e.dotDotDotToken) throw new Cant('object rest'); const key = e.propertyName ? Lt.propKey(e.propertyName) : { t: 'str', v: e.name.text }; modPattern(e.name, { t: 'mem', o: src, k: key }, out); } return; }
    if (ts.isArrayBindingPattern(p)) { p.elements.forEach((e: any, i: number) => { if (ts.isOmittedExpression(e)) return; modPattern(e.name, { t: 'mem', o: src, k: { t: 'num', v: i } }, out); }); return; }
    throw new Cant('pattern');
  };
  if (!names['exports']) names['exports'] = { kind: 'const', file: '' }; items.push({ kind: 'const', name: 'exports', e: { t: 'obj', props: [] }, file: '' });
  const L = new Lifter(lib, names); const Lt = L;
  for (const { rel, sf } of files) {
    L.scope = { vars: new Map(), fn: { id: ++FNID, parent: null, names: new Set(), captured: new Set() }, isFn: true, parent: null };
    const tryFn = (name: string, node: any) => { try { const f = L.func(node, name); f.file = rel; fns[name] = f; } catch (e: any) { if (e instanceof Cant) open[name] = e.why; else throw e; } };
    for (const st of sf.statements) {
      if (ts.isFunctionDeclaration(st) && st.name) tryFn(st.name.text, st);
      else if (ts.isVariableStatement(st)) for (const d of st.declarationList.declarations) {
        if (!ts.isIdentifier(d.name)) {
          if (d.initializer && !isReq(d.initializer)) {
            const tn = '$pat' + (L.tmp++); names[tn] = { kind: 'const', file: rel };
            try { items.push({ kind: 'const', name: tn, e: L.E(d.initializer), file: rel }); const out: any[] = []; modPattern(d.name, { t: 'mod', n: tn, kind: 'const' }, out); for (const o of out) { names[o.name] = { kind: 'const', file: rel }; items.push({ kind: 'const', name: o.name, e: o.e, file: rel }); } } catch (e: any) { if (e instanceof Cant) items.push({ kind: 'const', name: tn, open: e.why, file: rel }); else throw e; }
          }
          continue;
        }
        const ini = strip(d.initializer); const nm = d.name.text;
        if (names[nm]?.kind === 'fn' && isFnInit(ini)) tryFn(nm, ini);
        else if (names[nm]?.kind === 'const') { if (!ini) { items.push({ kind: 'const', name: nm, e: { t: 'undef' }, file: rel }); continue; } try { items.push({ kind: 'const', name: nm, e: L.E(ini), file: rel }); } catch (e: any) { if (e instanceof Cant) items.push({ kind: 'const', name: nm, open: e.why, file: rel }); else throw e; } }
      } else if (ts.isExpressionStatement(st) && ts.isBinaryExpression(st.expression) && st.expression.operatorToken.kind === K.EqualsToken && st.expression.left.getText() === 'module.exports' && isFnInit(strip(st.expression.right))) {
        names['module.exports'] = { kind: 'fn', file: rel }; tryFn('module.exports', strip(st.expression.right));
      } else if (ts.isExpressionStatement(st) && ts.isBinaryExpression(st.expression) && st.expression.operatorToken.kind === K.EqualsToken && /^(module\.)?exports\.\w+$/.test(st.expression.left.getText()) && isFnInit(strip(st.expression.right))) {
        tryFn(st.expression.left.getText().replace(/^(module\.)?exports\./, ''), strip(st.expression.right));
      } else if (ts.isFunctionDeclaration(st) || ts.isImportDeclaration(st) || ts.isEmptyStatement(st) || ts.isVariableStatement(st)) { }
      else if (ts.isExpressionStatement(st) && ts.isStringLiteral(st.expression)) { }
      else if (ts.isClassDeclaration(st)) items.push({ kind: 'stmt', open: 'class', file: rel });
      else { try { items.push({ kind: 'stmt', s: L.S(st), file: rel }); } catch (e: any) { if (e instanceof Cant) items.push({ kind: 'stmt', open: e.why, file: rel }); else throw e; } }
    }
  }
  const strict = files.some(f => /^\s*(['"]use strict['"]|export |import )/m.test(f.sf.text) && (/^\s*['"]use strict['"]/m.test(f.sf.text) || /^\s*(export|import)\s/m.test(f.sf.text)));
  return { mod: { lib, files: files.map(f => f.rel), items, names, strict }, fns, open };
}
export function graphOf(fn: any, fname: string): { nodes: any[]; edges: [string, string, string][] } {
  const nodes: any[] = []; const edges: [string, string, string][] = []; let c = 0;
  const mk = (kind: string, label: string, parent: string | null) => { const id = fname + '#' + (c++); nodes.push({ id, kind, label, parent }); if (parent) edges.push([parent, id, 'made-of']); return id; };
  const walk = (x: any, par: string) => {
    if (!x || typeof x !== 'object') return;
    if (Array.isArray(x)) { for (const y of x) walk(y, par); return; }
    let me = par;
    switch (x.t) {
      case 'fn': me = mk('fn', x.name ?? 'closure', par); break;
      case 'loop': me = mk('loop', x.kind + '-loop', par); break;
      case 'if': case 'cond': case 'switch': case 'and': case 'or': case 'nullish': me = mk('cut', x.t, par); break;
      case 'callfn': me = mk('call', x.n, par); edges.push([me, 'fn:' + x.n, 'calls']); break;
      case 'calldep': me = mk('dep', x.n, par); break;
      case 'mcall': me = mk('prim', '.' + (x.m ?? '[]'), par); break;
      case 'gcall': me = mk('prim', x.n, par); break;
      case 'new': me = mk('prim', 'new ' + x.n, par); break;
      case 're': me = mk('prim', '/' + x.src + '/' + x.flags, par); break;
      case 'mod': if (x.kind === 'const') me = mk('const', x.n, par); break;
    }
    for (const k of Object.keys(x)) if (k !== 't') walk(x[k], me);
  };
  walk(fn.body, mk('fn', fname, null));
  return { nodes, edges };
}

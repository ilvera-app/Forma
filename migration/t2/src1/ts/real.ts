// src1/ts/real.ts: load the REAL library code (optionally with PROBES that record intermediate values of sub-parts: conditions, local calls, loop rounds).
// A probe does not change behaviour: __p(id, value) returns value.
import { readFileSync, existsSync, statSync } from 'node:fs';
import path from 'node:path';
import vm from 'node:vm';
import { builtinModules, createRequire } from 'node:module';
const req = createRequire(import.meta.url);
const ts = req('typescript');
const K = ts.SyntaxKind;
export const AI = 'C:/Users/ilver/Desktop/AI';
export const DEPS = AI + '/rb1/deps/node_modules';
export const RB = AI + '/rb1/repos/';
export const LIBS: { name: string; files: string[]; version: string }[] = JSON.parse(readFileSync(AI + '/rb1/libs.json', 'utf8')).libs;
// deterministic Math.random (same generator in the Rust runtime): some libraries draw a random token at load time
let RS = 12345;
export function resetRandom() { RS = 12345; }
Math.random = () => { RS = (RS + 0x6D2B79F5) | 0; let t = RS; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
// frozen clock for tests: new Date() / Date.now() give one fixed time in the real code, the concept evaluator and Rust
export const FIXED_NOW = 1700000000000;
const RealDate = Date;
class FakeDate extends RealDate { constructor(...a: any[]) { if (a.length === 0) super(FIXED_NOW); else super(...(a as [any])); } static now() { return FIXED_NOW; } }
(globalThis as any).Date = FakeDate;
export const libDir = (lib: string) => RB + lib + '/package';
const pos = (n: any) => n.getStart() + ':' + n.getEnd();
export function ser(v: any, d = 0): string {
  if (v === undefined) return 'U'; if (v === null) return 'N';
  if (typeof v === 'number') return Object.is(v, -0) ? 'n-0' : 'n' + String(v);
  if (typeof v === 'string') return 's' + JSON.stringify(v.length > 300 ? v.slice(0, 300) + '...' : v);
  if (typeof v === 'boolean') return v ? 'T' : 'F';
  if (typeof v === 'function') return 'fn'; if (typeof v === 'bigint') return 'big' + v;
  if (d > 3) return '..';
  if (Array.isArray(v)) return '[' + v.slice(0, 40).map(x => ser(x, d + 1)).join(',') + (v.length > 40 ? ',+' + v.length : '') + ']';
  if (v instanceof RegExp) return 're' + String(v);
  if (v instanceof Error) return 'err' + v.name + ':' + v.message;
  try { return '{' + Object.keys(v).slice(0, 40).map(k => JSON.stringify(k) + ':' + ser(v[k], d + 1)).join(',') + '}'; } catch { return 'obj'; }
}
// ---- probe transformer: wraps conditions, local call results, loop rounds
export function probeText(text: string, file: string, fnNames: Set<string>): string {
  const sf = ts.createSourceFile(file, text, ts.ScriptTarget.Latest, true, ts.ScriptKind.JS);
  const f = ts.factory;
  const wrap = (key: string, e: any) => f.createCallExpression(f.createIdentifier('__p'), undefined, [f.createStringLiteral(key), e]);
  const tr = (ctx: any) => {
    const visit = (n: any): any => {
      const kids = () => ts.visitEachChild(n, visit, ctx);
      if (ts.isIfStatement(n)) { const c = n.expression; return f.updateIfStatement(n, wrap('c' + pos(c), ts.visitNode(c, visit) as any), ts.visitNode(n.thenStatement, visit) as any, n.elseStatement ? ts.visitNode(n.elseStatement, visit) as any : undefined); }
      if (ts.isConditionalExpression(n)) { const c = n.condition; return f.updateConditionalExpression(n, wrap('c' + pos(c), ts.visitNode(c, visit) as any), n.questionToken, ts.visitNode(n.whenTrue, visit) as any, n.colonToken, ts.visitNode(n.whenFalse, visit) as any); }
      if (ts.isBinaryExpression(n) && [K.AmpersandAmpersandToken, K.BarBarToken, K.QuestionQuestionToken].includes(n.operatorToken.kind)) { const l = n.left; return f.updateBinaryExpression(n, wrap('c' + pos(l), ts.visitNode(l, visit) as any), n.operatorToken, ts.visitNode(n.right, visit) as any); }
      if (ts.isWhileStatement(n) || ts.isDoStatement(n) || ts.isForStatement(n) || ts.isForOfStatement(n) || ts.isForInStatement(n)) {
        const key = 'L' + pos(n); let body = ts.visitNode(n.statement, visit) as any;
        const mark = f.createExpressionStatement(wrap(key, f.createNumericLiteral('1')));
        body = ts.isBlock(body) ? f.updateBlock(body, [mark, ...body.statements]) : f.createBlock([mark, body]);
        if (ts.isWhileStatement(n)) return f.updateWhileStatement(n, wrap('c' + pos(n.expression), ts.visitNode(n.expression, visit) as any), body);
        if (ts.isDoStatement(n)) return f.updateDoStatement(n, body, wrap('c' + pos(n.expression), ts.visitNode(n.expression, visit) as any));
        if (ts.isForStatement(n)) return f.updateForStatement(n, n.initializer ? ts.visitNode(n.initializer, visit) as any : undefined, n.condition ? wrap('c' + pos(n.condition), ts.visitNode(n.condition, visit) as any) : undefined, n.incrementor ? ts.visitNode(n.incrementor, visit) as any : undefined, body);
        if (ts.isForOfStatement(n)) return f.updateForOfStatement(n, n.awaitModifier, ts.visitNode(n.initializer, visit) as any, ts.visitNode(n.expression, visit) as any, body);
        return f.updateForInStatement(n, ts.visitNode(n.initializer, visit) as any, ts.visitNode(n.expression, visit) as any, body);
      }
      if (ts.isCallExpression(n) && ts.isIdentifier(n.expression) && fnNames.has(n.expression.text)) return wrap('r' + pos(n), ts.visitEachChild(n, visit, ctx));
      return kids();
    };
    return (s: any) => ts.visitNode(s, visit);
  };
  const res = ts.transform(sf, [tr]); const out = ts.createPrinter().printFile(res.transformed[0]); res.dispose(); return out;
}
// ---- module loader (like rb1/ts/lib.ts loadModule, plus probes)
export type Mod = { exports: any; all: Record<string, any>; file: string };
export class Real {
  cache = new Map<string, Mod>(); events: [string, string][] = []; on = false; fnNames = new Set<string>(); probes: boolean;
  constructor(probes: boolean) { this.probes = probes; }
  p = (k: string, v: any) => { if (this.on) this.events.push([k, ser(v)]); return v; };
  resolveFile(from: string, name: string): string | null { const base = path.resolve(path.dirname(from), name); for (const c of [base, base + '.js', base + '.json', base + '/index.js']) if (existsSync(c) && statSync(c).isFile()) return c; return null; }
  resolvePkg(name: string): string | null {
    const parts = name.split('/'); const pk = name.startsWith('@') ? parts.slice(0, 2).join('/') : parts[0]; const rest = name.startsWith('@') ? parts.slice(2) : parts.slice(1);
    const dir = path.join(DEPS, pk); if (!existsSync(dir)) return null;
    if (rest.length) return this.resolveFile(dir + '/x', './' + rest.join('/'));
    let main = 'index.js'; try { main = JSON.parse(readFileSync(dir + '/package.json', 'utf8')).main || 'index.js'; } catch { }
    return this.resolveFile(dir + '/x', './' + main);
  }
  load(file: string, probed: boolean): Mod {
    file = path.resolve(file).replace(/\\/g, '/'); const hit = this.cache.get(file); if (hit) return hit; resetRandom();
    const text = readFileSync(file, 'utf8');
    if (file.endsWith('.json')) { const m: Mod = { exports: JSON.parse(text), all: {}, file }; this.cache.set(file, m); return m; }
    const sf0 = ts.createSourceFile(file, text, ts.ScriptTarget.Latest, true, ts.ScriptKind.JS);
    const names: string[] = [];
    for (const st of sf0.statements) { if (ts.isFunctionDeclaration(st) && st.name) names.push(st.name.text); else if (ts.isVariableStatement(st)) for (const d of st.declarationList.declarations) if (ts.isIdentifier(d.name)) names.push(d.name.text); }
    let src = text;
    if (probed && this.probes) src = probeText(text, file, this.fnNames);
    const isEsm = /^\s*(export|import)\s/m.test(text);
    let code = isEsm ? ts.transpileModule(src, { compilerOptions: { module: ts.ModuleKind.CommonJS, target: ts.ScriptTarget.ES2020, allowJs: true } }).outputText : src;
    code += '\n;' + names.map(n => `try{__all[${JSON.stringify(n)}]=${n}}catch(e){}`).join(';');
    const mod: Mod = { exports: {}, all: {}, file }; this.cache.set(file, mod);
    const modObj = { exports: mod.exports };
    const myRequire = (name: string) => {
      const bare = name.replace(/^node:/, ''); if (builtinModules.includes(bare)) return req(bare);
      if (name.startsWith('.') || name.startsWith('/')) { const f = this.resolveFile(file, name); if (!f) throw new Error('missing ' + name); return this.load(f, probed).exports; }
      const f = this.resolvePkg(name); if (!f) throw new Error('missing dependency ' + name); return this.load(f, false).exports;
    };
    const fn = new Function('require', 'module', 'exports', '__filename', '__dirname', '__all', '__p', code);
    try { fn(myRequire, modObj, modObj.exports, file, path.dirname(file), mod.all, this.p); } catch (e: any) { mod.all['__loaderror'] = String(e?.message ?? e); }
    mod.exports = modObj.exports; return mod;
  }
  getFn(lib: string, file: string, name: string, probed = false): any {
    const mod = this.load(path.join(libDir(lib), file), probed);
    if (name === 'module.exports') return typeof mod.exports === 'function' ? mod.exports : (typeof mod.exports?.default === 'function' ? mod.exports.default : null);
    const f = mod.all[name]; return typeof f === 'function' ? f : null;
  }
}
// hang guard around a call
const ctx = vm.createContext({ __f: null, __a: null });
const scr = new vm.Script('__f(...__a)');
export function timedCall(f: any, args: any[], ms = 250): any { if (process.env.NOVM) return f(...args); ctx.__f = f; ctx.__a = args; try { return scr.runInContext(ctx, { timeout: ms }); } finally { ctx.__f = null; ctx.__a = null; } }

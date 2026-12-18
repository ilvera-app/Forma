// mg1/ts/lib.ts: MG1 READ core. (a) loader: load a library file as a module, follow require / import of OTHER packages and node built-ins
// (black boxes: only RUN), (b) TIME LIMIT around every call of a real function (vm timeout; a never-ending call = a "hang", never a crash),
// (c) parameter TYPE inference from how a function uses its parameters, (d) inventory of functions with callees / dependencies.
import { readFileSync, existsSync, statSync } from 'node:fs';
import path from 'node:path';
import vm from 'node:vm';
import { builtinModules, createRequire } from 'node:module';
const req = createRequire(import.meta.url);
const ts = req('typescript');
const K = ts.SyntaxKind;
export const AI = 'C:/Users/ilver/Desktop/AI';
export const DEPS = AI + '/mg1/deps/node_modules';
export const LIBS: Record<string, [string, string[]]> = {
  'string-similarity': [AI + '/data_night/repos_new/string-similarity', ['src/index.js']],
  'fill-range': [AI + '/data_night/repos_new/fill-range', ['index.js']],
  'dequal': [AI + '/tsmeasure/repos/dequal', ['src/index.js', 'src/lite.js', 'src/alts.js']],
  'js-levenshtein': [AI + '/data_night/repos_new/js-levenshtein', ['index.js']],
  'ini': [AI + '/data_night/repos_new/ini', ['lib/ini.js']],
  'parse-numeric-range': [AI + '/data_night/repos_new/parse-numeric-range', ['index.js']],
  'escape-html': [AI + '/data_night/repos_new/escape-html', ['index.js']],
  'fast-json-stable-stringify': [AI + '/data_night/repos_new/fast-json-stable-stringify', ['index.js']],
  'rfdc': [AI + '/data_night/repos_new/rfdc', ['index.js']],
  'is-plain-obj': [AI + '/data_night/repos_new/is-plain-obj', ['index.js']],
  'to-regex-range': [DEPS + '/to-regex-range', ['index.js']],
};
export const TIME_MS = Number(process.env.MG1_TIME_MS ?? 250);

// ---------------- time limit ----------------
const ctx = vm.createContext({ __f: null, __t: null, __a: null });
const scr = new vm.Script('__f.apply(__t, __a)');
export class HangError extends Error { constructor(m = 'hangs: no end within ' + TIME_MS + ' ms') { super(m); this.name = 'HangError'; } }
export function timed<T extends (...a: any[]) => any>(f: T, ms = TIME_MS): T {
  const g = function (this: any, ...a: any[]) {
    ctx.__f = f; ctx.__t = this; ctx.__a = a;
    try { return scr.runInContext(ctx, { timeout: ms }); }
    catch (e: any) { if (e && (e.code === 'ERR_SCRIPT_EXECUTION_TIMEOUT' || /timed out/i.test(String(e.message)))) throw new HangError(); throw e; }
    finally { ctx.__f = null; ctx.__a = null; }
  };
  return g as any;
}

// ---------------- dependency log ----------------
export type Dep = { local: string; module: string; kind: 'pkg' | 'builtin' | 'local' | 'missing'; member?: string };
export const missing = new Set<string>();

// ---------------- module loader ----------------
type Mod = { exports: any; all: Record<string, any>; file: string; deps: Dep[] };
const modCache = new Map<string, Mod>();
function topNames(sf: any): string[] {
  const out: string[] = [];
  for (const st of sf.statements) {
    if (ts.isFunctionDeclaration(st) && st.name) out.push(st.name.text);
    else if (ts.isVariableStatement(st)) for (const d of st.declarationList.declarations) if (ts.isIdentifier(d.name)) out.push(d.name.text);
  }
  return out;
}
function resolveFile(from: string, name: string): string | null {
  const base = path.resolve(path.dirname(from), name);
  for (const c of [base, base + '.js', base + '.json', base + '/index.js']) if (existsSync(c) && statSync(c).isFile()) return c;
  return null;
}
function resolvePkg(from: string, name: string): string | null {
  const [pk, ...rest] = name.startsWith('@') ? [name.split('/').slice(0, 2).join('/'), ...name.split('/').slice(2)] : [name.split('/')[0], ...name.split('/').slice(1)];
  const roots = []; let d = path.dirname(from);
  for (let i = 0; i < 6; i++) { roots.push(path.join(d, 'node_modules')); const p = path.dirname(d); if (p === d) break; d = p; }
  roots.push(DEPS);
  for (const r of roots) {
    const dir = path.join(r, pk); if (!existsSync(dir)) continue;
    if (rest.length) { const f = resolveFile(dir + '/x', './' + rest.join('/')); if (f) return f; continue; }
    let main = 'index.js'; try { main = JSON.parse(readFileSync(dir + '/package.json', 'utf8')).main || 'index.js'; } catch { }
    const f = resolveFile(dir + '/x', './' + main); if (f) return f;
  }
  return null;
}
export function loadModule(file: string): Mod {
  file = path.resolve(file).replace(/\\/g, '/');
  const hit = modCache.get(file); if (hit) return hit;
  let text = readFileSync(file, 'utf8');
  if (file.endsWith('.json')) { const m: Mod = { exports: JSON.parse(text), all: {}, file, deps: [] }; modCache.set(file, m); return m; }
  const sf0 = ts.createSourceFile(file, text, ts.ScriptTarget.Latest, true, ts.ScriptKind.JS);
  const names = topNames(sf0);
  const isEsm = /^\s*(export|import)\s/m.test(text);
  let code = isEsm ? ts.transpileModule(text, { compilerOptions: { module: ts.ModuleKind.CommonJS, target: ts.ScriptTarget.ES2020, allowJs: true } }).outputText : text;
  code += '\n;' + names.map(n => `try{__all[${JSON.stringify(n)}]=${n}}catch(e){}`).join(';');
  const mod: Mod = { exports: {}, all: {}, file, deps: [] }; modCache.set(file, mod);
  const modObj = { exports: mod.exports };
  const myRequire = (name: string) => {
    const bare = name.replace(/^node:/, '');
    if (builtinModules.includes(bare)) { mod.deps.push({ local: '', module: bare, kind: 'builtin' }); return req(bare); }
    if (name.startsWith('.') || name.startsWith('/')) {
      const f = resolveFile(file, name); if (!f) { missing.add(name); return missingProxy(name); }
      mod.deps.push({ local: '', module: name, kind: 'local' }); return loadModule(f).exports;
    }
    const f = resolvePkg(file, name);
    if (!f) { missing.add(name); mod.deps.push({ local: '', module: name, kind: 'missing' }); return missingProxy(name); }
    mod.deps.push({ local: '', module: name, kind: 'pkg' }); return loadModule(f).exports;
  };
  const fn = new Function('require', 'module', 'exports', '__filename', '__dirname', '__all', code);
  try { fn(myRequire, modObj, modObj.exports, file, path.dirname(file), mod.all); } catch (e: any) { mod.all['__loaderror'] = String(e?.message ?? e); }
  mod.exports = modObj.exports;
  return mod;
}
function missingProxy(name: string): any { const f: any = function () { throw new Error('missing dependency: ' + name); }; return new Proxy(f, { get: (_t, p) => (p === 'then' ? undefined : missingProxy(name + '.' + String(p))), apply: () => { throw new Error('missing dependency: ' + name); } }); }

// ---------------- inventory (AST) ----------------
export type FnInfo = { lib: string; file: string; name: string; line: number; node: any; sf: any; params: string[]; exported: boolean; src: string; callees: string[]; deps: Dep[]; paramNodes: any[]; viaExports?: boolean };
function fnNodeOf(n: any): any | null {
  if (!n) return null;
  if (ts.isFunctionDeclaration(n) || ts.isArrowFunction(n) || ts.isFunctionExpression(n)) return n;
  if (ts.isParenthesizedExpression(n)) return fnNodeOf(n.expression);
  // IIFE: (function(){ ...; return function(a,b){} })()
  if (ts.isCallExpression(n) && (ts.isFunctionExpression(n.expression) || ts.isParenthesizedExpression(n.expression))) {
    const inner = fnNodeOf(n.expression); const body = inner?.body;
    if (body && ts.isBlock(body)) { for (let i = body.statements.length - 1; i >= 0; i--) { const s = body.statements[i]; if (ts.isReturnStatement(s) && s.expression) return fnNodeOf(s.expression); } }
  }
  return null;
}
export function inventory(lib: string, only?: string[]): FnInfo[] {
  const [dir, files] = LIBS[lib]; const out: FnInfo[] = [];
  for (const rel of files) {
    const fp = path.join(dir, rel).replace(/\\/g, '/'); const text = readFileSync(fp, 'utf8');
    const sf = ts.createSourceFile(rel, text, ts.ScriptTarget.Latest, true, ts.ScriptKind.JS);
    const exportedNames = new Set<string>(); let defaultFn: any = null;
    const walkExp = (n: any) => {
      if (ts.isBinaryExpression(n) && n.operatorToken.kind === K.EqualsToken && /^(module\.)?exports/.test(n.left.getText(sf))) {
        if (n.left.getText(sf) === 'module.exports' || n.left.getText(sf) === 'exports.default') {
          if (ts.isIdentifier(n.right)) exportedNames.add(n.right.text);
          else if (ts.isObjectLiteralExpression(n.right)) for (const p of n.right.properties) { if (ts.isShorthandPropertyAssignment(p)) exportedNames.add(p.name.text); else if (ts.isPropertyAssignment(p) && ts.isIdentifier(p.initializer)) exportedNames.add(p.initializer.text); }
          else { const fnn = fnNodeOf(n.right); if (fnn && !defaultFn) defaultFn = fnn; }
        } else if (ts.isIdentifier(n.right)) exportedNames.add(n.right.text);
      }
      ts.forEachChild(n, walkExp);
    };
    walkExp(sf);
    // require bindings
    const bind: { local: string; module: string; member?: string }[] = [];
    for (const st of sf.statements) {
      if (ts.isVariableStatement(st)) for (const d of st.declarationList.declarations) {
        const ini = d.initializer; if (!ini) continue;
        let call = ini; if (ts.isPropertyAccessExpression(call)) call = call.expression;
        if (ts.isCallExpression(call) && ts.isIdentifier(call.expression) && call.expression.text === 'require' && call.arguments[0] && ts.isStringLiteral(call.arguments[0])) {
          const m = call.arguments[0].text;
          if (ts.isIdentifier(d.name)) bind.push({ local: d.name.text, module: m, member: ts.isPropertyAccessExpression(ini) ? ini.name.text : undefined });
          else if (ts.isObjectBindingPattern(d.name)) for (const e of d.name.elements) if (ts.isIdentifier(e.name)) bind.push({ local: e.name.text, module: m, member: (e.propertyName ?? e.name).text });
        }
      }
      if (ts.isImportDeclaration(st) && st.importClause) {
        const m = (st.moduleSpecifier as any).text; const ic = st.importClause;
        if (ic.name) bind.push({ local: ic.name.text, module: m });
        if (ic.namedBindings && ts.isNamedImports(ic.namedBindings)) for (const e of ic.namedBindings.elements) bind.push({ local: e.name.text, module: m, member: (e.propertyName ?? e.name).text });
      }
    }
    const items: any[] = [];
    const add = (name: string, node: any, exp: boolean, via = false) => items.push({ name, node, exp, via });
    for (const st of sf.statements) {
      const isExp = !!(st.modifiers && st.modifiers.some((m: any) => m.kind === K.ExportKeyword));
      if (ts.isFunctionDeclaration(st) && st.name) add(st.name.text, st, isExp);
      if (ts.isVariableStatement(st)) for (const d of st.declarationList.declarations) if (d.initializer && ts.isIdentifier(d.name)) { const fnn = (ts.isArrowFunction(d.initializer) || ts.isFunctionExpression(d.initializer)) ? d.initializer : null; if (fnn) add(d.name.text, d, isExp); }
    }
    if (defaultFn) add('module.exports', defaultFn, true, true);
    const names = new Set(items.map(i => i.name));
    for (const it of items) {
      if (only && !only.includes(it.name)) continue;
      const calls = new Set<string>(); const used = new Set<string>(); const usedMember = new Set<string>();
      const vis = (n: any) => {
        if (ts.isCallExpression(n) && ts.isIdentifier(n.expression) && names.has(n.expression.text) && n.expression.text !== it.name) calls.add(n.expression.text);
        if (ts.isIdentifier(n) && bind.some(b => b.local === n.text)) {
          used.add(n.text); const par = n.parent;
          if (par && ts.isPropertyAccessExpression(par) && par.expression === n) usedMember.add(n.text + '.' + par.name.text);
        }
        ts.forEachChild(n, vis);
      };
      vis(it.node);
      const deps: Dep[] = [];
      for (const b of bind) if (used.has(b.local)) {
        const bare = b.module.replace(/^node:/, ''); const kind = builtinModules.includes(bare) ? 'builtin' : (b.module.startsWith('.') ? 'local' : (resolvePkg(fp, b.module) ? 'pkg' : 'missing'));
        const members = [...usedMember].filter(x => x.startsWith(b.local + '.')).map(x => x.slice(b.local.length + 1));
        if (members.length && kind === 'builtin') for (const m of members) deps.push({ local: b.local, module: b.module, kind, member: m }); else deps.push({ local: b.local, module: b.module, kind, member: b.member });
      }
      const fnn = (it.node.initializer && (ts.isArrowFunction(it.node.initializer) || ts.isFunctionExpression(it.node.initializer))) ? it.node.initializer : it.node;
      const params = (fnn.parameters ?? []).map((p: any, i: number) => ts.isIdentifier(p.name) ? p.name.text : 'p' + i);
      out.push({ lib, file: rel, name: it.name, line: sf.getLineAndCharacterOfPosition(it.node.getStart()).line + 1, node: fnn, sf, params, paramNodes: fnn.parameters ?? [], exported: it.exp || exportedNames.has(it.name), src: it.node.getText(), callees: [...calls], deps, viaExports: it.via });
    }
  }
  return out;
}
export function getFn(lib: string, file: string, name: string): ((...a: any[]) => any) | null {
  const [dir] = LIBS[lib]; const mod = loadModule(path.join(dir, file));
  if (name === 'module.exports') return typeof mod.exports === 'function' ? mod.exports : (typeof mod.exports?.default === 'function' ? mod.exports.default : null);
  const f = mod.all[name]; return typeof f === 'function' ? f : null;
}
export function getModDeps(lib: string, file: string): Dep[] { const [dir] = LIBS[lib]; return loadModule(path.join(dir, file)).deps; }

// ---------------- type inference ----------------
export type PT = { t: any; steer: any[]; why: string[]; fields: string[]; ftypes: Record<string, any>; strong: boolean };
const STR_M = new Set(['charCodeAt', 'charAt', 'codePointAt', 'substring', 'substr', 'split', 'trim', 'trimStart', 'trimEnd', 'toLowerCase', 'toUpperCase', 'replace', 'replaceAll', 'startsWith', 'endsWith', 'padStart', 'padEnd', 'match', 'matchAll', 'repeat', 'localeCompare', 'normalize', 'search']);
const LIST_M = new Set(['push', 'pop', 'shift', 'unshift', 'map', 'filter', 'forEach', 'reduce', 'reduceRight', 'join', 'some', 'every', 'find', 'findIndex', 'sort', 'reverse', 'flat', 'flatMap', 'splice', 'fill']);
const BOTH_M = new Set(['slice', 'indexOf', 'lastIndexOf', 'includes', 'concat', 'at']);
const NUM_M = new Set(['toFixed', 'toString', 'toPrecision']);
const MATH_NUM = /^Math\.(abs|floor|ceil|round|sqrt|max|min|pow|sign|trunc|log|exp|sin|cos)$/;
export function inferTypes(fi: FnInfo, calleeTypes: Record<string, { t: any; steer: any[] }[]> = {}): PT[] {
  const sf = fi.sf; const n = fi.params.length;
  const fev: Record<string, number>[][] = fi.params.map(() => []); const fevMap: Record<string, Record<string, number>>[] = fi.params.map(() => ({}));
  const ev = fi.params.map(() => ({ str: 0, num: 0, bool: 0, list: 0, fn: 0, obj: 0, map: 0, set: 0, typeof: new Set<string>(), steerX: new Set<string>(), fields: new Set<string>(), nullTest: false, why: [] as string[], strLit: false, numLit: false, elemStr: 0, elemNum: 0, strong: false }));
  const idx = (e: any) => ts.isIdentifier(e) ? fi.params.indexOf(e.text) : -1;
  const body = fi.node.body; if (!body) return fi.params.map(() => ({ t: 'any', steer: [], why: ['no body'], fields: [], ftypes: {}, strong: false }));
  const nodeStr = (e: any) => e.getText(sf);
  const visit = (nn: any) => {
    // typeof p === 'x'
    if (ts.isBinaryExpression(nn) && [K.EqualsEqualsEqualsToken, K.ExclamationEqualsEqualsToken, K.EqualsEqualsToken, K.ExclamationEqualsToken].includes(nn.operatorToken.kind)) {
      const [a, b] = [nn.left, nn.right];
      for (const [x, y] of [[a, b], [b, a]]) {
        if (ts.isTypeOfExpression(x) && ts.isStringLiteral(y)) { const i = idx(x.expression); if (i >= 0) { ev[i].typeof.add(y.text); ev[i].why.push('typeof==' + y.text); ev[i].strong = true; } }
        const i = idx(x);
        if (i >= 0) {
          if (ts.isStringLiteral(y)) { ev[i].str += 2; ev[i].strLit = true; ev[i].why.push('===str'); }
          else if (ts.isNumericLiteral(y) || (ts.isPrefixUnaryExpression(y) && ts.isNumericLiteral(y.operand))) { ev[i].num += 2; ev[i].numLit = true; ev[i].why.push('===num'); }
          else if (y.kind === K.TrueKeyword || y.kind === K.FalseKeyword) { ev[i].bool += 2; ev[i].why.push('===bool'); }
          else if (y.kind === K.NullKeyword) ev[i].nullTest = true;
        }
      }
    }
    // arithmetic / comparison
    if (ts.isBinaryExpression(nn)) {
      const op = nn.operatorToken.kind;
      const arith = [K.MinusToken, K.AsteriskToken, K.SlashToken, K.PercentToken, K.AsteriskAsteriskToken, K.LessThanToken, K.GreaterThanToken, K.LessThanEqualsToken, K.GreaterThanEqualsToken, K.MinusEqualsToken, K.PlusEqualsToken, K.AmpersandToken, K.BarToken, K.GreaterThanGreaterThanToken, K.LessThanLessThanToken].includes(op);
      for (const [x, y] of [[nn.left, nn.right], [nn.right, nn.left]]) {
        const i = idx(x); if (i < 0) continue;
        if (arith) {
          const yNum = ts.isNumericLiteral(y) || ts.isPrefixUnaryExpression(y) || (ts.isIdentifier(y) && idx(y) >= 0 && false);
          const yStr = ts.isStringLiteral(y) || ts.isTemplateExpression(y);
          if (yNum) { ev[i].num += 2; ev[i].why.push('arith'); } else if (yStr) { ev[i].str += 1; ev[i].why.push('cmp-str'); } else { ev[i].num += 1; ev[i].why.push('arith?'); }
        }
        if (op === K.PlusToken) { if (ts.isNumericLiteral(y)) { ev[i].num += 1; ev[i].why.push('+num'); } else if (ts.isStringLiteral(y) || ts.isTemplateExpression(y)) { ev[i].str += 1; ev[i].why.push('+str'); } }
      }
    }
    if (ts.isPrefixUnaryExpression(nn) && (nn.operator === K.MinusToken || nn.operator === K.TildeToken)) { const i = idx(nn.operand); if (i >= 0) { ev[i].num += 1; ev[i].why.push('neg'); } }
    if ((ts.isPostfixUnaryExpression(nn) || ts.isPrefixUnaryExpression(nn)) && (nn.operator === K.PlusPlusToken || nn.operator === K.MinusMinusToken)) { const i = idx(nn.operand); if (i >= 0) { ev[i].num += 3; ev[i].why.push('++'); } }
    // property access / method call
    if (ts.isPropertyAccessExpression(nn)) {
      const i = idx(nn.expression);
      if (i >= 0) {
        const m = nn.name.text; const par = nn.parent; const isCall = par && ts.isCallExpression(par) && par.expression === nn;
        if (m === 'length') { ev[i].str += 1; ev[i].list += 1; ev[i].why.push('.length'); }
        else if (m === 'size' && !isCall) { ev[i].map += 1; ev[i].steerX.add('map'); ev[i].steerX.add('set'); ev[i].why.push('.size'); }
        else if (isCall) {
          if (STR_M.has(m)) { ev[i].str += 3; ev[i].why.push('.' + m + '()'); } else if (LIST_M.has(m)) { ev[i].list += 3; ev[i].why.push('.' + m + '()'); } else if (BOTH_M.has(m)) { ev[i].str += 1; ev[i].list += 1; ev[i].why.push('.' + m + '()'); } else if (m === 'call' || m === 'apply' || m === 'bind') ev[i].fn += 1;
          else if (NUM_M.has(m)) { ev[i].num += 1; } else if (['get', 'set', 'has', 'delete', 'keys', 'values', 'entries', 'add', 'clear'].includes(m)) { ev[i].map += 1; ev[i].steerX.add('map'); ev[i].steerX.add('set'); ev[i].why.push('.' + m + '()'); } else if (m === 'hasOwnProperty') { ev[i].obj += 1; ev[i].why.push('hasOwn'); }
          else { ev[i].obj += 1; ev[i].fields.add(m); ev[i].why.push('method .' + m); }
        } else { ev[i].obj += 2; ev[i].fields.add(m); ev[i].why.push('.' + m); }
      }
    }
    if (ts.isPropertyAccessExpression(nn) && ts.isPropertyAccessExpression(nn.expression)) {
      const i = idx(nn.expression.expression);
      if (i >= 0) { const f = nn.expression.name.text, m = nn.name.text; const o = (fevMap[i][f] ??= {}); const par = nn.parent; const isCall = par && ts.isCallExpression(par) && par.expression === nn;
        if (m === 'length') { o.str = (o.str ?? 0) + 1; o.list = (o.list ?? 0) + 1; } else if (isCall && STR_M.has(m)) o.str = (o.str ?? 0) + 3; else if (isCall && LIST_M.has(m)) o.list = (o.list ?? 0) + 3; else if (isCall && BOTH_M.has(m)) { o.str = (o.str ?? 0) + 1; o.list = (o.list ?? 0) + 1; } else { o.obj = (o.obj ?? 0) + 1; } }
    }
    if (ts.isElementAccessExpression(nn)) {
      const i = idx(nn.expression);
      if (i >= 0) { const a = nn.argumentExpression; if (ts.isStringLiteral(a)) { ev[i].obj += 2; ev[i].fields.add(a.text); } else { ev[i].str += 1; ev[i].list += 1; ev[i].why.push('[i]'); } }
      const j = idx(nn.argumentExpression); if (j >= 0) { ev[j].num += 1; ev[j].why.push('as-index'); }
    }
    if (ts.isCallExpression(nn)) {
      const cs = nodeStr(nn.expression);
      if (ts.isIdentifier(nn.expression)) { const i = idx(nn.expression); if (i >= 0) { ev[i].fn += 3; ev[i].why.push('called'); } }
      nn.arguments.forEach((a: any, k: number) => {
        const i = idx(a); if (i < 0) return;
        if (cs === 'Array.isArray') { ev[i].list += 3; ev[i].typeof.add('array'); ev[i].strong = true; ev[i].why.push('isArray'); }
        else if (MATH_NUM.test(cs) || cs === 'isNaN' || cs === 'Number.isInteger' || cs === 'Number.isFinite' || cs === 'Number.isNaN' || cs === 'isFinite') { ev[i].num += 2; ev[i].why.push(cs); }
        else if (cs === 'String.fromCharCode') { ev[i].num += 2; ev[i].why.push(cs); }
        else if (cs === 'parseInt' || cs === 'parseFloat') { ev[i].str += 1; ev[i].why.push(cs); }
        else if (cs === 'Object.keys' || cs === 'Object.entries' || cs === 'Object.values') { ev[i].obj += 2; ev[i].why.push(cs); }
        else if (ts.isIdentifier(nn.expression) && calleeTypes[nn.expression.text]) {
          const cp = calleeTypes[nn.expression.text][k]; if (cp) {
            const ct = cp.t; const st = cp.steer ?? [];
            if (ct === 'any' && st.length) { for (const m of st) { const nm = typeof m === 'string' ? m : m.list ? 'array' : m.rec ? 'object' : 'x'; const nm2 = ({ str: 'string', num: 'number', bool: 'boolean', fn: 'function' } as any)[nm] ?? nm; ev[i].typeof.add(nm2); ev[i].why.push('callee ' + nn.expression.text); } }
            else if (ct && ct !== 'any') { const key = typeof ct === 'string' ? ct : (ct.list ? 'list' : ct.rec ? 'obj' : 'x'); if (key === 'str' || key === 'num' || key === 'bool' || key === 'list' || key === 'obj') { (ev[i] as any)[key] += 2; ev[i].why.push('callee ' + nn.expression.text); if (key === 'list' && ct.list) { if (ct.list === 'str') ev[i].elemStr++; if (ct.list === 'num') ev[i].elemNum++; } } }
          }
        }
      });
    }
    if (ts.isBinaryExpression(nn) && nn.operatorToken.kind === K.InstanceOfKeyword) {
      const i = idx(nn.left); if (i >= 0) { const c = nodeStr(nn.right); if (c === 'Map') ev[i].map += 3; else if (c === 'Set') ev[i].set += 3; else if (c === 'Array') ev[i].list += 3; else ev[i].obj += 1; ev[i].why.push('instanceof ' + c); ev[i].strong = true; }
    }
    if (ts.isForInStatement(nn) || ts.isForOfStatement(nn)) { const e = nn.expression; const i = idx(e); if (i >= 0) { if (ts.isForInStatement(nn)) ev[i].obj += 2; else { ev[i].list += 1; ev[i].str += 1; } ev[i].why.push('for-in/of'); } }
    if (ts.isTemplateExpression(nn)) { /* `${p}` : no info */ }
    ts.forEachChild(nn, visit);
  };
  visit(body);
  const pairs: [number, number][] = [];
  const vp = (nn: any) => { if (ts.isBinaryExpression(nn) && [K.EqualsEqualsEqualsToken, K.ExclamationEqualsEqualsToken, K.EqualsEqualsToken, K.ExclamationEqualsToken].includes(nn.operatorToken.kind)) { const a = idx(nn.left), b = idx(nn.right); if (a >= 0 && b >= 0 && a !== b) pairs.push([a, b]); } ts.forEachChild(nn, vp); };
  vp(body);
  for (const [a, b] of pairs) { for (const k of ['str', 'num', 'bool', 'list', 'obj', 'fn', 'map', 'set'] as const) { const m = Math.max((ev[a] as any)[k], (ev[b] as any)[k]); (ev[a] as any)[k] = m; (ev[b] as any)[k] = m; } for (const t of ev[b].typeof) ev[a].typeof.add(t); for (const t of ev[a].typeof) ev[b].typeof.add(t); for (const t of ev[b].steerX) ev[a].steerX.add(t); for (const t of ev[a].steerX) ev[b].steerX.add(t); for (const f of ev[b].fields) ev[a].fields.add(f); for (const f of ev[a].fields) ev[b].fields.add(f); }
  return ev.map((e, i) => {
    const tset = e.typeof;
    const members: string[] = [];
    const tmap: Record<string, string> = { string: 'str', number: 'num', boolean: 'bool', function: 'fn', object: 'obj', undefined: 'absent', array: 'list' };
    for (const t of tset) { const m = tmap[t]; if (m && !members.includes(m)) members.push(m); }
    for (const m of e.steerX) if (!members.includes(m)) members.push(m);
    const scores: [string, number][] = [['str', e.str], ['num', e.num], ['bool', e.bool], ['list', e.list], ['fn', e.fn], ['obj', e.obj], ['map', e.map], ['set', e.set]];
    const best = scores.sort((a, b) => b[1] - a[1])[0];
    const toT = (m: string): any => m === 'list' ? { list: 'any' } : m === 'obj' ? { rec: [] } : m;
    let t: any = 'any'; let steer: any[] = [];
    if (members.length) { t = 'any'; steer = members.map(toT); }       // a type test means other kinds may arrive: scope is the wide union, probes lean to the tested kinds
    else if (best[1] >= 1) {
      const k = best[0];
      t = k === 'list' ? { list: e.elemNum && !e.elemStr ? 'num' : e.elemStr && !e.elemNum ? 'str' : 'any' } : k === 'obj' ? { rec: [] } : k;
    }
    const ftypes: Record<string, any> = {};
    for (const [f, o] of Object.entries(fevMap[i])) { const b = Object.entries(o).sort((a, c) => c[1] - a[1])[0]; if (b && b[1] >= 1 && b[0] !== 'obj') ftypes[f] = b[0] === 'list' ? { list: 'any' } : b[0]; }
    return { t, steer, why: e.why.slice(0, 6), fields: [...new Set([...e.fields, ...Object.keys(ftypes)])], ftypes, strong: e.strong };
  });
}

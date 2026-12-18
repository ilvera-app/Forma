// cp1/harvest.mjs: HARVEST the library's OWN tests and README examples as real inputs (static: calls with literal arguments; nothing is run).
// usage: node harvest.mjs  -> out/harvest.json { "lib/name": [ {args:[wire..], from:"file:line"} ] }   (name = function name or module.exports)
import { readFileSync, readdirSync, statSync, existsSync, writeFileSync } from 'node:fs';
import path from 'node:path';
import { ts } from '../lw1/ts/lift.mjs';
import { enc } from './lib/codec.mjs';
const AI = (process.env.FORMA_MIGRATION_ROOT + '');
const K = ts.SyntaxKind;
const libs = JSON.parse(readFileSync(AI + '/rb1/libs.json', 'utf8')).libs;
const table = JSON.parse(readFileSync(AI + '/rb1/out/table_final.json', 'utf8'));
class NoEval extends Error { }
function ev(n, env) {
  switch (n.kind) {
    case K.StringLiteral: case K.NoSubstitutionTemplateLiteral: return n.text;
    case K.NumericLiteral: return Number(n.text);
    case K.TrueKeyword: return true; case K.FalseKeyword: return false; case K.NullKeyword: return null;
    case K.ParenthesizedExpression: return ev(n.expression, env);
    case K.Identifier: if (n.text === 'undefined') return undefined; if (n.text === 'NaN') return NaN; if (n.text === 'Infinity') return Infinity; if (env.has(n.text)) return env.get(n.text); throw new NoEval();
    case K.PrefixUnaryExpression: { const x = ev(n.operand, env); if (n.operator === K.MinusToken) return -x; if (n.operator === K.PlusToken) return +x; if (n.operator === K.ExclamationToken) return !x; throw new NoEval(); }
    case K.ArrayLiteralExpression: return n.elements.map(e => { if (e.kind === K.SpreadElement || e.kind === K.OmittedExpression) throw new NoEval(); return ev(e, env); });
    case K.ObjectLiteralExpression: { const o = {}; for (const p of n.properties) { if (p.kind !== K.PropertyAssignment) throw new NoEval(); const k = p.name.kind === K.ComputedPropertyName ? ev(p.name.expression, env) : (p.name.text ?? ev(p.name, env)); o[k] = ev(p.initializer, env); } return o; }
    case K.RegularExpressionLiteral: { const m = /^\/(.*)\/([a-z]*)$/s.exec(n.text); return new RegExp(m[1], m[2]); }
    case K.BinaryExpression: { const a = ev(n.left, env), b = ev(n.right, env); switch (n.operatorToken.kind) { case K.PlusToken: return a + b; case K.MinusToken: return a - b; case K.AsteriskToken: return a * b; case K.SlashToken: return a / b; default: throw new NoEval(); } }
    case K.NewExpression: if (n.expression.text === 'RegExp' || n.expression.text === 'Date') { const a = (n.arguments || []).map(x => ev(x, env)); return n.expression.text === 'Date' ? new Date(...a) : new RegExp(...a); } throw new NoEval();
    case K.CallExpression: { // 'ab'.repeat(3), String.fromCharCode(..), Array(3).join(..) limited
      const e = n.expression; if (e.kind === K.PropertyAccessExpression) { const a = n.arguments.map(x => ev(x, env)); if (e.expression.kind === K.Identifier && e.expression.text === 'String' && e.name.text === 'fromCharCode') return String.fromCharCode(...a); const o = ev(e.expression, env); if (typeof o === 'string' && ['repeat', 'toUpperCase', 'toLowerCase', 'slice', 'trim', 'concat'].includes(e.name.text)) return o[e.name.text](...a); } throw new NoEval(); }
    default: throw new NoEval();
  }
}
function* walkFiles(dir, depth = 0) {
  if (depth > 5 || !existsSync(dir)) return;
  for (const f of readdirSync(dir)) {
    if (f === 'node_modules' || f === '.git') continue;
    const p = dir + '/' + f; const s = statSync(p);
    if (s.isDirectory()) yield* walkFiles(p, depth + 1); else yield p;
  }
}
const isTest = (p) => /(^|\/)(tests?|spec|__tests__|examples?)\//i.test(p) || /(^|\/)(test|tests|index\.test)\.[cm]?[jt]s$/.test(p) || /\.(test|spec)\.[cm]?[jt]s$/.test(p);
function sources(lib) {
  const out = [];
  for (const root of [AI + '/cp1/ext/repos/' + lib, AI + '/rb1/repos/' + lib + '/package']) {
    for (const p of walkFiles(root)) {
      if (/\.(js|cjs|mjs|ts)$/.test(p) && isTest(p.slice(root.length)) && statSync(p).size < 600000) out.push({ p, text: readFileSync(p, 'utf8'), kind: 'test' });
      else if (/readme\.md$/i.test(p)) { const t = readFileSync(p, 'utf8'); const blocks = [...t.matchAll(/```(?:js|javascript|ts|typescript)?\n([\s\S]*?)```/g)].map(m => m[1]); out.push({ p, text: blocks.join('\n;\n'), kind: 'readme' }); }
    }
  }
  return out;
}
const result = {}; const stats = {};
for (const l of libs) {
  const names = new Set(table.filter(r => r.lib === l.name).map(r => r.name));
  const srcs = sources(l.name); let nfiles = 0;
  const seen = new Set();
  for (const s of srcs) {
    nfiles++;
    let sf; try { sf = ts.createSourceFile(s.p, s.text, ts.ScriptTarget.Latest, true, s.p.endsWith('.ts') ? ts.ScriptKind.TS : ts.ScriptKind.JS); } catch { continue; }
    const def = new Set(); const named = new Set(); const env = new Map();   // identifiers bound to the module / its members
    const visit = (n) => {
      if (ts.isVariableDeclaration(n) && n.initializer) {
        const init = n.initializer; const reqCall = ts.isCallExpression(init) && init.expression.getText(sf) === 'require' ? init : (ts.isPropertyAccessExpression(init) && ts.isCallExpression(init.expression) && init.expression.expression.getText(sf) === 'require' ? init.expression : null);
        if (reqCall && reqCall.arguments[0] && ts.isStringLiteral(reqCall.arguments[0])) {
          const spec = reqCall.arguments[0].text; const mine = spec === l.name || spec.startsWith('.') || spec.startsWith('..') || spec.includes(l.name);
          if (mine) { if (ts.isIdentifier(n.name)) { if (ts.isPropertyAccessExpression(init)) named.add(n.name.text + '=' + init.name.text); else def.add(n.name.text); } else if (ts.isObjectBindingPattern(n.name)) for (const e of n.name.elements) named.add(e.name.getText(sf) + '=' + (e.propertyName ? e.propertyName.getText(sf) : e.name.getText(sf))); }
        } else { try { if (ts.isIdentifier(n.name) ) env.set(n.name.text, ev(init, env)); } catch { } }
      }
      if (ts.isImportDeclaration(n) && ts.isStringLiteral(n.moduleSpecifier)) { const spec = n.moduleSpecifier.text; if (spec === l.name || spec.startsWith('.') || spec.includes(l.name)) { const c = n.importClause; if (c) { if (c.name) def.add(c.name.text); if (c.namedBindings) { if (ts.isNamespaceImport(c.namedBindings)) def.add(c.namedBindings.name.text); else for (const e of c.namedBindings.elements) named.add(e.name.text + '=' + (e.propertyName ? e.propertyName.text : e.name.text)); } } } }
      ts.forEachChild(n, visit);
    };
    visit(sf);
    const namedMap = new Map([...named].map(x => x.split('=')));
    const call = (n) => {
      if (ts.isCallExpression(n)) {
        const e = n.expression; let target = null;
        if (ts.isIdentifier(e)) { if (def.has(e.text)) target = 'module.exports'; else if (namedMap.has(e.text)) target = namedMap.get(e.text); else if (names.has(e.text) && s.kind === 'readme') target = e.text; }
        else if (ts.isPropertyAccessExpression(e) && ts.isIdentifier(e.expression) && def.has(e.expression.text)) target = e.name.text;
        else if (ts.isPropertyAccessExpression(e) && s.kind === 'readme' && names.has(e.name.text)) target = e.name.text;
        if (target && names.has(target)) {
          try { const args = n.arguments.map(a => ev(a, env)); const k = l.name + '/' + target; const kk = k + JSON.stringify(enc(args)); if (!seen.has(kk)) { seen.add(kk); (result[k] ||= []).push({ args: enc(args), from: path.relative(AI, s.p).replace(/\\/g, '/') + ':' + (sf.getLineAndCharacterOfPosition(n.getStart(sf)).line + 1) }); } } catch (x) { if (!(x instanceof NoEval)) throw x; }
        }
      }
      ts.forEachChild(n, call);
    };
    call(sf);
  }
  stats[l.name] = { files: nfiles, keys: Object.keys(result).filter(k => k.startsWith(l.name + '/')).length, calls: Object.entries(result).filter(([k]) => k.startsWith(l.name + '/')).reduce((a, [, v]) => a + v.length, 0) };
  console.log(l.name, JSON.stringify(stats[l.name]));
}
writeFileSync(AI + '/cp1/out/harvest.json', JSON.stringify(result));
console.log('total functions with harvested calls', Object.keys(result).length, 'calls', Object.values(result).reduce((a, v) => a + v.length, 0));

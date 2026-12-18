// src1/ts/lift_all.ts: lift all 20 frozen libraries. out/lift_<lib>.json = {units:[{files, mod, fns, open, graphs}], inv}
import { writeFileSync, readFileSync, existsSync, statSync } from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
import { inventory } from '../../rb1/ts/lib.ts';
import { liftModule, graphOf } from './lift.ts';
import { LIBS, libDir } from './real.ts';
const req = createRequire(import.meta.url); const ts = req('typescript');
const only = process.argv[2];
for (const lib of LIBS) {
  if (only && lib.name !== only) continue;
  const inv = inventory(lib.name);
  const files = lib.files.map(rel => ({ rel, sf: ts.createSourceFile(rel, readFileSync(libDir(lib.name) + '/' + rel, 'utf8'), ts.ScriptTarget.Latest, true, ts.ScriptKind.JS) }));
  // pull in local files the frozen files import (same package, source available): lifted as concepts too, but not counted in the 181
  const have = new Set(files.map(f => f.rel)); const extra: string[] = [];
  const resolveLocal = (from: string, spec: string) => { const base = path.posix.normalize(path.posix.join(path.posix.dirname(from), spec)); for (const c of [base, base + '.js', base + '/index.js']) if (existsSync(libDir(lib.name) + '/' + c) && statSync(libDir(lib.name) + '/' + c).isFile()) return c; return null; };
  for (let qi = 0; qi < files.length; qi++) {
    const f = files[qi]; const specs: string[] = [];
    const vis = (n: any) => { if (ts.isImportDeclaration(n) && ts.isStringLiteral(n.moduleSpecifier)) specs.push(n.moduleSpecifier.text); else if (ts.isExportDeclaration(n) && n.moduleSpecifier && ts.isStringLiteral(n.moduleSpecifier)) specs.push(n.moduleSpecifier.text); else if (ts.isCallExpression(n) && ts.isIdentifier(n.expression) && n.expression.text === 'require' && n.arguments[0] && ts.isStringLiteral(n.arguments[0])) specs.push(n.arguments[0].text); ts.forEachChild(n, vis); };
    vis(f.sf);
    for (const sp of specs) if (sp.startsWith('.')) { const r = resolveLocal(f.rel, sp); if (r && !have.has(r) && !r.endsWith('.json')) { have.add(r); extra.push(r); files.push({ rel: r, sf: ts.createSourceFile(r, readFileSync(libDir(lib.name) + '/' + r, 'utf8'), ts.ScriptTarget.Latest, true, ts.ScriptKind.JS) }); } }
  }
  const topNames = (sf: any) => sf.statements.flatMap((st: any) => ts.isFunctionDeclaration(st) && st.name ? [st.name.text] : ts.isVariableStatement(st) ? st.declarationList.declarations.filter((d: any) => ts.isIdentifier(d.name)).map((d: any) => d.name.text) : []);
  const all = files.flatMap(f => [...topNames(f.sf), ...(/^\s*module\.exports\s*=\s*(function|\()/m.test(f.sf.text) ? ['module.exports'] : [])]); const dup = all.length !== new Set(all).size;
  const groups = dup ? files.map(f => [f]) : [files];
  const units: any[] = []; const status: Record<string, string> = {};
  for (const g of groups) {
    const { mod, fns, open } = liftModule(lib.name, g);
    const graphs: any = {}; for (const [n, f] of Object.entries(fns)) graphs[n] = graphOf(f, n);
    units.push({ files: g.map(x => x.rel), mod, fns, open, graphs });
  }
  const invOut = inv.map(i => { const u = units.find(u => u.files.includes(i.file))!; const lifted = !!u.fns[i.name]; return { file: i.file, name: i.name, params: i.params, exported: i.exported, lifted, why: lifted ? null : (u.open[i.name] ?? 'not found') }; });
  writeFileSync(`out/lift_${lib.name}.json`, JSON.stringify({ lib: lib.name, units, inv: invOut, extra }));
  console.log(lib.name, invOut.filter(i => i.lifted).length + '/' + invOut.length, invOut.filter(i => !i.lifted).map(i => i.name + ': ' + i.why).join(' | '));
}

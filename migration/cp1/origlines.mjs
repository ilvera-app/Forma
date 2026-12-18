// cp1/origlines.mjs: per original function: code lines, has-throw; per module: literal sets (for the anti-cheat rule). -> out/orig.json
import { readFileSync, writeFileSync } from 'node:fs';
import path from 'node:path';
import { ts, findFns, AI } from '../lw1/ts/harness.mjs';
const table = JSON.parse(readFileSync(AI + '/rb1/out/table_final.json', 'utf8'));
const out = { fns: {}, mods: {} };
const codeLines = (t) => t.split('\n').map(l => l.replace(/\/\/.*$/, '').trim()).filter(l => l && !/^(\/\*|\*)/.test(l)).length;
for (const row of table) {
  const file = path.join(AI, 'rb1/repos', row.lib, 'package', row.file).replaceAll('\\', '/'); const text = readFileSync(file, 'utf8');
  const mk = row.lib + '/' + row.file;
  const sf = ts.createSourceFile(file, text, ts.ScriptTarget.ES2022, true, ts.ScriptKind.JS);
  if (!out.mods[mk]) { const strs = new Set(), nums = new Set(); const v = (n) => { if (ts.isStringLiteral(n) || ts.isNoSubstitutionTemplateLiteral(n)) strs.add(n.text); else if (ts.isTemplateHead(n) || ts.isTemplateMiddle(n) || ts.isTemplateTail(n)) strs.add(n.text); else if (ts.isNumericLiteral(n)) nums.add(Number(n.text)); else if (ts.isRegularExpressionLiteral(n)) strs.add(n.text); ts.forEachChild(n, v); }; v(sf); out.mods[mk] = { strs: [...strs], nums: [...nums] }; }
  const fns = findFns(sf); const c = fns.filter(f => f.name === row.name || (row.name === 'module.exports' && /^(module\.exports|default)$/.test(f.name)));
  const node = (c.find(x => x.node.parameters.length === (row.types || []).length) || c[0])?.node;
  const body = node ? text.slice(node.getStart(sf), node.end) : '';
  out.fns[row.lib + '/' + row.file + '::' + row.name] = { lines: node ? codeLines(body) : 0, has_throw: /\bthrow\b/.test(body), mod: mk };
}
writeFileSync(AI + '/cp1/out/orig.json', JSON.stringify(out));
console.log(Object.keys(out.fns).length, 'functions');

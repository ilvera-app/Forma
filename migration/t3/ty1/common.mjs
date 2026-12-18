// ty1 common: enumerate the 181 frozen functions, with source node text.
import { readFileSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { ts, findFns, AI } from '../lw1/ts/harness.mjs';
export { ts, AI };
export const TY = path.dirname(fileURLToPath(import.meta.url));
export const table = JSON.parse(readFileSync(path.join(AI, 'rb1/out/table_final.json'), 'utf8'));
export function fileOf(row) { return path.join(AI, 'rb1/repos', row.lib, 'package', row.file).split(path.sep).join('/'); }
export function nodeOf(row) {
  const file = fileOf(row); const text = readFileSync(file, 'utf8');
  const sf = ts.createSourceFile(file, text, ts.ScriptTarget.ES2022, true, ts.ScriptKind.JS);
  const fns = findFns(sf);
  const cands = fns.filter(f => f.name === row.name || (row.name === 'module.exports' && /^(module\.exports|default)$/.test(f.name)));
  const node = (cands.find(c => c.node.parameters.length === (row.types || []).length) || cands[0]).node;
  return { file, text, sf, node };
}
export const keyOf = (row) => row.lib + '/' + row.name + (row.file.includes('signed') ? '@' + row.file : '');

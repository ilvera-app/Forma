// combo1/mkfactorial.ts: write configs for a FULL FACTORIAL over chosen parts (each 0/1) + a grid list file.
// usage: node mkfactorial.ts <gridName> <parts>     parts = letters from  D (draft sketch) R (review on) L (library) B (bottom-up) V (value score, placeholder 'ph') Q (questions + edge1)
//   e.g. node mkfactorial.ts lbr LBR  -> 8 configs f_lbr_L0B0R0 ... f_lbr_L1B1R1, grids/lbr.txt (one config name per line)
// Every config carries "flags" (0/1 per letter) so summ.ts can compute interactions. Base for all = base.json (questions fix2, cache on).
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
const H = 'C:/Users/ilver/Desktop/AI/toyworld/combo1/';
const [grid, parts] = process.argv.slice(2); const P = parts.split('');
const base = JSON.parse(readFileSync(H + 'configs/base.json', 'utf8'));
mkdirSync(H + 'grids', { recursive: true });
const names: string[] = [];
for (let m = 0; m < (1 << P.length); m++) {
  const fl: any = {}; P.forEach((l, i) => fl[l] = (m >> i) & 1);
  const c: any = { ...base, flags: fl };
  if (fl.D) c.draft = 'sketch';
  if (fl.R) c.review = { rounds: fl.D ? 30 : 3, fix: 3 }; else c.review = { rounds: 0, fix: 3 };
  if (fl.L) c.library = { on: true, n: 120 };
  if (fl.B) c.bottomup = true;
  if (fl.V) c.value = 'ph';
  if (fl.Q) c.questions = 'fix2+edge';
  const name = `f_${grid}_` + P.map(l => l + fl[l]).join(''); c.name = name; names.push(name);
  writeFileSync(H + 'configs/' + name + '.json', JSON.stringify(c));
}
writeFileSync(H + 'grids/' + grid + '.txt', names.join('\n') + '\n'); console.log(names.join('\n'));

// sq1/peek.mjs <lib> <seed>: print one generated sequence and its JS outputs (to look at examples by eye)
import { libMeta, pools, rng, buildSeq, runJs } from './lib.mjs';
const lib = process.argv[2]; const meta = libMeta(lib); const keys = meta.fns.filter(f => f.pub).map(f => f.key); const P = pools(meta, keys, lib === 'leb128');
const R = rng(+(process.argv[3] || 7));
const steps = buildSeq(R, meta, P, keys.filter(k => P[k].all.length), { maxLen: 6 }); const J = runJs(meta, steps);
steps.forEach((s, i) => console.log(i, s.fn.split('::')[1], JSON.stringify(s.args).slice(0, 160), '=>', JSON.stringify(J.res[i] && J.res[i].out).slice(0, 140)));

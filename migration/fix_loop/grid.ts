// combo1/grid.ts: run a LIST of configs on the benchmark with N processes (job = one config x one bench; a job queue, N at a time).
// usage: node grid.ts <grid name | grid file (one config name per line) | name1,name2,..> <nprocs> [benches=b1,b2,b3,b4] [perSet=40] [tag=""]
// Results land in results/<config><tag>_<bench>_0.jsonl; jobs whose result file already exists are skipped (so a stopped grid can be resumed).
// Then:  node summ.ts <grid> [tag]
import { spawn } from 'node:child_process';
import { readFileSync, existsSync } from 'node:fs';
const H = 'C:/Users/ilver/Desktop/AI/toyworld/combo1/';
const [g, np = '1', bs = 'b1,b2,b3,b4', per = '40', tag = ''] = process.argv.slice(2);
const rl = (f: string) => readFileSync(f, 'utf8').split('\n').map(s => s.trim()).filter(Boolean);
const cfgs = existsSync(g) ? rl(g) : existsSync(H + 'grids/' + g + '.txt') ? rl(H + 'grids/' + g + '.txt') : g.split(',');
const jobs: string[][] = []; for (const b of bs.split(',')) for (const c of cfgs) if (!existsSync(`${H}results/${c}${tag}_${b}_0.jsonl`)) jobs.push([c, b]);
console.log(`${jobs.length} jobs, ${np} at a time`);
let next = 0, running = 0;
const go = () => {
  while (running < Number(np) && next < jobs.length) {
    const [c, b] = jobs[next++]; running++; const t0 = Date.now();
    const p = spawn('node', [H + 'run.ts', c, b, '0', '1', per, tag], { cwd: H, env: { ...process.env, NODE_PATH: process.env.NODE_PATH ?? 'C:/Users/ilver/Desktop/AI/tsmeasure/tools/node_modules' }, stdio: ['ignore', 'ignore', 'ignore'] });
    p.on('exit', code => { running--; console.log(`done ${c} ${b} exit ${code} ${((Date.now() - t0) / 1000).toFixed(0)}s (${next}/${jobs.length} started)`); go(); });
  }
};
go();

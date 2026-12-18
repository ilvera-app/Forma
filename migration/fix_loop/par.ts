// speed1/par.ts: run configs on the benchmark with N processes (job = config x bench x shard), then merge + print.
// usage: node par.ts <cfg1,cfg2,..> <benches e.g. b1,b2,b3,b4> <procs> [perSet=40] [tag=""] [nshards=procs]
//   shards are fixed by nshards (default = procs); the same nshards gives the same programs per shard. Merged files: results/<cfg><tag>_<bench>_all.jsonl
//   env QUICK=1 = quick-signal subset (10 fixed programs per bucket: every 4th of the 40), MS / BUDGET as in run.ts.
import { spawn } from 'node:child_process';
import { readFileSync, existsSync, writeFileSync } from 'node:fs';
const H = 'C:/Users/ilver/Desktop/AI/fix_loop/';
const [cs, bs, np = '4', per = '40', tag = '', ns0] = process.argv.slice(2);
const NS = Number(ns0 ?? np), cfgs = cs.split(','), benches = bs.split(',');
const jobs: [string, string, number][] = []; for (const b of benches) for (let s = 0; s < NS; s++) for (const c of cfgs) jobs.push([c, b, s]);
let next = 0, running = 0; const t0 = Date.now();
const fin = () => {
  const BN: any = { b1: '3-11', b2: '12-25', b3: '26-40', b4: '41-60' };
  for (const c of cfgs) {
    const parts: string[] = []; let tot = { checks: 0, ms: 0, cpu: 0, wrong: 0 };
    for (const b of benches) {
      let rows: any[] = []; for (let s = 0; s < NS; s++) { const f = `${H}results/${c}${tag}_${b}_${s}.jsonl`; if (existsSync(f)) rows.push(...readFileSync(f, 'utf8').split('\n').filter(l => l.trim()).map(l => JSON.parse(l))); }
      rows.sort((a, b2) => a.i - b2.i); writeFileSync(`${H}results/${c}${tag}_${b}_all.jsonl`, rows.map(r => JSON.stringify(r)).join('\n') + '\n');
      const built = rows.filter(r => r.built).length, wrong = rows.filter(r => r.built && !r.right).length;
      parts.push(`${BN[b]}: ${built}/${rows.length}`); tot.wrong += wrong; for (const r of rows) { tot.checks += r.checks; tot.ms += r.ms; tot.cpu += r.cpuMs ?? 0; }
    }
    console.log(`${c} | built ${parts.join('  ')} | WRONG ${tot.wrong} | checks ${tot.checks} | cpu-s ${(tot.cpu / 1000).toFixed(0)} | checks/cpu-s ${(tot.checks / Math.max(1, tot.cpu / 1000)).toFixed(1)} | wall ${((Date.now() - t0) / 1000).toFixed(0)}s`);
  }
};
const go = () => {
  while (running < Number(np) && next < jobs.length) {
    const [c, b, s] = jobs[next++]; running++;
    const p = spawn('node', [H + 'run.ts', c, b, String(s), String(NS), per, tag], { cwd: H, env: { ...process.env, NODE_PATH: process.env.NODE_PATH ?? 'C:/Users/ilver/Desktop/AI/tsmeasure/tools/node_modules' }, stdio: ['ignore', 'ignore', 'ignore'] });
    p.on('exit', () => { running--; if (next >= jobs.length && running === 0) fin(); else go(); });
  }
};
go();

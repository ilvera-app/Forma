// combo1/mkbench.ts: fixed benchmark lists, 40 programs per bucket. Programs are COPIED into bench/*.json (so later edits elsewhere cannot change the benchmark).
//  b1 3-11  = fresh programs (seed 31001, diffuse1/fresh/f_s), every n-th of 76
//  b2 12-25 = fresh programs (seed 31002, f_m), 40 of 44
//  b3 26-40 = data1 TEST programs (seeds 9000+), the same fixed 40 as scale1 (every 16.325-th of 653)
//  b4 41-60 = fresh programs (seeds 31003/31004, f_h + f_h2), 40 of 74
// usage: node mkbench.ts
import { readFileSync, writeFileSync, readdirSync } from 'node:fs';
const D = 'C:/Users/ilver/Desktop/AI/toyworld/';
const rd = (f: string) => readFileSync(f, 'utf8').split('\n').filter(l => l.trim()).map(l => JSON.parse(l));
const pick = <T>(a: T[], n: number): T[] => a.length <= n ? a : Array.from({ length: n }, (_, i) => a[Math.floor(i * a.length / n)]);
const slim = (p: any, tag: string, i: number) => ({ name: tag + '_' + p.id, size: p.size, params: p.params, ret: p.ret, body: p.body, seed: 800000 + i * 13 });
const F = D + 'diffuse1/fresh/';
const b1 = pick(rd(F + 'f_s.prog.jsonl'), 40).map((p, i) => slim(p, 'b1', i));
const b2 = pick(rd(F + 'f_m.prog.jsonl'), 40).map((p, i) => slim(p, 'b2', i));
const b4 = pick([...rd(F + 'f_h.prog.jsonl'), ...rd(F + 'f_h2.prog.jsonl')], 40).map((p, i) => slim(p, 'b4', i));
const td = D + 'data1/out_final/'; const all: any[] = [];
for (const f of readdirSync(td).filter(f => /^test_\d+\.prog\.jsonl$/.test(f)).sort((a, b) => Number(a.match(/\d+/)![0]) - Number(b.match(/\d+/)![0]))) all.push(...rd(td + f));
const b3 = pick(all, 40).map((p, i) => slim(p, 'b3', i));
for (const [n, b] of [['b1', b1], ['b2', b2], ['b3', b3], ['b4', b4]] as [string, any[]][]) {
  writeFileSync(`bench/${n}.json`, JSON.stringify(b)); console.log(n, b.length, 'sizes', Math.min(...b.map(x => x.size)), '-', Math.max(...b.map(x => x.size)));
}

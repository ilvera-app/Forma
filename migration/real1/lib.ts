// real1/lib.ts: shared helpers. Black box original, lifted object -> core E, printers (Python, JS), inliner, hex codec.
import { createRequire } from 'node:module';
import { readFileSync } from 'node:fs';
import { litOf, toJ } from './tw/core1/core.ts';
import type { E, V, Prog } from './tw/core1/core.ts';

const req = createRequire(import.meta.url);
const ts = req('typescript');
export const HERE = import.meta.dirname;

export type Row = { id: number; repo: string; file: string; name: string; src: string; sig: string[]; ret: string; obj: any | null; size?: number; cant?: string };
export function loadRows(): Row[] {
  const raw = JSON.parse(readFileSync(HERE + '/lifted.json', 'utf8'), (k, v) => (v && typeof v === 'object' && '$num' in v) ? Number(v.$num) : v);
  // ids = position among the rows WITH an object (same as slice/print.js), the 5 without an object get ids 1000+
  let n = 0, m = 1000;
  return raw.map((r: any) => ({ ...r, id: r.obj ? n++ : m++ }));
}

// ---- the black box: the original TypeScript, run in node (never opened by READ / REBUILD) ----
export function original(src0: string): (...a: any[]) => any {
  const src = src0.replace(/^\s*export\s+(default\s+)?/, '');
  const wrap = [src, 'function ' + src, '({ ' + src + ' }).' + (src.match(/^\s*([A-Za-z_$][\w$]*)\s*\(/) || [, 'x'])[1]];
  for (const w of wrap) {
    try {
      const js = ts.transpileModule('const __f = ' + w + ';', { compilerOptions: { target: ts.ScriptTarget.ES2022 } }).outputText;
      const f = new Function(js.replace(/^"use strict";/, '') + '; return __f;')();
      if (typeof f === 'function') return f;
    } catch { /* next wrapper */ }
  }
  throw new Error('cannot run original: ' + src.slice(0, 60));
}

// ---- lifted object (slice format) -> core1 expression (only used by the JUDGE side: prover + structure comparison) ----
export function liftedToCore(t: any, names: string[]): E {
  const g = (x: any) => liftedToCore(x, names);
  switch (t.k) {
    case 'param': return ['var', names[t.i]];
    case 'num': return litOf(t.v);
    case 'bool': return ['lit', t.v];
    case 'neg': return ['neg', g(t.a)];
    case 'not': return ['not', g(t.a)];
    case 'bin': return [{ '+': 'add', '-': 'sub', '*': 'mul', '/': 'div', '%': 'mod' }[t.o as string], g(t.a), g(t.b)];
    case 'cmp': {
      const a = g(t.a), b = g(t.b);
      switch (t.o) { case '===': return ['eq', a, b]; case '!==': return ['not', ['eq', a, b]]; case '<': return ['lt', a, b]; case '<=': return ['le', a, b]; case '>': return ['lt', b, a]; case '>=': return ['le', b, a]; }
      throw new Error('cmp ' + t.o);
    }
    case 'ite': return ['if', g(t.c), g(t.a), g(t.b)];
  }
  throw new Error('kind ' + t.k);
}

// ---- inline calls with capture-free renaming (callee params get fresh names) ----
export type Fns = Map<number, { params: [string, any][]; body: E }>;
let fresh = 0;
export function inline(fns: Fns, e: E): E {
  if (!Array.isArray(e)) return e;
  if (e[0] === 'lit' || e[0] === 'var') return e;
  if (e[0] === 'call') {
    const f = fns.get(e[1] as number)!; const args = e.slice(2).map((a: E) => inline(fns, a));
    const ren = new Map<string, string>(); f.params.forEach(([n]) => ren.set(n, '_c' + (fresh++) + n));
    const body = renameVars(inline(fns, f.body), ren);
    let out = body; for (let k = f.params.length - 1; k >= 0; k--) out = ['let', ren.get(f.params[k][0])!, args[k], out];
    // args were built in the caller scope; the fresh names cannot clash with them
    return out;
  }
  return e.map((x: any) => Array.isArray(x) ? inline(fns, x) : x);
}
function renameVars(e: E, ren: Map<string, string>): E {
  if (!Array.isArray(e)) return e;
  if (e[0] === 'lit') return e;
  if (e[0] === 'var') return ren.has(e[1]) ? ['var', ren.get(e[1])] : e;
  return e.map((x: any) => Array.isArray(x) ? renameVars(x, ren) : x);
}

// ---- hex codec for numbers (IEEE bits) ----
const dv = new DataView(new ArrayBuffer(8));
export const bits = (v: number): string => { dv.setFloat64(0, v); return dv.getBigUint64(0).toString(16).padStart(16, '0'); };
export const fromBits = (h: string): number => { dv.setBigUint64(0, BigInt('0x' + h)); return dv.getFloat64(0); };
export const fmtOut = (v: any, isBool: boolean): string => isBool ? (v ? 't' : 'f') : (typeof v !== 'number' ? 'BAD:' + typeof v : Number.isNaN(v) ? 'NaN' : bits(v));

// ---- printers: core E (numbers + booleans + calls) -> Python / JavaScript ----
const dbl = (v: number) => (Number.isInteger(v) && Math.abs(v) < 1e21) ? v.toFixed(1) : String(v);
const litPy = (v: number) => Number.isNaN(v) ? 'float("nan")' : v === Infinity ? 'float("inf")' : v === -Infinity ? 'float("-inf")' : Object.is(v, -0) ? '-0.0' : dbl(v);
const repr = (v: number) => { const s = v.toPrecision(17); return Number(String(v)) === v ? String(v) : s; };
const litJs = (v: number) => Number.isNaN(v) ? 'NaN' : v === Infinity ? 'Infinity' : v === -Infinity ? '-Infinity' : Object.is(v, -0) ? '-0' : '(' + repr(v) + ')';
export class PrintCant extends Error {}
export function printExpr(e: E, L: 'py' | 'js'): string {
  const P = (x: E) => printExpr(x, L);
  switch (e[0]) {
    case 'var': return String(e[1]);
    case 'lit': { const v = e[1]; const val = (v && typeof v === 'object' && '$num' in v) ? Number(v.$num) : (v && typeof v === 'object' && 'num' in v) ? v.num : v;
      if (typeof val === 'boolean') return L === 'py' ? (val ? 'True' : 'False') : String(val);
      if (typeof val === 'number') return L === 'py' ? litPy(val) : litJs(val);
      throw new PrintCant('literal of kind ' + typeof val); }
    case 'add': return `(${P(e[1])} + ${P(e[2])})`;
    case 'sub': return `(${P(e[1])} - ${P(e[2])})`;
    case 'mul': return `(${P(e[1])} * ${P(e[2])})`;
    case 'div': return L === 'py' ? `jsdiv(${P(e[1])}, ${P(e[2])})` : `(${P(e[1])} / ${P(e[2])})`;
    case 'mod': return L === 'py' ? `jsmod(${P(e[1])}, ${P(e[2])})` : `(${P(e[1])} % ${P(e[2])})`;
    case 'neg': return `(-${P(e[1])})`;
    case 'floor': return L === 'py' ? `jsfloor(${P(e[1])})` : `Math.floor(${P(e[1])})`;
    case 'lt': return `(${P(e[1])} < ${P(e[2])})`;
    case 'le': return `(${P(e[1])} <= ${P(e[2])})`;
    case 'eq': return `(${P(e[1])} ${L === 'py' ? '==' : '==='} ${P(e[2])})`;
    case 'not': return L === 'py' ? `(not ${P(e[1])})` : `(!${P(e[1])})`;
    case 'and': return L === 'py' ? `(${P(e[2])} if ${P(e[1])} else False)` : `(${P(e[1])} ? ${P(e[2])} : false)`;
    case 'or': return L === 'py' ? `(True if ${P(e[1])} else ${P(e[2])})` : `(${P(e[1])} ? true : ${P(e[2])})`;
    case 'if': return L === 'py' ? `(${P(e[2])} if ${P(e[1])} else ${P(e[3])})` : `(${P(e[1])} ? ${P(e[2])} : ${P(e[3])})`;
    case 'call': return `f${e[1]}(${e.slice(2).map(P).join(', ')})`;
  }
  throw new PrintCant('idea ' + e[0] + ' has no printer');
}
export const PY_HEAD = `import math, sys, struct
def jsdiv(a, b):
    try:
        return a / b
    except ZeroDivisionError:
        if a == 0 or a != a: return float("nan")
        return math.copysign(float("inf"), a) * math.copysign(1.0, b)
def jsmod(a, b):
    if b == 0 or a != a or b != b or math.isinf(a): return float("nan")
    if math.isinf(b): return a
    return math.fmod(a, b)
def jsfloor(x):
    if x != x or math.isinf(x) or x == 0: return x
    return float(math.floor(x))
`;
export type { E, V, Prog };
export { toJ };

// show a core expression that may contain calls ['call', id, args...]
export function showE(e: any): string {
  if (!Array.isArray(e)) return String(e);
  if (e[0] === 'lit') { const v = e[1]; return (v && typeof v === 'object' && '$num' in v) ? String(v.$num) : JSON.stringify(v); }
  if (e[0] === 'var') return String(e[1]);
  if (e[0] === 'call') return 'f' + e[1] + '(' + e.slice(2).map(showE).join(', ') + ')';
  if (e[0] === 'let') return `(let ${e[1]} = ${showE(e[2])} in ${showE(e[3])})`;
  return e[0] + '(' + e.slice(1).map(showE).join(', ') + ')';
}

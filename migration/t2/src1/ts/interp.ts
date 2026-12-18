// src1/ts/interp.ts: the CONCEPT EVALUATOR for the lifted graph. Runs concepts on host values; runtime primitives (string/array/regex/Math methods) are black boxes.
// It is used to CHECK the lift against the real code (it is never trusted).
import { Cant } from './lift.ts';
type Env = { v: Record<string, any>; up: Env | null };
class Ret { v: any; constructor(v: any) { this.v = v; } }
class Brk { label: string | null; constructor(l: string | null) { this.label = l; } }
class Cnt { label: string | null; constructor(l: string | null) { this.label = l; } }
const G: any = globalThis;
function gpath(n: string): any { return n.split('.').reduce((o, k) => o[k], G); }
export class Interp {
  menv: Record<string, any> = {}; P: ((k: string, v: any) => void) | null = null; steps = 0; LIMIT = 30_000_000;
  fns: Record<string, any>; items: any[]; deps: Record<string, any>;
  strict = false; initErrors: string[] = [];
  constructor(fns: Record<string, any>, items: any[], deps: Record<string, any>, strict = false) {
    this.fns = fns; this.items = items; this.deps = deps;
    for (const [n, f] of Object.entries(fns)) this.menv[n] = this.mkFn(f, null);
    for (const [n, d] of Object.entries(deps)) this.menv[n] = d;
    this.strict = strict;
    for (const it of items) {
      if (it.open) { if (it.name) this.menv[it.name] = undefined; continue; }
      try { if (it.kind === 'stmt') this.stmt(it.s, { v: {}, up: null }); else this.menv[it.name] = this.expr(it.e, { v: {}, up: null }); } catch (e: any) { if (it.name) this.menv[it.name] = undefined; this.initErrors.push((it.name ?? 'stmt') + ': ' + String(e?.message ?? e)); }
    }
  }
  mkFn(f: any, env: Env | null): any {
    const self = this;
    return function (...args: any[]) {
      const e: Env = { v: {}, up: env };
      f.params.forEach((p: any, i: number) => { e.v[p.n] = p.rest ? args.slice(i) : args[i]; });
      const r = self.block(f.body, e);
      return r instanceof Ret ? r.v : undefined;
    };
  }
  env(e: Env, up: number) { while (up-- > 0) e = e.up!; return e; }
  block(stmts: any[], e: Env): any { for (const s of stmts) { const r = this.stmt(s, e); if (r !== undefined) return r; } return undefined; }
  probe(k: string | null | undefined, v: any, pre: string) { if (this.P && k) this.P(pre + k, v); return v; }
  stmt(s: any, e: Env): any {
    if (++this.steps > this.LIMIT) throw new Error('step limit');
    switch (s.t) {
      case 'expr': this.expr(s.e, e); return undefined;
      case 'let': e.v[s.n] = this.expr(s.init, e); return undefined;
      case 'ret': return new Ret(s.e ? this.expr(s.e, e) : undefined);
      case 'block': { const r = this.block(s.body, e); if (r instanceof Brk && s.label && r.label === s.label) return undefined; return r; }
      case 'if': { const c = this.probe(s.cid, this.expr(s.c, e), 'c'); if (c) return this.stmt(s.a, e); else if (s.b) return this.stmt(s.b, e); return undefined; }
      case 'throw': throw this.expr(s.e, e);
      case 'break': return new Brk(s.label); case 'continue': return new Cnt(s.label);
      case 'loop': return this.loop(s, e);
      case 'try': {
        let res: any;
        try { res = this.stmt(s.b, e); }
        catch (x: any) {
          if (x instanceof Error && /step limit/.test(x.message)) throw x;
          if (s.c) { try { if (s.cv) e.v[s.cv] = x; res = this.stmt(s.c, e); } catch (y) { if (s.f) { const fr = this.stmt(s.f, e); if (fr !== undefined) return fr; } throw y; } } else { if (s.f) { const fr = this.stmt(s.f, e); if (fr !== undefined) return fr; } throw x; }
        }
        if (s.f) { const fr = this.stmt(s.f, e); if (fr !== undefined) return fr; }
        return res;
      }
      case 'switch': {
        const d = this.expr(s.d, e); let hit = -1;
        for (let i = 0; i < s.cases.length; i++) { const c = s.cases[i]; if (c.test) { const m = d === this.expr(c.test, e); if (m) { hit = i; break; } } }
        if (hit < 0) hit = s.cases.findIndex((c: any) => !c.test);
        if (hit < 0) return undefined;
        for (let i = hit; i < s.cases.length; i++) { const r = this.block(s.cases[i].body, e); if (r !== undefined) { if (r instanceof Brk && r.label === null) return undefined; return r; } }
        return undefined;
      }
    }
    throw new Cant('interp stmt ' + s.t);
  }
  loop(s: any, e: Env): any {
    const body = (): any => {
      this.probe(s.id, 1, 'L');
      const r = this.stmt(s.body, e);
      if (r instanceof Brk) { if (r.label === null || r.label === s.label) return 'break'; return r; }
      if (r instanceof Cnt) { if (r.label === null || r.label === s.label) return undefined; return r; }
      return r;
    };
    const out = (r: any) => r;
    if (s.kind === 'while') { while (this.probe(s.cid, this.expr(s.test, e), 'c')) { const r = body(); if (r === 'break') break; if (r !== undefined) return r; } return undefined; }
    if (s.kind === 'do') { do { const r = body(); if (r === 'break') break; if (r !== undefined) return r; } while (this.probe(s.cid, this.expr(s.test, e), 'c')); return undefined; }
    if (s.kind === 'for') {
      if (s.init) this.stmt(s.init, e);
      while (s.test ? this.probe(s.cid, this.expr(s.test, e), 'c') : true) { const r = body(); if (r === 'break') break; if (r !== undefined) return r; if (s.update) this.expr(s.update, e); }
      return undefined;
    }
    const it = this.expr(s.it, e);
    const run = (x: any): any => { this.assign(s.target, x, e); for (const p of s.pre) this.stmt(p, e); return body(); };
    if (s.kind === 'of') { for (const x of it) { const r = run(x); if (r === 'break') break; if (r !== undefined) return r; } return undefined; }
    for (const x in it) { const r = run(x); if (r === 'break') break; if (r !== undefined) return r; }
    return undefined;
  }
  binop(op: string, a: any, b: any): any {
    switch (op) {
      case '+': return a + b; case '-': return a - b; case '*': return a * b; case '/': return a / b; case '%': return a % b; case '**': return a ** b;
      case '==': return a == b; case '!=': return a != b; case '===': return a === b; case '!==': return a !== b;
      case '<': return a < b; case '>': return a > b; case '<=': return a <= b; case '>=': return a >= b;
      case '&': return a & b; case '|': return a | b; case '^': return a ^ b; case '<<': return a << b; case '>>': return a >> b; case '>>>': return a >>> b;
      case 'in': return a in b; case 'instanceof': return a instanceof b;
    }
    throw new Cant('binop ' + op);
  }
  setp(o: any, k: any, v: any) { if (!this.strict && (o === null || o === undefined ? false : typeof o !== 'object' && typeof o !== 'function')) return; o[k] = v; }
  assign(t: any, v: any, e: Env) {
    if (t.t === 'var') this.env(e, t.up).v[t.n] = v;
    else if (t.t === 'mod') this.menv[t.n] = v;
    else if (t.t === 'mem') { const o = this.expr(t.o, e); const k = this.expr(t.k, e); this.setp(o, k, v); }
    else throw new Cant('assign target');
  }
  args(a: any[], e: Env): any[] { const r: any[] = []; for (const x of a) { if (x.t === 'spread') r.push(...this.expr(x.a, e)); else r.push(this.expr(x, e)); } return r; }
  expr(x: any, e: Env): any {
    if (++this.steps > this.LIMIT) throw new Error('step limit');
    switch (x.t) {
      case 'num': case 'str': case 'bool': return x.v;
      case 'null': return null; case 'undef': return undefined;
      case 're': return new RegExp(x.src, x.flags);
      case 'var': return this.env(e, x.up).v[x.n];
      case 'mod': return this.menv[x.n];
      case 'glob': return G[x.n];
      case 'tpl': { let r = x.parts[0]; x.es.forEach((q: any, i: number) => { r += String(this.expr(q, e)) + x.parts[i + 1]; }); return r; }
      case 'un': { const a = this.expr(x.a, e); switch (x.op) { case '!': return !a; case '-': return -a; case '+': return +a; case '~': return ~a; case 'typeof': return typeof a; case 'void': return undefined; } break; }
      case 'bin': return this.binop(x.op, this.expr(x.a, e), this.expr(x.b, e));
      case 'and': { const a = this.probe(x.cid, this.expr(x.a, e), 'c'); return a ? this.expr(x.b, e) : a; }
      case 'or': { const a = this.probe(x.cid, this.expr(x.a, e), 'c'); return a ? a : this.expr(x.b, e); }
      case 'nullish': { const a = this.probe(x.cid, this.expr(x.a, e), 'c'); return a !== null && a !== undefined ? a : this.expr(x.b, e); }
      case 'cond': return this.probe(x.cid, this.expr(x.c, e), 'c') ? this.expr(x.a, e) : this.expr(x.b, e);
      case 'seq': { let r; for (const q of x.es) r = this.expr(q, e); return r; }
      case 'asg': {
        const t = x.target; let o: any, k: any;
        if (t.t === 'mem') { o = this.expr(t.o, e); k = this.expr(t.k, e); }
        let v: any;
        if (x.op) {
          const old = t.t === 'mem' ? o[k] : this.expr(t, e);
          if (x.op === '&&') { if (!old) return old; v = this.expr(x.v, e); }
          else if (x.op === '||') { if (old) return old; v = this.expr(x.v, e); }
          else if (x.op === '??') { if (old !== null && old !== undefined) return old; v = this.expr(x.v, e); }
          else v = this.binop(x.op, old, this.expr(x.v, e));
        } else v = this.expr(x.v, e);
        if (t.t === 'mem') this.setp(o, k, v); else this.assign(t, v, e);
        return v;
      }
      case 'upd': { const t = x.target; const old = Number(this.expr(t, e)); const nv = x.op === '+' ? old + 1 : old - 1; this.assign(t, nv, e); return x.prefix ? nv : old; }
      case 'del': { const o = this.expr(x.o, e); const k = this.expr(x.k, e); return delete o[k]; }
      case 'mem': { const o = this.expr(x.o, e); if (x.opt && (o === null || o === undefined)) return undefined; return o[this.expr(x.k, e)]; }
      case 'arr': return this.args(x.els, e);
      case 'obj': { const o: any = {}; for (const p of x.props) { if (p.spread) Object.assign(o, this.expr(p.spread, e)); else o[this.expr(p.k, e)] = this.expr(p.v, e); } return o; }
      case 'fn': return this.mkFn(x, e);
      case 'callfn': { const f = this.menv[x.n]; if (typeof f !== 'function') throw new Cant('callfn target ' + x.n); return this.probe(x.rid, f(...this.args(x.args, e)), 'r'); }
      case 'calldep': { const parts = x.n.split('.'); let o = this.menv[parts[0]]; let thisv: any = undefined; for (const p of parts.slice(1)) { thisv = o; o = o[p]; } return o.apply(thisv, this.args(x.args, e)); }
      case 'gcall': { const parts = x.n.split('.'); const f = gpath(x.n); const thisv = parts.length > 1 ? gpath(parts.slice(0, -1).join('.')) : undefined; return f.apply(thisv, this.args(x.args, e)); }
      case 'mcall': { const o = this.expr(x.o, e); const m = x.m !== undefined ? x.m : this.expr(x.mk, e); if (x.opt && (o === null || o === undefined)) return undefined; return o[m](...this.args(x.args, e)); }
      case 'callv': { const f = this.expr(x.f, e); return f(...this.args(x.args, e)); }
      case 'new': return new (G[x.n])(...this.args(x.args, e));
      case 'newv': return new (this.expr(x.f, e))(...this.args(x.args, e));
      case 'spread': throw new Cant('spread outside list');
    }
    throw new Cant('interp expr ' + x.t);
  }
}

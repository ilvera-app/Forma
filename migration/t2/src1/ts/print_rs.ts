// src1/ts/print_rs.ts: PRINT the lifted concept graph into one Rust crate per library (syntax last).
// Every concept becomes Rust code over the jsrt runtime primitives; a concept the printer cannot print is reported as PrintCant(reason).
import { readFileSync, writeFileSync, mkdirSync, existsSync } from 'node:fs';
import { LIBS } from './real.ts';
export class PrintCant extends Error { why: string; constructor(why: string) { super(why); this.why = why; } }
const KW = new Set(['as', 'break', 'const', 'continue', 'crate', 'else', 'enum', 'extern', 'false', 'fn', 'for', 'if', 'impl', 'in', 'let', 'loop', 'match', 'mod', 'move', 'mut', 'pub', 'ref', 'return', 'self', 'Self', 'static', 'struct', 'super', 'trait', 'true', 'type', 'unsafe', 'use', 'where', 'while', 'async', 'await', 'dyn', 'abstract', 'become', 'box', 'do', 'final', 'macro', 'override', 'priv', 'typeof', 'unsized', 'virtual', 'yield', 'try', 'gen', 'union', 'init', 'arg', 'func', 'cell', 'lit', 'num', 'obj', 'get', 'set']);
export const snake = (n: string) => {
  let m = n.replace(/([a-z0-9])([A-Z])/g, '$1_$2').replace(/[^A-Za-z0-9_]/g, '_').toLowerCase().replace(/^_+/, '').replace(/_+/g, '_').replace(/^_|_$/g, '');
  if (m === '') m = 'item'; if (/^[0-9]/.test(m)) m = 'n_' + m; if (KW.has(m)) m += '_fn'; return m;
};
const san = (n: string) => n.replace(/[^A-Za-z0-9_]/g, '_');
function numLit(v: number): string {
  if (Number.isNaN(v)) return 'f64::NAN'; if (v === Infinity) return 'f64::INFINITY'; if (v === -Infinity) return 'f64::NEG_INFINITY'; if (Object.is(v, -0)) return '-0.0_f64';
  let s = String(v).replace('e+', 'e'); if (/^-?\d+$/.test(s)) s += '.0'; return s.startsWith('-') ? '(' + s + ')' : s;
}
function strLit(v: string): string {
  let lone = false; for (let i = 0; i < v.length; i++) { const c = v.charCodeAt(i); if (c >= 0xd800 && c < 0xdc00) { const d = v.charCodeAt(i + 1); if (d >= 0xdc00 && d < 0xe000) { i++; continue; } lone = true; } else if (c >= 0xdc00 && c < 0xe000) lone = true; }
  if (lone) return 'lit16(&[' + Array.from({ length: v.length }, (_, i) => '0x' + v.charCodeAt(i).toString(16)).join(', ') + '])';
  return 'lit("' + rustEsc(v) + '")';
}
function rustEsc(v: string): string { let o = ''; for (const ch of v) { const c = ch.codePointAt(0)!; if (ch === '"') o += '\\"'; else if (ch === '\\') o += '\\\\'; else if (c >= 32 && c < 127) o += ch; else o += '\\u{' + c.toString(16) + '}'; } return o; }
const BINF: Record<string, string> = { '+': 'add', '-': 'sub', '*': 'mul', '/': 'div', '%': 'rem', '**': 'pow', '==': 'leq', '!=': 'lne', '<': 'lt', '>': 'gt', '<=': 'le', '>=': 'ge', '&': 'bitand', '|': 'bitor', '^': 'bitxor', '<<': 'shl', '>>': 'shr', '>>>': 'ushr', 'in': 'in_', 'instanceof': 'instanceof' };
type R2 = { code: string; diverges: boolean; tail?: string };
type Frame = { fid: number; boxed: Set<string>; captures: Set<string>; idx: number };
type LabelEnt = { js: string | null; L: string; B: string; kind: 'loop' | 'switch' | 'block'; usedL: boolean; usedB: boolean };
function soleCallQ(v: string): boolean {
  if (!v.endsWith(')?')) return false;
  const m = /^[A-Za-z_][A-Za-z_0-9:]*\(/.exec(v); if (!m) return false;
  let depth = 0; let i = m[0].length - 1;
  for (; i < v.length; i++) {
    const c = v[i];
    if (c === '"') { i++; while (i < v.length && v[i] !== '"') { if (v[i] === '\\') i++; i++; } continue; }
    if (c === '(') depth++; else if (c === ')') { depth--; if (depth === 0) break; }
  }
  return i === v.length - 2;
}
export class Printer {
  tries: { labelBase: number; usedRet: boolean; brk: Map<number, { ent: LabelEnt; cont: boolean }> }[] = []; stack: Frame[] = []; tmp = 0; labels: LabelEnt[] = []; lc = 0; strict: boolean; fnNames: Record<string, string>; constNames: Record<string, string>; nullProtoCtors: Set<string>; uses = new Set<string>();
  constructor(strict: boolean, fnNames: Record<string, string>, constNames: Record<string, string>, nullProtoCtors: Set<string>) { this.strict = strict; this.fnNames = fnNames; this.constNames = constNames; this.nullProtoCtors = nullProtoCtors; }
  vname(n: string, fid: number) {
    const norm = san(n).replace(/([a-z0-9])([A-Z])/g, '$1_$2').toLowerCase().replace(/^_+/, '').replace(/_+/g, '_').replace(/_$/, 'u');
    let h = 0; for (const ch of n) h = (h * 31 + ch.charCodeAt(0)) >>> 0;
    const plain = /^[a-z][a-z0-9]*(_[a-z0-9]+)*$/.test(n) && norm === n;
    return 'v_' + norm + (plain ? '' : '_' + h.toString(36)) + '_' + fid;
  }
  t() { return 't' + (this.tmp++); }
  ref(x: any): { name: string; boxed: boolean } {
    const owner = this.stack[this.stack.length - 1 - x.up]; if (!owner) throw new PrintCant('variable owner not found: ' + x.n);
    for (let i = owner.idx + 1; i < this.stack.length; i++) this.stack[i].captures.add(this.vname(x.n, owner.fid));
    return { name: this.vname(x.n, owner.fid), boxed: owner.boxed.has(x.n) };
  }
  readVar(x: any) { const r = this.ref(x); return r.boxed ? `cget(&${r.name})` : `${r.name}.clone()`; }
  writeVar(x: any, val: string): string { const r = this.ref(x); if (r.boxed) { const t = this.t(); return `{ let ${t} = ${val}; *${r.name}.borrow_mut() = ${t}; }`; } return `${r.name} = ${val};`; }
  args(xs: any[]): string {
    if (!xs.some(a => a.t === 'spread')) return '&[' + xs.map(a => this.E(a)).join(', ') + ']';
    return '&' + this.vecExpr(xs);
  }
  vecExpr(xs: any[]): string {
    const v = 'sp' + (this.tmp++);
    return `{ let mut ${v}: Vec<Value> = Vec::new(); ${xs.map(a => a.t === 'spread' ? `spread_into(&mut ${v}, &${this.E(a.a)})?;` : `${v}.push(${this.E(a)});`).join(' ')} ${v} }`;
  }
  E(x: any): string {
    switch (x.t) {
      case 'num': return `Value::Num(${numLit(x.v)})`;
      case 'str': return strLit(x.v);
      case 'bool': return `Value::Bool(${x.v})`;
      case 'null': return 'Value::Null'; case 'undef': return 'Value::Undef';
      case 're': return `regex_lit(&[${Array.from({ length: x.src.length }, (_, i) => x.src.charCodeAt(i)).join(', ')}], "${x.flags}")`;
      case 'var': return this.readVar(x);
      case 'mod': {
        if (x.kind === 'fn') { const f = this.fnNames[x.n]; if (!f) throw new PrintCant('function value ' + x.n + ' has no Rust function'); return `func(${f})`; }
        if (x.kind === 'const') { const c = this.constNames[x.n]; if (!c) throw new PrintCant('module constant ' + x.n + ' not printed'); return `${c}.with(|c| c.borrow().clone())`; }
        throw new PrintCant('dependency value ' + x.n);
      }
      case 'glob': if (x.n === 'Infinity') return 'Value::Num(f64::INFINITY)'; if (x.n === 'NaN') return 'Value::Num(f64::NAN)'; if (x.n === 'Map' || x.n === 'Set' || x.n === 'BigInt' || x.n === 'Promise' || x.n === 'WeakMap' || x.n === 'WeakSet' || x.n === 'console' || x.n === 'globalThis' || x.n === 'Function') throw new PrintCant('global ' + x.n); return `Value::Native("${x.n}")`;
      case 'tpl': return `tpl(&[${x.parts.map((p: string) => strLit(p)).join(', ')}], &[${x.es.map((e: any) => this.E(e)).join(', ')}])?`;
      case 'un': {
        const a = this.E(x.a);
        switch (x.op) { case '!': return `not(&${a})`; case '-': return `neg(&${a})?`; case '+': return `plus(&${a})?`; case '~': return `bitnot(&${a})?`; case 'typeof': return `typeof_(&${a})`; case 'void': return `{ let _ = ${a}; Value::Undef }`; }
        throw new PrintCant('unary ' + x.op);
      }
      case 'bin': {
        const a = this.E(x.a), b = this.E(x.b);
        if (x.op === '===') return `seq(&${a}, &${b})`; if (x.op === '!==') return `sne(&${a}, &${b})`;
        const f = BINF[x.op]; if (!f) throw new PrintCant('binary ' + x.op);
        return `${f}(&${a}, &${b})?`;
      }
      case 'and': { const t = this.t(); return `{ let ${t} = ${this.E(x.a)}; if truthy(&${t}) { ${this.E(x.b)} } else { ${t} } }`; }
      case 'or': { const t = this.t(); return `{ let ${t} = ${this.E(x.a)}; if truthy(&${t}) { ${t} } else { ${this.E(x.b)} } }`; }
      case 'nullish': { const t = this.t(); return `{ let ${t} = ${this.E(x.a)}; if matches!(${t}, Value::Undef | Value::Null) { ${this.E(x.b)} } else { ${t} } }`; }
      case 'cond': return `if truthy(&${this.E(x.c)}) { ${this.E(x.a)} } else { ${this.E(x.b)} }`;
      case 'seq': return `{ ${x.es.slice(0, -1).map((e: any) => this.E(e) + ';').join(' ')} ${this.E(x.es[x.es.length - 1])} }`;
      case 'asg': return this.asg(x, true);
      case 'upd': return this.upd(x);
      case 'del': return `del(&${this.E(x.o)}, &${this.E(x.k)})?`;
      case 'mem': {
        const key = x.k.t === 'str' ? `get_s(&${'{O}'}, "${rustEsc(x.k.v)}")?` : null;
        if (x.opt) { const t = this.t(); return `{ let ${t} = ${this.E(x.o)}; if matches!(${t}, Value::Undef | Value::Null) { Value::Undef } else { get(&${t}, &${this.E(x.k)})? } }`; }
        if (key) return key.replace('{O}', this.E(x.o));
        return `get(&${this.E(x.o)}, &${this.E(x.k)})?`;
      }
      case 'arr': {
        if (!x.els.some((a: any) => a.t === 'spread')) return `arr(vec![${x.els.map((a: any) => this.E(a)).join(', ')}])`;
        return `arr(${this.vecExpr(x.els)})`;
      }
      case 'obj': {
        if (!x.props.length) return 'obj(vec![])';
        const o = 'o' + (this.tmp++);
        return `{ let ${o} = obj(vec![]); ${x.props.map((p: any) => p.spread ? `assign_from(&${o}, &${this.E(p.spread)})?;` : `set(&${o}, &${p.k.t === 'str' ? strLit(p.k.v) : this.E(p.k)}, ${this.E(p.v)}, true)?;`).join(' ')} ${o} }`;
      }
      case 'fn': return this.closure(x);
      case 'callfn': { const f = this.fnNames[x.n]; if (!f) throw new PrintCant('call of ' + x.n + ' (no Rust function)'); return `${f}(${this.args(x.args)})?`; }
      case 'gcall': {
        if (/^(BigInt|Date\.now|Object\.getPrototypeOf|Object\.setPrototypeOf|Object\.getOwnPropertyNames|Object\.entries2)$/.test(x.n) && x.n !== 'Date.now') throw new PrintCant('global call ' + x.n);
        return `gcall("${x.n}", ${this.args(x.args)})?`;
      }
      case 'mcall': {
        if (x.m !== undefined) return `mcall(&${this.E(x.o)}, "${x.m}", ${this.args(x.args)})?`;
        return `mcall_v(&${this.E(x.o)}, &${this.E(x.mk)}, ${this.args(x.args)})?`;
      }
      case 'callv': return `call_value(&${this.E(x.f)}, ${this.args(x.args)})?`;
      case 'calldep': throw new PrintCant('calls a dependency package (' + x.n + ')');
      case 'new': {
        if (/^(Map|Set|WeakMap|WeakSet|Promise|Symbol|BigInt|Function|Buffer|Int8Array|Uint16Array|Int16Array|Uint32Array|Float32Array|Float64Array)$/.test(x.n)) throw new PrintCant('new ' + x.n);
        return `new_obj("${x.n}", ${this.args(x.args)})?`;
      }
      case 'newv': { if (x.f.t === 'mod' && this.nullProtoCtors.has(x.f.n)) return 'nullproto_obj()'; if (x.f.t === 'mod' && x.f.kind === 'dep') throw new PrintCant('calls a dependency package (new ' + x.f.n + ')'); throw new PrintCant('new of a local constructor'); }
    }
    throw new PrintCant('expression ' + x.t);
  }
  asg(x: any, value: boolean): string {
    const tg = x.target; const op = x.op;
    const binop = (a: string, b: string): string => { if (op === '===' ) throw new PrintCant('op'); const f = BINF[op]; return `${f}(&${a}, &${b})?`; };
    if (tg.t === 'mem') {
      const o = this.t(), k = this.t(), nv = this.t();
      let compute: string;
      if (!op) compute = `let ${nv} = ${this.E(x.v)};`;
      else if (op === '&&') compute = `let old = get(&${o}, &${k})?; if !truthy(&old) { ${value ? 'return_value_marker' : ''} }`;
      else compute = `let ${nv} = ${binop(`get(&${o}, &${k})?`, this.E(x.v))};`;
      if (op === '&&' || op === '||' || op === '??') {
        const cond = op === '&&' ? 'truthy(&old)' : op === '||' ? '!truthy(&old)' : 'matches!(old, Value::Undef | Value::Null)';
        return `{ let ${o} = ${this.E(tg.o)}; let ${k} = ${this.E(tg.k)}; let old = get(&${o}, &${k})?; if ${cond} { let ${nv} = ${this.E(x.v)}; set(&${o}, &${k}, ${nv}.clone(), ${this.strict})?; ${nv} } else { old } }`;
      }
      return `{ let ${o} = ${this.E(tg.o)}; let ${k} = ${this.E(tg.k)}; ${compute} set(&${o}, &${k}, ${nv}.clone(), ${this.strict})?; ${nv} }`;
    }
    const cur = tg.t === 'var' ? this.readVar(tg) : this.E(tg);
    const nv = this.t();
    const store = (v: string) => tg.t === 'var' ? this.writeVar(tg, v) : this.modSet(tg, v);
    if (op === '&&' || op === '||' || op === '??') {
      const cond = op === '&&' ? 'truthy(&old)' : op === '||' ? '!truthy(&old)' : 'matches!(old, Value::Undef | Value::Null)';
      return `{ let old = ${cur}; if ${cond} { let ${nv} = ${this.E(x.v)}; ${store(nv + '.clone()')} ${nv} } else { old } }`;
    }
    const val = op ? binop(cur, this.E(x.v)) : this.E(x.v);
    return `{ let ${nv} = ${val}; ${store(nv + '.clone()')} ${nv} }`;
  }
  modSet(tg: any, v: string): string { const c = this.constNames[tg.n]; if (!c) throw new PrintCant('assignment to module value ' + tg.n); return `${c}.with(|c| *c.borrow_mut() = ${v});`; }
  upd(x: any): string {
    const tg = x.target; const d = x.op === '+' ? '+ 1.0' : '- 1.0';
    if (tg.t === 'mem') { const o = this.t(), k = this.t(), old = this.t(); return `{ let ${o} = ${this.E(tg.o)}; let ${k} = ${this.E(tg.k)}; let ${old} = to_num(&get(&${o}, &${k})?)?; set(&${o}, &${k}, Value::Num(${old} ${d}), ${this.strict})?; Value::Num(${x.prefix ? `${old} ${d}` : old}) }`; }
    const old = this.t(); const store = tg.t === 'var' ? this.writeVar(tg, `Value::Num(${old} ${d})`) : this.modSet(tg, `Value::Num(${old} ${d})`);
    return `{ let ${old} = to_num(&${tg.t === 'var' ? this.readVar(tg) : this.E(tg)})?; ${store} Value::Num(${x.prefix ? `${old} ${d}` : old}) }`;
  }
  closure(f: any): string {
    const frame: Frame = { fid: f.fid, boxed: new Set(f.boxed), captures: new Set(), idx: this.stack.length };
    const saveLabels = this.labels; this.labels = [];
    this.stack.push(frame);
    const body = this.fnBody(f);
    this.stack.pop(); this.labels = saveLabels;
    const clones = [...frame.captures].map(c => `let ${c} = ${c}.clone();`).join(' ');
    return `{ ${clones} func(move |args: &[Value]| -> R {\n${body}\n}) }`;
  }
  fnBody(f: any): string {
    const frame = this.stack[this.stack.length - 1]; const lines: string[] = ['let _guard = enter()?;'];
    const pnames = new Set(f.params.map((p: any) => p.n));
    f.params.forEach((p: any, i: number) => { const init = p.rest ? `arr(args.get(${i}..).map(|r| r.to_vec()).unwrap_or_default())` : `arg(args, ${i})`; lines.push(frame.boxed.has(p.n) ? `let ${this.vname(p.n, frame.fid)} = cell(${init});` : `let mut ${this.vname(p.n, frame.fid)} = ${init};`); });
    for (const v of f.vars) if (!pnames.has(v)) lines.push(frame.boxed.has(v) ? `let ${this.vname(v, frame.fid)} = cell(Value::Undef);` : `let mut ${this.vname(v, frame.fid)} = Value::Undef;`);
    const r = this.block(f.body);
    if (r.tail) lines.push(r.tail); else { lines.push(r.code); if (!r.diverges) lines.push('Ok(Value::Undef)'); }
    return lines.join('\n');
  }
  block(stmts: any[]): R2 {
    const out: string[] = []; let div = false; let last: R2 | null = null;
    for (const s of stmts) { const r = this.S(s); out.push(r.code); last = r; if (r.diverges) { div = true; break; } }
    const tail = last && last.tail ? [...out.slice(0, -1), last.tail].join('\n') : undefined;
    return { code: out.join('\n'), diverges: div, tail };
  }
  exitStmt(ent: LabelEnt, ei: number, cont: boolean): string {
    if (this.tries.length && ei < this.tries[this.tries.length - 1].labelBase) {
      const code = parseInt(ent.L.slice(2)) * 2 + (cont ? 1 : 0); this.tries[this.tries.length - 1].brk.set(code, { ent, cont });
      if (cont) ent.usedB = true; else ent.usedL = true;
      return `return Ok(Flow::Brk(${code}));`;
    }
    if (cont) { ent.usedB = true; return `break ${ent.B};`; }
    ent.usedL = true; return `break ${ent.L};`;
  }
  loopEnt(js: string | null): LabelEnt { const n = this.lc++; return { js, L: `'l${n}`, B: `'b${n}`, kind: 'loop', usedL: false, usedB: false }; }
  S(s: any): R2 {
    const ok = (code: string): R2 => ({ code, diverges: false });
    switch (s.t) {
      case 'expr': {
        const e = s.e;
        if (e.t === 'asg' && !e.op && e.target.t === 'var') return ok(this.writeVar(e.target, this.E(e.v)));
        if (e.t === 'upd' && e.target.t === 'var') { const r = this.ref(e.target); const d = e.op === '+' ? '+ 1.0' : '- 1.0'; const nv = `Value::Num(to_num(&${this.readVar(e.target)})? ${d})`; return ok(this.writeVar(e.target, nv)); }
        if (e.t === 'asg' || e.t === 'upd') return ok(`let _ = ${this.E(e)};`);
        return ok(`let _ = ${this.E(e)};`);
      }
      case 'let': return ok(this.writeVar({ n: s.n, up: 0 }, this.E(s.init)));
      case 'ret': {
        const v = s.e ? this.E(s.e) : 'Value::Undef';
        if (this.tries.length) { this.tries[this.tries.length - 1].usedRet = true; return { code: `return Ok(Flow::Ret(${v}));`, diverges: true, tail: `Ok(Flow::Ret(${v}))` }; }
        const direct = s.e && soleCallQ(v) ? v.slice(0, -1) : null;
        return { code: `return ${direct ?? `Ok(${v})`};`, diverges: true, tail: direct ?? `Ok(${v})` };
      }
      case 'throw': { const v = this.E(s.e); return { code: `return Err(${v});`, diverges: true, tail: `Err(${v})` }; }
      case 'block': {
        if (s.label) { const ent: LabelEnt = { js: s.label, L: `'l${this.lc++}`, B: '', kind: 'block', usedL: false, usedB: false }; this.labels.push(ent); const r = this.block(s.body); this.labels.pop(); return { code: ent.usedL ? `${ent.L}: {\n${r.code}\n}` : `{\n${r.code}\n}`, diverges: false }; }
        const r = this.block(s.body); return { code: s.transparent ? r.code : `{\n${r.code}\n}`, diverges: r.diverges };
      }
      case 'if': {
        const a = this.S(s.a); const b = s.b ? this.S(s.b) : null;
        return { code: `if truthy(&${this.E(s.c)}) {\n${a.code}\n}${b ? ` else {\n${b.code}\n}` : ''}`, diverges: !!(b && a.diverges && b.diverges) };
      }
      case 'break': case 'continue': {
        let ent: LabelEnt | undefined; let ei = -1;
        for (let i = this.labels.length - 1; i >= 0; i--) { const l = this.labels[i]; if (s.label ? l.js === s.label : (s.t === 'break' ? l.kind !== 'block' : l.kind === 'loop')) { ent = l; ei = i; break; } }
        if (!ent) throw new PrintCant(s.t + ' target not found');
        const ex = this.exitStmt(ent, ei, s.t === 'continue'); return { code: ex, diverges: true, tail: ex.startsWith('return ') ? ex.slice(7, -1) : undefined };
      }
      case 'loop': return this.loop(s);
      case 'switch': return this.switch_(s);
      case 'try': return this.try_(s);
    }
    throw new PrintCant('statement ' + s.t);
  }
  loop(s: any): R2 {
    const ent = this.loopEnt(s.label ?? null); this.labels.push(ent);
    let head = '', bodyCode = '', tail = '', init = '', pre = '';
    const body = () => this.S(s.body).code;
    if (s.kind === 'for') {
      if (s.init) init = this.S(s.init).code;
      const test = s.test ? `if !truthy(&${this.E(s.test)}) { break ${ent.L}; }` : '';
      if (test) ent.usedL = true;
      bodyCode = body(); tail = s.update ? `let _ = ${this.E(s.update)};` : '';
      const inner = ent.usedB ? `${ent.B}: {\n${bodyCode}\n}` : bodyCode;
      this.labels.pop();
      return { code: `${init}\n${ent.usedL ? ent.L + ': ' : ''}loop {\n${test}\n${inner}\n${tail}\n}`, diverges: !s.test && !ent.usedL };
    }
    if (s.kind === 'while') {
      const test = `if !truthy(&${this.E(s.test)}) { break ${ent.L}; }`; ent.usedL = true;
      bodyCode = body(); const inner = ent.usedB ? `${ent.B}: {\n${bodyCode}\n}` : bodyCode; this.labels.pop();
      return { code: `${ent.L}: loop {\n${test}\n${inner}\n}`, diverges: false };
    }
    if (s.kind === 'do') {
      bodyCode = body(); const test = `if !truthy(&${this.E(s.test)}) { break ${ent.L}; }`; ent.usedL = true;
      const inner = ent.usedB ? `${ent.B}: {\n${bodyCode}\n}` : bodyCode; this.labels.pop();
      return { code: `${ent.L}: loop {\n${inner}\n${test}\n}`, diverges: false };
    }
    // for-of / for-in
    const it = s.kind === 'of' ? `iter_vec(&${this.E(s.it)})?` : `for_in_keys(&${this.E(s.it)})`;
    const item = 'it' + (this.tmp++);
    const assign = s.target.t === 'var' ? this.writeVar(s.target, item) : s.target.t === 'mem' ? `set(&${this.E(s.target.o)}, &${this.E(s.target.k)}, ${item}, ${this.strict})?;` : (() => { throw new PrintCant('for-of target'); })();
    pre = s.pre.map((p: any) => this.S(p).code).join('\n');
    bodyCode = body(); const inner = ent.usedB ? `${ent.B}: {\n${bodyCode}\n}` : bodyCode; this.labels.pop();
    return { code: `${ent.usedL ? ent.L + ': ' : ''}for ${item} in ${it} {\n${assign}\n${pre}\n${inner}\n}`, diverges: false };
  }
  switch_(s: any): R2 {
    const ent: LabelEnt = { js: s.label ?? null, L: `'l${this.lc++}`, B: '', kind: 'switch', usedL: false, usedB: false }; this.labels.push(ent);
    const d = 'd' + (this.tmp++), idx = 'ix' + (this.tmp++);
    const n = s.cases.length; const defIdx = s.cases.findIndex((c: any) => !c.test);
    let sel = '';
    s.cases.forEach((c: any, i: number) => { if (c.test) sel += `if seq_(&${d}, &${this.E(c.test)}) { ${i} } else `; });
    sel += `{ ${defIdx >= 0 ? defIdx : n} }`;
    const bodies = s.cases.map((c: any, i: number) => { const r = this.block(c.body); return `if ${idx} <= ${i} {\n${r.code}\n}`; });
    this.labels.pop();
    return { code: `${ent.usedL ? ent.L + ': ' : ''}{\nlet ${d} = ${this.E(s.d)};\nlet ${idx}: usize = ${sel};\n${bodies.join('\n')}\n}`, diverges: false };
  }
  try_(s: any): R2 {
    const ctx = { labelBase: this.labels.length, usedRet: false, brk: new Map<number, { ent: LabelEnt; cont: boolean }>() };
    const r = 'r' + (this.tmp++);
    this.tries.push(ctx);
    const tbr = this.S(s.b); const tb = tbr.tail ?? tbr.code;
    this.tries.pop();
    let out = `let mut ${r}: Result<Flow, Value> = (|| -> Result<Flow, Value> {
${tb}
${tbr.tail || tbr.diverges ? '' : 'Ok(Flow::Next)'}
})();
`;
    if (s.c) {
      // the catch block runs in its own closure so that return / break inside it are flow codes too
      const ctx2 = { labelBase: this.labels.length, usedRet: false, brk: new Map<number, { ent: LabelEnt; cont: boolean }>() };
      this.tries.push(ctx2);
      const bind = s.cv ? this.writeVar({ n: s.cv, up: 0 }, 'e') : '';
      const cbr = this.S(s.c); const cb = cbr.tail ?? cbr.code;
      this.tries.pop();
      out += `if let Err(e) = ${r} {
${r} = (|| -> Result<Flow, Value> {
${bind}
${cb}
${cbr.tail || cbr.diverges ? '' : 'Ok(Flow::Next)'}
})();
}
`;
      for (const [k, v] of ctx2.brk) ctx.brk.set(k, v);
      ctx.usedRet = ctx.usedRet || ctx2.usedRet;
    }
    let fin = ''; if (s.f) fin = this.S(s.f).code;
    const arms: string[] = ['Ok(Flow::Next) => {}'];
    arms.push(`Err(e) => ${this.tries.length ? 'return Err(e);' : 'return Err(e);'}`.replace('=> return Err(e);', '=> { return Err(e); }'));
    if (ctx.usedRet) { if (this.tries.length) { this.tries[this.tries.length - 1].usedRet = true; arms.push('Ok(Flow::Ret(v)) => { return Ok(Flow::Ret(v)); }'); } else arms.push('Ok(Flow::Ret(v)) => { return Ok(v); }'); } else arms.push('Ok(Flow::Ret(_)) => {}');
    if (ctx.brk.size) {
      const idx = (e: LabelEnt) => this.labels.indexOf(e);
      const parts = [...ctx.brk].map(([code, { ent, cont }]) => `if c == ${code} { ${this.exitStmt(ent, idx(ent), cont)} }`);
      arms.push(`Ok(Flow::Brk(c)) => {
${parts.join(' else ')}
}`);
    } else arms.push('Ok(Flow::Brk(_)) => {}');
    out += `${fin}
match ${r} {
${arms.join(',\n')}
}`;
    return { code: `{
${out}
}`, diverges: false };
  }
}
// ---- module printing
export function printUnit(lib: string, unit: any, wantFns: Set<string>, modName: string): { code: string; ok: Record<string, string>; cant: Record<string, string>; fnNames: Record<string, string> } {
  const fns: Record<string, any> = unit.fns; const cant: Record<string, string> = {}; const ok: Record<string, string> = {};
  const fnNames: Record<string, string> = {}; const used = new Set<string>();
  for (const n of Object.keys(fns)) { let r = snake(n); let c = 2; while (used.has(r)) r = snake(n) + '_' + c++; used.add(r); fnNames[n] = r; }
  const constNames: Record<string, string> = {}; const usedC = new Set<string>();
  for (const it of unit.mod.items) if (it.kind === 'const' && it.name) { let r = 'M_' + san(it.name).toUpperCase(); let c = 2; while (usedC.has(r)) r = 'M_' + san(it.name).toUpperCase() + '_' + c++; usedC.add(r); constNames[it.name] = r; }
  // null-proto constructors (NullObject pattern)
  const nullProto = new Set<string>();
  for (const it of unit.mod.items) if (it.kind === 'const' && it.e && JSON.stringify(it.e).includes('"Object.create"') && JSON.stringify(it.e).includes('"prototype"')) nullProto.add(it.name);
  const mk = () => new Printer(!!unit.mod.strict, fnNames, constNames, nullProto);
  let failed = new Set<string>();
  const texts: Record<string, string> = {};
  const printFn = (n: string): string => {
    const P = mk(); const f = fns[n];
    const frame: Frame = { fid: f.fid, boxed: new Set(f.boxed), captures: new Set(), idx: 0 }; P.stack.push(frame);
    const body = P.fnBody(f);
    return `pub fn ${fnNames[n]}(args: &[Value]) -> R {\n${body}\n}\n`;
  };
  // module items
  const itemCode: string[] = []; let initBroken: string | null = null;
  for (const it of unit.mod.items) {
    try {
      if (it.open) throw new PrintCant('module item open: ' + it.open);
      const P = mk(); const frame: Frame = { fid: 0, boxed: new Set(), captures: new Set(), idx: 0 }; P.stack.push(frame);
      if (it.kind === 'const') {
        const e = P.E(it.e); const c = constNames[it.name];
        itemCode.push(`    {\n        let v = ${e};\n        ${c}.with(|c| *c.borrow_mut() = v);\n    }`);
      } else if (it.kind === 'stmt') {
        if (it.open) throw new PrintCant('module statement open: ' + it.open);
        const vars = collectVars(it.s); const decl = vars.map(v => `let mut ${P.vname(v, 0)} = Value::Undef;`).join(' ');
        const r = P.S(it.s); itemCode.push(`    {\n        ${decl}\n        ${r.code.replace(/\n/g, '\n        ')}\n    }`);
      }
    } catch (e: any) { if (e instanceof PrintCant) { if (it.kind === 'const') { itemCode.push(`    // ${it.name}: not printed (${e.why})`); (unit as any)._badConst = (unit as any)._badConst ?? Object.create(null); (unit as any)._badConst[it.name] = e.why; } else { /* statement that could not be printed: only matters if it sets a constant */ (unit as any)._badStmt = e.why; itemCode.push(`    // module statement not printed (${e.why})`); } } else throw e; }
  }
  const badConst: Record<string, string> = Object.assign(Object.create(null), (unit as any)._badConst ?? {});
  // functions: fixed point on "calls a function that cannot be printed / uses an unprintable constant"
  for (const n of Object.keys(fns)) {
    try { texts[n] = printFn(n); } catch (e: any) { if (e instanceof PrintCant) { failed.add(n); cant[n] = e.why; } else throw e; }
  }
  let changed = true;
  while (changed) {
    changed = false;
    for (const n of Object.keys(fns)) {
      if (failed.has(n)) continue;
      const refs = refsOf(fns[n]);
      for (const r of refs.fns) if (failed.has(r) || !fns[r]) { failed.add(n); cant[n] = `calls ${r}, which cannot be printed (${cant[r] ?? 'missing'})`; changed = true; break; }
      if (failed.has(n)) continue;
      for (const c of refs.consts) if (badConst[c]) { failed.add(n); cant[n] = `uses module constant ${c} that cannot be printed (${badConst[c]})`; changed = true; break; }
    }
  }
  for (const n of failed) fnNames[n] = fnNames[n]; // keep names
  const lines: string[] = [];
  lines.push(`// generated by src1/ts/print_rs.ts from ${lib} (${unit.files.join(', ')}). Do not edit.`);
  for (const c of Object.values(constNames)) lines.push(`thread_local! {\n    static ${c}: RefCell<Value> = const { RefCell::new(Value::Undef) };\n}`);
  lines.push(`pub fn init() -> Result<(), Value> {\n${itemCode.join('\n')}\n    Ok(())\n}`);
  for (const n of Object.keys(fns)) { if (!failed.has(n)) { lines.push(texts[n]); ok[n] = fnNames[n]; } }
  return { code: lines.join('\n'), ok, cant, fnNames };
}
function collectVars(s: any): string[] { const out = new Set<string>(); const w = (x: any) => { if (!x || typeof x !== 'object') return; if (Array.isArray(x)) { x.forEach(w); return; } if (x.t === 'fn') return; if (x.t === 'let') out.add(x.n); if (x.t === 'loop' && x.target && x.target.t === 'var') out.add(x.target.n); for (const k of Object.keys(x)) w(x[k]); }; w(s); return [...out]; }
function refsOf(f: any): { fns: Set<string>; consts: Set<string> } {
  const fns = new Set<string>(), consts = new Set<string>();
  const w = (x: any) => { if (!x || typeof x !== 'object') return; if (Array.isArray(x)) { x.forEach(w); return; } if (x.t === 'callfn') fns.add(x.n); if (x.t === 'mod') { if (x.kind === 'fn') fns.add(x.n); else if (x.kind === 'const') consts.add(x.n); } for (const k of Object.keys(x)) w(x[k]); };
  w(f.body); return { fns, consts };
}

// RS1 e-graph over LW1 terms (JSON arrays). Generic encoding: every LW1 node is an e-node; lists, scalars, Fn objects too.
// op kinds: 'T:tag' tagged node (children = args), 'L' list, 'S:json' scalar leaf, 'F:json' function object (children = params..., body), 'P:rest' param (pat, def)
export const TAGS = new Set(['num','str','bool','null','undef','bigint','regex','var','this','args','tpl','arr','obj','fn','un','bin','and','or','nullish','cond','get','call','mcall','new','assign','update','delete','seq','require','opt-chain','spread','hole','kv','getter','setter','pvar','pobj','parr','pdef','let','const','var','expr','if','block','return','throw','while','dowhile','for','forof','forin','break','continue','label','switch','try','fndecl','import','export','export-default','empty','multi','directive']);
export class EG {
  constructor() { this.parent = []; this.nodes = []; this.memo = new Map(); this.work = false; this.flags = []; }
  find(a) { while (this.parent[a] !== a) { this.parent[a] = this.parent[this.parent[a]]; a = this.parent[a]; } return a; }
  newClass() { const id = this.parent.length; this.parent.push(id); this.nodes.push([]); return id; }
  addNode(op, ch) {
    ch = ch.map(c => this.find(c));
    const key = op + '|' + ch.join(',');
    const m = this.memo.get(key); if (m !== undefined) return this.find(m);
    const id = this.newClass(); this.nodes[id].push({ op, ch }); this.memo.set(key, id); return id;
  }
  union(a, b) { a = this.find(a); b = this.find(b); if (a === b) return a; if (a > b) [a, b] = [b, a]; this.parent[b] = a; for (const n of this.nodes[b]) this.nodes[a].push(n); this.nodes[b] = []; this.work = true; return a; }
  // encode a JSON term (or spec with {c:id} class references)
  add(t) {
    if (t && typeof t === 'object' && !Array.isArray(t) && 'c' in t && Object.keys(t).length === 1) return this.find(t.c);
    if (Array.isArray(t)) {
      if (typeof t[0] === 'string' && TAGS.has(t[0])) return this.addNode('T:' + t[0], t.slice(1).map(x => this.add(x)));
      return this.addNode('L', t.map(x => this.add(x)));
    }
    if (t && typeof t === 'object') { // Fn
      const meta = { name: t.name, arrow: t.arrow, exprBody: t.exprBody, strict: t.strict, selfBind: t.selfBind, keys: Object.keys(t), rests: t.params.map(p => p.rest) };
      const ch = t.params.map(p => this.addNode('P:' + (p.rest ? 1 : 0), [this.add(p.pat), this.add(p.def)]));
      ch.push(this.add(t.body));
      return this.addNode('F:' + JSON.stringify(meta), ch);
    }
    return this.addNode('S:' + JSON.stringify(t === undefined ? null : t), []);
  }
  rebuild() {
    for (;;) {
      this.work = false; const memo = new Map();
      for (let c = 0; c < this.parent.length; c++) {
        if (this.find(c) !== c) continue;
        const seen = new Set(); const out = [];
        for (const n of this.nodes[c]) {
          const ch = n.ch.map(x => this.find(x)); const key = n.op + '|' + ch.join(',');
          if (seen.has(key)) continue; seen.add(key); out.push({ op: n.op, ch });
          const o = memo.get(key);
          if (o !== undefined && this.find(o) !== c) { this.union(o, c); }
          else memo.set(key, c);
        }
        if (this.find(c) === c) this.nodes[c] = out;
      }
      this.memo = new Map(); for (const [k, v] of memo) this.memo.set(k, this.find(v));
      if (!this.work) break;
    }
  }
  classes() { const r = []; for (let c = 0; c < this.parent.length; c++) if (this.find(c) === c) r.push(c); return r; }
  size() { let n = 0; for (const c of this.classes()) n += this.nodes[c].length; return n; }
  sc(c) { for (const n of this.nodes[this.find(c)]) if (n.op.startsWith('S:')) return { v: JSON.parse(n.op.slice(2)) }; return undefined; }
  of(c, tag) { const r = []; for (const n of this.nodes[this.find(c)]) if (n.op === 'T:' + tag) r.push(n); return r; }
  list(c) { for (const n of this.nodes[this.find(c)]) if (n.op === 'L') return n.ch; return null; }
  // ---- analysis flags
  analyse(rules) {
    const F = this.flags = new Array(this.parent.length).fill(0);
    let ch = true, it = 0;
    while (ch && it++ < 30) {
      ch = false;
      for (const c of this.classes()) {
        let f = F[c];
        for (const n of this.nodes[c]) f |= rules(this, n, F);
        if (f !== F[c]) { F[c] = f; ch = true; }
      }
    }
  }
  // ---- extraction
  extract(root, costOf) {
    const best = new Map(), cost = new Map();
    let changed = true, it = 0;
    const cls = this.classes();
    while (changed && it++ < 200) {
      changed = false;
      for (const c of cls) {
        const nodes = this.nodes[c];
        for (let i = 0; i < nodes.length; i++) {
          const n = nodes[i]; let s = costOf(this, n);
          let ok = true;
          for (const k of n.ch) { const kc = cost.get(this.find(k)); if (kc === undefined) { ok = false; break; } s += kc; }
          if (!ok) continue;
          const cur = cost.get(c);
          if (cur === undefined || s < cur - 1e-9) { cost.set(c, s); best.set(c, n); changed = true; }
        }
      }
    }
    const dec = (c, depth) => {
      c = this.find(c); const n = best.get(c); if (!n || depth > 400) throw new Error('extract fail');
      const k = n.ch.map(x => dec(x, depth + 1));
      if (n.op.startsWith('T:')) return [n.op.slice(2), ...k];
      if (n.op === 'L') return k;
      if (n.op.startsWith('S:')) return JSON.parse(n.op.slice(2));
      if (n.op.startsWith('P:')) return { pat: k[0], def: k[1], rest: n.op === 'P:1' };
      if (n.op.startsWith('F:')) { const meta = JSON.parse(n.op.slice(2)); const o = {}; for (const key of meta.keys) o[key] = meta[key]; const np = n.ch.length - 1; o.params = k.slice(0, np); o.body = k[np]; return o; }
      throw new Error('bad op');
    };
    return { term: dec(root, 0), cost: cost.get(this.find(root)) };
  }
}

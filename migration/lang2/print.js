'use strict';
// PRINT (lang2 copy: adds Math calls): object -> Python, C, JavaScript text.
// Usage: node print.js LIFTED.json OUTDIR
const fs = require('fs');
const INP = process.argv[2] || 'lifted.json', OUT = process.argv[3] || 'out';
const rows = JSON.parse(fs.readFileSync(INP, 'utf8'), (k, v) => (v && typeof v === 'object' && '$num' in v) ? Number(v.$num) : v);
const ok = rows.map((r, i) => ({ ...r, id: i })).filter(r => r.obj);
const lit = {
  py: v => Number.isNaN(v) ? 'float("nan")' : v === Infinity ? 'float("inf")' : v === -Infinity ? 'float("-inf")' : Object.is(v, -0) ? '-0.0' : dbl(v),
  c: v => Number.isNaN(v) ? 'NAN' : v === Infinity ? 'INFINITY' : v === -Infinity ? '(-INFINITY)' : Object.is(v, -0) ? '(-0.0)' : '(' + dbl(v) + ')',
  js: v => Number.isNaN(v) ? 'NaN' : v === Infinity ? 'Infinity' : v === -Infinity ? '-Infinity' : Object.is(v, -0) ? '-0' : '(' + repr(v) + ')',
};
function dbl(v) { return (Number.isInteger(v) && Math.abs(v) < 1e21) ? v.toFixed(1) : String(v); }
function repr(v) { let s = v.toPrecision(17); if (Number(s) !== v) s = String(v); const n = Number(v.toString()); return n === v ? String(v) : s; }
const pn = i => 'p' + i;
const NAIVE = process.env.NAIVE === '1';
const NAIVE_C = { round: a => `round(${a})`, max: (a, b) => `fmax(${a}, ${b})`, min: (a, b) => `fmin(${a}, ${b})`, sign: a => `((double)((${a}) > 0) - (double)((${a}) < 0))` };
function P(t, L) {
  switch (t.k) {
    case 'param': return pn(t.i);
    case 'num': return lit[L](t.v);
    case 'bool': return L === 'py' ? (t.v ? 'True' : 'False') : L === 'c' ? (t.v ? '1' : '0') : String(t.v);
    case 'neg': return `(-${P(t.a, L)})`;
    case 'not': return L === 'py' ? `(not ${P(t.a, L)})` : `(!${P(t.a, L)})`;
    case 'bin': {
      const a = P(t.a, L), b = P(t.b, L);
      if (t.o === '/') return L === 'py' ? `jsdiv(${a}, ${b})` : `(${a} / ${b})`;
      if (t.o === '%') return L === 'py' ? `jsmod(${a}, ${b})` : L === 'c' ? `fmod(${a}, ${b})` : `(${a} % ${b})`;
      return `(${a} ${t.o} ${b})`;
    }
    case 'cmp': { const o = L === 'py' ? (t.o === '===' ? '==' : t.o === '!==' ? '!=' : t.o) : t.o; const oc = L === 'c' ? (t.o === '===' ? '==' : t.o === '!==' ? '!=' : t.o) : o; return `(${P(t.a, L)} ${L === 'js' ? t.o : oc} ${P(t.b, L)})`; }
    case 'call': {
      // JavaScript meaning is kept exactly: Python and C use helpers (see the top of each printed file); JS calls Math directly.
      const a = P(t.a, L), b = t.b ? P(t.b, L) : null;
      if (L === 'js') return `Math.${t.f}(${a}${b !== null ? ', ' + b : ''})`;
      if (NAIVE && L === 'c' && NAIVE_C[t.f]) return NAIVE_C[t.f](a, b);    // control only: the obvious-but-wrong C library calls
      if (L === 'c' && t.f === 'abs') return `fabs(${a})`;
      if (L === 'c' && (t.f === 'floor' || t.f === 'ceil' || t.f === 'trunc' || t.f === 'sqrt')) return `${t.f}(${a})`;
      return `js${t.f}(${a}${b !== null ? ', ' + b : ''})`;
    }
    case 'ite': return L === 'py' ? `(${P(t.a, L)} if ${P(t.c, L)} else ${P(t.b, L)})` : `(${P(t.c, L)} ? ${P(t.a, L)} : ${P(t.b, L)})`;
  }
}
const args = r => r.obj.ptypes.map((t, i) => pn(i));
const t0 = process.hrtime.bigint();
let py = `import math, sys, struct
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
def _fin(x): return not (x != x or x == math.inf or x == -math.inf)
def jsfloor(x): return float(math.floor(x)) if _fin(x) and x != 0 else x
def jsceil(x):
    if not _fin(x) or x == 0: return x
    r = float(math.ceil(x))
    return -0.0 if r == 0 and x < 0 else r          # Math.ceil(-0.5) is -0
def jstrunc(x): return math.copysign(float(math.trunc(x)), x) if _fin(x) and x != 0 else x   # Math.trunc(-0.5) is -0
def jsround(x):                                      # JS: halves go toward +infinity; never floor(x+0.5) (wrong for 0.49999999999999994 and near 2**52)
    if not _fin(x) or x == 0: return x
    f = float(math.floor(x)); r = f + 1.0 if x - f >= 0.5 else f
    return -0.0 if r == 0 and x < 0 else r          # Math.round(-0.4) is -0
def jsabs(x): return abs(x)
def jssign(x): return 1.0 if x > 0 else (-1.0 if x < 0 else x)   # keeps -0 and NaN
def jssqrt(x): return math.nan if x < 0 else math.sqrt(x)      # math.sqrt raises on negatives; JS gives NaN; sqrt(-0) is -0
def jsmax(a, b):
    if a != a or b != b: return math.nan
    if a == b: return b if math.copysign(1.0, a) < 0 else a     # +0 beats -0
    return a if a > b else b
def jsmin(a, b):
    if a != a or b != b: return math.nan
    if a == b: return a if math.copysign(1.0, a) < 0 else b     # -0 beats +0
    return a if a < b else b
` + (NAIVE ? `
# ---- CONTROL ONLY (NAIVE=1): the obvious-but-wrong Python versions; the diff test must see them fail
def jsround(x): return float(round(x)) if _fin(x) else x
def jsceil(x): return float(math.ceil(x)) if _fin(x) else x
def jstrunc(x): return float(math.trunc(x)) if _fin(x) else x
def jssign(x): return 0.0 if x == 0 or x != x else math.copysign(1.0, x)
def jsmax(a, b): return max(a, b)
def jsmin(a, b): return min(a, b)
def jssqrt(x): return math.sqrt(x) if x >= 0 else -math.sqrt(-x)
` : '');
let c =`#include <math.h>\n#include <stdio.h>\n#include <stdlib.h>\n#include <string.h>\n#include <stdint.h>\n` + `
/* JS Math helpers.  C round() rounds halves away from zero and fmax/fmin drop NaN and may ignore the sign of zero, so they are NOT used. */
static double jsround(double x) { if (!isfinite(x) || x == 0) return x; double f = floor(x); double r = (x - f >= 0.5) ? f + 1.0 : f; return (r == 0 && x < 0) ? -0.0 : r; }
static double jssign(double x) { return x > 0 ? 1.0 : (x < 0 ? -1.0 : x); }
static double jsmax(double a, double b) { if (isnan(a) || isnan(b)) return NAN; if (a == b) return signbit(a) ? b : a; return a > b ? a : b; }
static double jsmin(double a, double b) { if (isnan(a) || isnan(b)) return NAN; if (a == b) return signbit(a) ? a : b; return a < b ? a : b; }
`;
let js = '', tsx = '';
for (const r of ok) {
  py += `def f${r.id}(${args(r).join(', ')}):\n    return ${P(r.obj.body, 'py')}\n`;
  c += `static ${r.obj.body.t === 'bool' ? 'int' : 'double'} f${r.id}(${r.obj.ptypes.map((t, i) => (t === 'bool' ? 'int ' : 'double ') + pn(i)).join(', ')}) { return ${P(r.obj.body, 'c')}; }\n`;
  js += `function f${r.id}(${args(r).join(', ')}) { return ${P(r.obj.body, 'js')}; }\n`;
  tsx += `function f${r.id}(${r.obj.ptypes.map((t, i) => pn(i) + (t === 'bool' ? ': boolean' : ': number')).join(', ')}): ${r.obj.body.t === 'bool' ? 'boolean' : 'number'} { return ${P(r.obj.body, 'js')}; }\n`;
}
const t1 = process.hrtime.bigint();
// drivers
py += `
def fmt(v, isbool):
    if isbool: return "t" if v else "f"
    if v != v: return "NaN"
    return struct.pack(">d", v).hex()
def dec(h, isbool):
    return bool(int(h)) if isbool else struct.unpack(">d", bytes.fromhex(h))[0]
F = {${ok.map(r => `${r.id}: f${r.id}`).join(', ')}}
BOOLRET = {${ok.map(r => `${r.id}: ${r.obj.body.t === 'bool' ? 'True' : 'False'}`).join(', ')}}
PT = {${ok.map(r => `${r.id}: [${r.obj.ptypes.map(t => t === 'bool' ? 'True' : 'False').join(', ')}]`).join(', ')}}
for line in sys.stdin:
    p = line.split()
    k = int(p[0]); a = [dec(h, b) for h, b in zip(p[1:], PT[k])]
    print(fmt(F[k](*a), BOOLRET[k]))
`;
c += `
static double dec(const char *h, int isbool) {
  if (isbool) return h[0] == '1' ? 1.0 : 0.0;
  uint64_t u = strtoull(h, NULL, 16); double d; memcpy(&d, &u, 8); return d;
}
static void out(double v, int isbool) {
  if (isbool) { puts(v != 0.0 ? "t" : "f"); return; }
  if (isnan(v)) { puts("NaN"); return; }
  uint64_t u; memcpy(&u, &v, 8); printf("%016llx\\n", (unsigned long long)u);
}
int main(void) {
  char line[1024];
  while (fgets(line, sizeof line, stdin)) {
    char *tok[16]; int n = 0; for (char *s = strtok(line, " \\n"); s && n < 16; s = strtok(NULL, " \\n")) tok[n++] = s;
    int k = atoi(tok[0]);
    switch (k) {
${ok.map(r => `      case ${r.id}: out(f${r.id}(${r.obj.ptypes.map((t, i) => `dec(tok[${i + 1}], ${t === 'bool' ? 1 : 0})`).join(', ')}), ${r.obj.body.t === 'bool' ? 1 : 0}); break;`).join('\n')}
    }
  }
  return 0;
}
`;
fs.writeFileSync(OUT + '/prog.py', py); fs.writeFileSync(OUT + '/prog.c', c); fs.writeFileSync(OUT + '/prog.js', js); fs.writeFileSync(OUT + '/prog.ts', tsx);
fs.writeFileSync(OUT + '/ids.json', JSON.stringify(ok.map(r => ({ id: r.id, ptypes: r.obj.ptypes, ret: r.obj.body.t, src: r.src }))));
console.log('printed', ok.length, 'functions; print time ms', Number(t1 - t0) / 1e6, 'per function us', Number(t1 - t0) / 1e3 / ok.length);

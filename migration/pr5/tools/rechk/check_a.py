"""PR5 check A1-A3 against node (cases_a.json from gen_a.mjs): the z3 models (evaluated on concrete values) and the Rust rtlib functions
(copied from e2e/runtime/rtlib/src/lib.rs, compiled) must give node's result on every case. Prints mismatch counts."""
import json, sys, os, re, struct, subprocess
sys.path.insert(0, (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[3].as_posix()) + '/pv4')); sys.path.insert(0, (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[3].as_posix()) + '/e2e'))
os.chdir((__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[3].as_posix()) + '/pv4'))
from z3 import *
import sem, engine, rust3
import pv_pr5
pv_pr5.install()
D = os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else '.'
C = json.load(open((__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[3].as_posix()) + '/pr5/tools/rechk/cases_a.json')))
f = lambda h: struct.unpack('>d', bytes.fromhex(h))[0]
def zs(us): return Empty(SeqSort(BitVecSort(16))) if not us else (Unit(BitVecVal(us[0], 16)) if len(us) == 1 else Concat(*[Unit(BitVecVal(x, 16)) for x in us]))
def ev(t):
    t = simplify(t); out = []
    def walk(x):
        x = simplify(x)
        if is_app(x) and x.decl().kind() == Z3_OP_SEQ_CONCAT: [walk(c) for c in x.children()]
        elif is_app(x) and x.decl().kind() == Z3_OP_SEQ_UNIT: out.append(simplify(x.arg(0)).as_long())
        elif is_app(x) and x.decl().kind() == Z3_OP_SEQ_EMPTY: pass
        else: raise Exception('not a value: %s' % x)
    walk(t); return out
bad = {}; n = {}
def chk(k, got, exp):
    n[k] = n.get(k, 0) + 1
    if got != exp: bad[k] = bad.get(k, 0) + 1; (bad[k] < 4 and print('BAD', k, got, exp))
for c in C:
    if c['op'] in ('charAt', 'slice'):
        s = zs(c['s']); k = sem.dbl(float(c['k']))
        if c['op'] == 'charAt':
            chk('js charAt z3', ev(engine.s_char_at(s, k)), c['out']); chk('rust s_char_at z3', ev(rust3.r_s_char_at(s, k)), c['out'])
        else:
            chk('js slice z3', ev(engine.s_slice(s, k, None)), c['out']); chk('rust s_slice z3', ev(rust3.r_s_slice(s, k, None)), c['out'])
    elif c['op'] == 'fcc':
        x = sem.dbl(f(c['x'])) if c['x'] != 'NaN' else sem.NAN
        chk('fromCharCode z3 (A2 Rust model = JS model)', ev(Unit(Extract(15, 0, sem.to_int32(x)))), c['out'])
    else:
        chk('apply = concat (node)', c['same'], True)
print('cases', n); print('mismatches', bad)
# Rust rtlib functions on the same cases
src = open((__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[3].as_posix()) + '/e2e/runtime/rtlib/src/lib.rs'), encoding='utf8').read()
def fn(name):
    i = src.index('pub fn ' + name + '('); d = 0; j = src.index('{', i)
    for k in range(j, len(src)):
        if src[k] == '{': d += 1
        elif src[k] == '}':
            d -= 1
            if d == 0: return src[i:k + 1]
body = '\n'.join(fn(x) for x in ('to_int_or_inf', 'rel_idx', 'to_u32', 's_char_at', 's_slice', 's_from_code'))
prog = '#![allow(dead_code)]\ntype S = Vec<u16>;\n' + body + r'''
use std::io::BufRead;
fn main() { for line in std::io::stdin().lock().lines() { let l = line.unwrap(); let p: Vec<&str> = l.split(' ').collect();
  let s: Vec<u16> = if p[2].is_empty() { vec![] } else { p[2].split(',').map(|x| x.parse().unwrap()).collect() };
  let x = f64::from_bits(u64::from_str_radix(p[1], 16).unwrap());
  let r = match p[0] { "c" => s_char_at(&s, x), "s" => s_slice(&s, x, None), _ => s_from_code(x) };
  println!("{}", r.iter().map(|u| u.to_string()).collect::<Vec<_>>().join(",")); } }
'''
open((__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[3].as_posix()) + '/pr5/tmp/chk_a.rs'), 'w').write(prog)
subprocess.run(['rustc', '-O', '-o', (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[3].as_posix()) + '/pr5/tmp/chk_a.exe'), (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[3].as_posix()) + '/pr5/tmp/chk_a.rs')], check=True)
lines = []; exp = []
hx = lambda v: struct.pack('>d', v).hex()
for c in C:
    if c['op'] == 'charAt': lines.append('c %s %s' % (hx(float(c['k'])), ','.join(map(str, c['s'])))); exp.append(c['out'])
    elif c['op'] == 'slice': lines.append('s %s %s' % (hx(float(c['k'])), ','.join(map(str, c['s'])))); exp.append(c['out'])
    elif c['op'] == 'fcc': lines.append('f %s ' % (c['x'] if c['x'] != 'NaN' else '7ff8000000000000')); exp.append(c['out'])
p = subprocess.run([(__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[3].as_posix()) + '/pr5/tmp/chk_a.exe')], input='\n'.join(lines) + '\n', capture_output=True, text=True)
got = p.stdout.splitlines(); rb = sum(1 for g, e in zip(got, exp) if g != ','.join(map(str, e)))
print('rust rtlib cases', len(exp), 'got', len(got), 'mismatches', rb)

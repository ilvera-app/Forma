"""PR5 check A5 (codePointAt) vs node: z3 formula _code_point_at_k (constant k) and the printed Rust helper pr5_code_point_at (all positions)."""
import json, sys, os, struct, subprocess, re
sys.path.insert(0, (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[3].as_posix()) + '/pv4')); sys.path.insert(0, (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[3].as_posix()) + '/e2e')); os.chdir((__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[3].as_posix()) + '/pv4'))
from z3 import *
import sem, pv_pr5
C = json.load(open((__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[3].as_posix()) + '/pr5/tools/rechk/cases_b.json')))
def zs(us): return Empty(SeqSort(BitVecSort(16))) if not us else (Unit(BitVecVal(us[0], 16)) if len(us) == 1 else Concat(*[Unit(BitVecVal(x, 16)) for x in us]))
bad = 0; n = 0
for c in C:
    if c['k'] is None: continue
    v = simplify(pv_pr5._code_point_at_k(zs(c['s']), c['k'])); n += 1
    got = None if simplify(sem.JV.is_undef(v)) == True else sem._fp_py(simplify(sem.JV.n(v)))
    if got != c['out']: bad += 1; (bad < 4 and print('BAD z3', c, got))
print('z3 formula cases', n, 'mismatches', bad)
src = open((__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[3].as_posix()) + '/t4/ty1/tprint.mjs'), encoding='utf8').read(); i = src.index('pr5_code_point_at: `') + len('pr5_code_point_at: `'); helper = src[i:src.index('`', i)]
prog = helper + r'''
use std::io::BufRead;
fn main() { for line in std::io::stdin().lock().lines() { let l = line.unwrap(); let p: Vec<&str> = l.split(' ').collect();
  let s: Vec<u16> = if p[1].is_empty() { vec![] } else { p[1].split(',').map(|x| x.parse().unwrap()).collect() };
  let x = f64::from_bits(u64::from_str_radix(p[0], 16).unwrap());
  match pr5_code_point_at(&s, x) { None => println!("u"), Some(v) => println!("{}", v) } }
  let (a, b, z, nz) = (Some(f64::NAN), Some(f64::NAN), Some(0.0_f64), Some(-0.0_f64)); eprintln!("A6 nan==nan {} 0==-0 {} none==some {}", a == b, z == nz, None::<f64> == z); }
'''
open((__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[3].as_posix()) + '/pr5/tmp/chk_b.rs'), 'w').write(prog)
subprocess.run(['rustc', '-O', '-o', (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[3].as_posix()) + '/pr5/tmp/chk_b.exe'), (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[3].as_posix()) + '/pr5/tmp/chk_b.rs')], check=True)
p = subprocess.run([(__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[3].as_posix()) + '/pr5/tmp/chk_b.exe')], input='\n'.join('%s %s' % (c['p'], ','.join(map(str, c['s']))) for c in C) + '\n', capture_output=True, text=True)
got = p.stdout.splitlines(); rb = 0
for g, c in zip(got, C):
    e = 'u' if c['out'] is None else str(float(c['out']))
    if g != e and not (c['out'] is not None and float(g) == c['out']): rb += 1; (rb < 4 and print('BAD rust', c, g))
print('rust helper cases', len(C), 'got', len(got), 'mismatches', rb); print(p.stderr.strip())

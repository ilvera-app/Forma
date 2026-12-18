"""PR4 demo: does the Rust model treat v.to_vec() as a copy? Runs the pv4 Rust engine on a 3-item input.
usage: python clone_alias.py   (env PR4_OFF=1 = old pv4 behaviour)"""
import sys, os
sys.path.insert(0, (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/pv4')); sys.path.insert(1, (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/e2e'))
sys.setrecursionlimit(100000)
os.chdir((__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/pv4'))
import pv_t4helpers; pv_t4helpers.install()
import rust3, engine
from sem import *
from engine import H
src = """use rtlib::*;
pub fn f(a: &[f64]) -> Vec<f64> {
    let mut b: Vec<f64> = a.to_vec();
    b.push(1.0_f64);
    a.to_vec()
}
#[allow(dead_code)] #[derive(Debug, Clone)] enum J {}
"""
P = rust3.parse3(src)
def build(st): return [st.alloc(H('arr', items=[JV.num(dbl(5.0)), JV.num(dbl(6.0)), JV.num(dbl(7.0))]))]
R, _, _ = rust3.rust3_run(src, None, parsed=P, build=build)
for pc, k, sn in R['paths']:
    print('PR4_OFF' if os.environ.get('PR4_OFF') == '1' else 'PR4_ON', k, 'result length', len(sn[1]) if sn[0] == 'arr' else sn)

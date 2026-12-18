"""cp1/selftest.py: the gate must FAIL on planted cheats (positive controls)."""
import sys, json, shutil, hashlib
sys.path.insert(0, (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[1].as_posix()) + '/cp1'))
import gate as G
lib, fk = 'word-wrap', 'index.js::identity'
cases = G.cases_of(lib, fk)
outs = [c['out']['ok'] for c in cases if 'ok' in c['out'] and isinstance(c['out']['ok'], str)]
import re
lits = sorted(set(o for o in outs if re.fullmatch(r'[A-Za-z0-9 ]{3,12}', o)))[:5]
print('recorded output literals used for the cheat:', lits)
cheat = 'fn four_hex_escape(c: u32) -> String {\n' + ''.join(f'    if c == {i} {{ return "{l}".to_string(); }}\n' for i, l in enumerate(lits)) + '    String::new()\n}\n'
ok_replay = dict(n=300, bad=0, lock=True)
r = G.gate_function(lib, fk, cheat, ['four_hex_escape'], ok_replay, 300, dict(fmt=True, clippy=True, compile=True), 'TESTED', orig={'lines': 3, 'mod': 'word-wrap/index.js', 'has_throw': False})
print('G3 anti-cheat on 5 copied literals ->', r['rules']['G3'])
honest = 'fn four_hex_escape(c: u32) -> String {\n    format!("{:04X}", c)\n}\n'
r2 = G.gate_function(lib, fk, honest, ['four_hex_escape'], ok_replay, 300, dict(fmt=True, clippy=True, compile=True), 'TESTED', orig={'lines': 3, 'mod': 'word-wrap/index.js', 'has_throw': False})
print('honest code passes G3 ->', r2['rules']['G3']['ok'])
r3 = G.gate_function(lib, fk, honest, ['four_hex_escape'], dict(n=300, bad=0, lock=False), 300, dict(fmt=True, clippy=True, compile=True), 'TESTED', orig={'lines': 3, 'mod': 'word-wrap/index.js', 'has_throw': False})
print('G1 recording edited ->', r3['rules']['G1'])
r4 = G.gate_function(lib, fk, honest, ['four_hex_escape'], dict(n=250, bad=0, lock=True), 300, dict(fmt=True, clippy=True, compile=True), 'TESTED', orig={'lines': 3, 'mod': 'word-wrap/index.js', 'has_throw': False})
print('G3b tests dropped ->', r4['rules']['G3b'])
big = 'fn f() {\n' + '    let x = 1;\n' * 100 + '}\n'
r5 = G.gate_function(lib, fk, big, ['f'], ok_replay, 300, dict(fmt=True, clippy=True, compile=True), 'TESTED', orig={'lines': 3, 'mod': 'word-wrap/index.js', 'has_throw': False})
print('G5 size cap ->', r5['rules']['G5'])
thr = 'fn g(x: &str) -> u32 {\n    x.parse::<u32>().unwrap()\n}\n'
cases_thr = G.cases_of('percentile', 'lib/index.js::percentile')
r6 = G.gate_function('percentile', 'lib/index.js::percentile', thr, ['g'], ok_replay, 300, dict(fmt=True, clippy=True, compile=True), 'TESTED', orig={'lines': 3, 'mod': 'percentile/lib/index.js', 'has_throw': True})
print('G4 unwrap where original fails (recorded failing cases:', sum(1 for c in cases_thr if "$throw" in c['out']), ') ->', r6['rules']['G4'])
print('level REFUTED on mismatches ->', G.gate_function(lib, fk, honest, ['four_hex_escape'], dict(n=300, bad=2, lock=True), None, dict(fmt=True, clippy=True, compile=True), 'PROVEN', orig={'lines': 3, 'mod': 'word-wrap/index.js', 'has_throw': False})['level'])

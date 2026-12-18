// T3 build: printed file -> cargo clippy --fix (x2) -> rustfmt -> rustc -D warnings -> clippy -D warnings -> rustfmt --check.  Idle priority (low CPU), one process at a time.
import { spawnSync } from 'node:child_process';
import { writeFileSync, copyFileSync, readFileSync, mkdirSync, existsSync } from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import { TY } from './common.mjs';
const FIX = path.resolve(TY, '../scratch/fixproj').split(path.sep).join('/'); const TARGET = path.resolve(TY, '../scratch/target').split(path.sep).join('/');
mkdirSync(FIX + '/src', { recursive: true });
if (!existsSync(FIX + '/Cargo.toml')) writeFileSync(FIX + '/Cargo.toml', '[package]\nname = "fixproj"\nversion = "0.1.0"\nedition = "2021"\n[[bin]]\nname = "fixproj"\npath = "src/main.rs"\n');
const env = { ...process.env, CARGO_TARGET_DIR: TARGET, CARGO_BUILD_JOBS: '2', OMP_NUM_THREADS: '2' };
const run = (cmd, args, o = {}) => { const r = spawnSync(cmd, args, { encoding: 'utf8', env, maxBuffer: 1 << 26, ...o }); try { if (r.pid) os.setPriority(r.pid, os.constants.priority.PRIORITY_LOW); } catch { } return r; };
const first = (s) => (String(s).match(/(error|warning)(\[[\w:]+\])?: [^\n]*/) || [''])[0].slice(0, 160);
export function buildFile(base, { clippy = true, fix = true } = {}) {
  const out = { fmt: false, clippy: null, rustc: null };
  if (fix) {
    copyFileSync(base + '.rs', FIX + '/src/main.rs');
    for (let pass = 0; pass < 2; pass++) run('cargo', ['clippy', '--fix', '--allow-no-vcs', '--allow-dirty', '--bin', 'fixproj', '--manifest-path', FIX + '/Cargo.toml', '--quiet']);
    copyFileSync(FIX + '/src/main.rs', base + '.rs');
  }
  run('rustfmt', ['--edition', '2021', base + '.rs']);
  const cp = run('rustc', ['--edition', '2021', '-D', 'warnings', '-C', 'opt-level=1', base + '.rs', '-o', base + '.exe']);
  if (cp.status !== 0) { out.rustc = first(cp.stderr) || 'rustc failed'; return out; }
  out.rustc = 'ok';
  const f = run('rustfmt', ['--check', '--edition', '2021', base + '.rs']); out.fmt = f.status === 0;
  if (clippy) { const cl = run('clippy-driver', ['--edition', '2021', '--crate-type', 'bin', '-D', 'warnings', base + '.rs', '-o', base + '.clippy.exe']); out.clippy = cl.status === 0 ? 'clean' : first(cl.stderr) || 'failed'; }
  return out;
}

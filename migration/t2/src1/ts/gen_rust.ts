// src1/ts/gen_rust.ts: write one Rust crate per library: rust/lib_<name>/{Cargo.toml, src/lib.rs, src/main.rs}; out/print_<lib>.json = what printed / could not
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { LIBS } from './real.ts';
import { printUnit, snake } from './print_rs.ts';
const only = process.argv[2];
const members: string[] = [];
for (const lib of LIBS) {
  if (only && lib.name !== only) continue;
  const L = JSON.parse(readFileSync(`out/lift_${lib.name}.json`, 'utf8'));
  const crate = 'lib_' + lib.name.replace(/[^a-z0-9]/gi, '_').toLowerCase();
  const dir = `rust/${crate}/src`; mkdirSync(dir, { recursive: true });
  const parts: string[] = []; const table: [string, string][] = []; const result: any = { lib: lib.name, crate, fns: {} };
  L.units.forEach((u: any, k: number) => {
    const m = 'u' + k;
    const r = printUnit(lib.name, u, new Set(), m);
    parts.push(`pub mod ${m} {\n#![allow(unused_assignments, unused_mut, unused_variables, unused_parens, unused_braces)]\nuse jsrt::*;\nuse std::cell::RefCell;\n${r.code}\n}`);
    for (const inv of L.inv) if (u.files.includes(inv.file)) {
      if (r.ok[inv.name]) table.push([inv.file + '::' + inv.name, `${m}::${r.ok[inv.name]}`]);
      result.fns[inv.file + '::' + inv.name] = { printed: !!r.ok[inv.name], why: r.cant[inv.name] ?? (inv.lifted ? null : 'not lifted: ' + inv.why), unit: m, name: r.ok[inv.name] };
    }
  });
  writeFileSync(`${dir}/lib.rs`, parts.join('\n\n') + '\n');
  const inits = L.units.map((_: any, k: number) => `    let _ = u${k}::init();`).join('\n');
  writeFileSync(`${dir}/main.rs`, `use ${crate}::*;\nuse jsrt::harness::{run, Fun};\n\nfn init_all() {\n    jsrt::reset_random();\n${inits}\n}\n\nfn main() {\n    let path = std::env::args().nth(1).expect("cases file");\n    let fns: Vec<(&str, Fun)> = vec![\n${table.map(([k, f]) => `        ("${k}", ${f} as Fun),`).join('\n')}\n    ];\n    run(&path, &fns, init_all);\n}\n`);
  writeFileSync(`rust/${crate}/Cargo.toml`, `[package]\nname = "${crate}"\nversion = "0.1.0"\nedition = "2021"\n\n[dependencies]\njsrt = { path = "../jsrt" }\n\n[lib]\npath = "src/lib.rs"\n\n[[bin]]\nname = "${crate}_check"\npath = "src/main.rs"\n`);
  writeFileSync(`out/print_${lib.name}.json`, JSON.stringify(result));
  members.push(crate);
  console.log(lib.name, 'printed', Object.values(result.fns).filter((f: any) => f.printed).length + '/' + Object.keys(result.fns).length);
}
if (!only) writeFileSync('rust/Cargo.toml', `[workspace]\nresolver = "2"\nmembers = ["jsrt", "percentile_typed", ${members.map(m => `"${m}"`).join(', ')}]\n\n[profile.release]\nopt-level = 2\n`);

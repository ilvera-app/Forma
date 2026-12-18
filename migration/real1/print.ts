// real1/print.ts: PRINT every rebuilt program (core object) to Python and JavaScript. Calls to rebuilt library functions stay calls.
import { writeFileSync, readFileSync } from 'node:fs';
import { loadRows, printExpr, PY_HEAD, PrintCant, HERE } from './lib.ts';
import type { E } from './lib.ts';

const built: any[] = JSON.parse(readFileSync((process.env.BUILT ?? HERE + '/out/built_0.json'), 'utf8'));
const rows = loadRows(); const byId = new Map(rows.map(r => [r.id, r]));
let py = PY_HEAD, js = '';
const printCant: { id: number; why: string }[] = []; const ok: number[] = [];
for (const b of built) {
  if (b.status !== 'built') continue;
  const r = byId.get(b.id)!; const names = r.sig.map((_: string, i: number) => 'p' + i);
  try {
    const pe = printExpr(b.e as E, 'py'), je = printExpr(b.e as E, 'js');
    py += `def f${b.id}(${names.join(', ')}):\n    return ${pe}\n`;
    js += `function f${b.id}(${names.join(', ')}) { return ${je}; }\n`;
    ok.push(b.id);
  } catch (e: any) { if (e instanceof PrintCant) printCant.push({ id: b.id, why: e.message }); else throw e; }
}
py += `
def fmt(v, isbool):
    if isbool: return "t" if v else "f"
    if v != v: return "NaN"
    return struct.pack(">d", v).hex()
def dec(h, isbool):
    return bool(int(h)) if isbool else struct.unpack(">d", bytes.fromhex(h))[0]
F = {${ok.map(i => `${i}: f${i}`).join(', ')}}
BOOLRET = {${ok.map(i => `${i}: ${built.find(b => b.id === i).ret === 'bool' ? 'True' : 'False'}`).join(', ')}}
PT = {${ok.map(i => `${i}: [${byId.get(i)!.sig.map((t: string) => t === 'boolean' ? 'True' : 'False').join(', ')}]`).join(', ')}}
if __name__ == "__main__":
    for line in sys.stdin:
        p = line.split()
        k = int(p[0]); a = [dec(h, b) for h, b in zip(p[1:], PT[k])]
        print(fmt(F[k](*a), BOOLRET[k]))
`;
js += `\nmodule.exports = { ${ok.map(i => `f${i}`).join(', ')} };\n`;
writeFileSync(HERE + '/out/rebuilt.py', py); writeFileSync(HERE + '/out/rebuilt.js', js);
writeFileSync(HERE + '/out/print_cant.json', JSON.stringify(printCant));
console.log('printed', ok.length, 'functions; print cant', printCant.length);

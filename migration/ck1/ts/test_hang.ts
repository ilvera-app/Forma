// P1 test: the real toMaxLen(input, Infinity) never ends. Under the time limit it must give a HangError (not a crash, not a freeze), and the process must go on.
import { getFn, timed } from './lib.ts';
const f = getFn('fill-range', 'index.js', 'toMaxLen')!; const g = timed(f);
const t0 = Date.now(); let r1 = 'no error';
try { g('5', Infinity); } catch (e: any) { r1 = e.name + ': ' + e.message; }
const t1 = Date.now() - t0;
const ok = g('5', 3);   // still works after the hang
const t2 = Date.now(); let r3 = 'no error'; try { g('', 1e12); } catch (e: any) { r3 = e.name; }
console.log(JSON.stringify({ hang_call: r1, ms: t1, after_hang_call_result: ok, huge_maxLength: r3, ms2: Date.now() - t2 }));
const p = getFn('fill-range', 'index.js', 'toMaxLen'); // ensure process alive
console.log('process alive: true');

// all strings up to length L over alphabet A (UTF-16 units); writes in.txt (units) and want.txt (node parseInt(s,10) bits)
import { writeFileSync } from 'node:fs';
const A = ['0','1','5','9','a','f','x','X','-','+',' ','\t',' ','﻿','.','e','٠','１'].map(c => c.charCodeAt(0));
const L = +process.argv[2] || 4; const ins = [], want = [];
const hex = (x) => { if (Number.isNaN(x)) return '7ff8000000000000'; const b = new DataView(new ArrayBuffer(8)); b.setFloat64(0, x); return b.getBigUint64(0).toString(16).padStart(16, '0'); };
function rec(p) { ins.push(p.join(',')); want.push(hex(parseInt(String.fromCharCode(...p), 10))); if (p.length < L) for (const c of A) rec([...p, c]); }
rec([]);
// long digit strings (precision path), 1..25 digits
for (let n = 1; n <= 25; n++) for (const d of ['9', '1', '7']) { const s = d.repeat(n); ins.push([...s].map(c => c.charCodeAt(0)).join(',')); want.push(hex(parseInt(s, 10))); }
writeFileSync('in.txt', ins.join('\n') + '\n'); writeFileSync('want.txt', want.join('\n') + '\n'); console.log('cases', ins.length);

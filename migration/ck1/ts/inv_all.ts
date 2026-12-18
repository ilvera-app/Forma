import { LIBS, inventory } from './lib.ts';
for (const l of Object.keys(LIBS)) { try { const inv = inventory(l); console.log(l, inv.length, inv.map(f => f.name + (f.exported ? '*' : '') + '/' + f.params.length).join(' ')); } catch (e: any) { console.log(l, 'ERR', String(e.message).slice(0, 80)); } }

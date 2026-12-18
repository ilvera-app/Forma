// run the REAL module source (exports stripped) in node and print the final content of a module-level typed array. usage: node tables.mjs FILE NAME
import { readFileSync } from 'node:fs';
import vm from 'node:vm';
const [file, name] = process.argv.slice(2);
let src = readFileSync(file, 'utf8').replace(/^export\s+(default\s+)?/gm, '');
src += `\n;globalThis.__T = Array.from(${name});`;
const ctx = vm.createContext({ console });
vm.runInContext(src, ctx, { timeout: 5000 });
console.log(JSON.stringify(ctx.__T));

// e2e/js/recinfo.mjs <lib>: lock check + case counts per function of the locked cp1 recording (reused, never re-recorded)
import { loadRecording, verifyLock } from './replay.mjs';
const lib = process.argv[2];
const lock = verifyLock(lib); const R = loadRecording(lib); const counts = {};
for (const [k, v] of R.byFn) counts[k] = v.length;
console.log(JSON.stringify({ lock, counts }));

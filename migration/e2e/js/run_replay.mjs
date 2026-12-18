// e2e/js/run_replay.mjs <tasks.json> <out.json>   tasks: {lib, tasks:[{fn, kind:'ty1'|'dyn', exe, crate, types, ret, throws}]}
// Replays recorded cases (cp1 recording, locked) against each candidate. Writes {lock, results:{fn:{n,bad,skipped,mismatches,candidate}}}
import { readFileSync, writeFileSync } from 'node:fs';
import { loadRecording, verifyLock, replayTy1, replaySrc1 } from './replay.mjs';
const T = JSON.parse(readFileSync(process.argv[2], 'utf8'));
const lock = verifyLock(T.lib); const R = loadRecording(T.lib); const res = {};
for (const t of T.tasks) {
  const cases = R.byFn.get(t.fn) || [];
  let r;
  try {
    r = t.kind === 'ty1' ? replayTy1(T.lib, t.fn, t.exe, t.types, t.ret, !!t.throws, cases) : replaySrc1(T.lib, t.crate, t.fn, cases, { exe: t.exe });
  } catch (e) { r = { n: 0, bad: 0, skipped: {}, mismatches: [], candidate: 'error:' + String(e).slice(0, 120) }; }
  res[t.fn] = { recorded: cases.length, ...r, mismatches: (r.mismatches || []).slice(0, 6) };
}
writeFileSync(process.argv[3], JSON.stringify({ lock, results: res }));

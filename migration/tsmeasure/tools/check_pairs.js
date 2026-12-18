'use strict';
// Re-run the analyzer on specific hand-labelled pairs: node check_pairs.js
const ts = require('typescript'); const fs = require('fs'); const path = require('path');
const fp = require('./footprint.js');
const want = [
  ['swr','src/subscription/index.ts',56,'#40 closure uses set'],
  ['zod','packages/zod/src/v4/core/parse.ts',252,'#59 closure uses parseAsync'],
  ['trpc','packages/server/src/observable/operators.ts',125,'#49 add(); startIfNeeded()'],
  ['trpc','packages/server/src/unstable-core-do-not-import/stream/utils/mergeAsyncIterables.ts',49,'#18 cleanup(); iterator.return'],
  ['trpc','www/src/components/sponsors/jelly.ts',457,'#30 regrow(); schedule()'],
  ['trpc','packages/server/src/unstable-core-do-not-import/stream/jsonl.ts',518,'#7 terminalState; close()'],
  ['trpc','packages/openapi/src/generate.ts',1297,'#14 unionMembers def; describe()'],
  ['zod','packages/zod/src/v4/core/compile.ts',1287,'#25 if(catchall) ..; newVar(ctx)'],
  ['zod','packages/zod/src/v4/classic/schemas.ts',1899,'#37 _ensureDefaultMemoizer(); init'],
  ['trpc','www/src/twoslash-hovers.ts',226,'#34 hoverAt; if(open)'],
  ['trpc','www/src/demos/kit/backend.ts',271,'#12 network.end; observer.next'],
];
for (const [repo, rel, line, note] of want) {
  const f = path.join('..', 'repos', repo, rel);
  if (!fs.existsSync(f)) { console.log('missing', f); continue; }
  const sf = ts.createSourceFile(f, fs.readFileSync(f, 'utf8'), ts.ScriptTarget.Latest, true);
  const out = [];
  fp.forEachBlock(sf, (block, ctx, kind) => {
    if (kind !== 'fn-body') return;
    const st = [...block.statements];
    const res = fp.analyzeBlock(st, ctx);
    for (const p of res.MID.pairs) {
      const l = sf.getLineAndCharacterOfPosition(st[p.i].getStart(sf)).line + 1;
      if (l !== line) continue;
      const b = st[p.j].getText(sf).replace(/\s+/g, ' ').slice(0, 48);
      out.push(`   ${res.OPT.pairs.find(q=>q.i===p.i&&q.j===p.j).r.label}/${p.r.label}/${res.PES.pairs.find(q=>q.i===p.i&&q.j===p.j).r.label} (OPT/MID/PES)  B: ${b}`);
    }
  });
  console.log(note + '\n' + (out.slice(0, 4).join('\n') || '   (no pair found at that line)'));
}

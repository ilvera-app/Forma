'use strict';
// Z8 first measurement: for each real commit, which functions changed, and could the number slice (lifter) express them?
const ts = require('typescript');
const { execFileSync } = require('child_process');
const path = require('path');
const { lift, Cant } = require((process.env.FORMA_MIGRATION_ROOT + '/model/liftlib.js'));
const repos = process.argv.slice(2);
const git = (repo, args) => execFileSync('git', ['-C', repo, ...args], { encoding: 'utf8', maxBuffer: 1 << 28, stdio: ['ignore', 'pipe', 'ignore'] });
const isSrc = f => /\.(ts|tsx)$/.test(f) && !/\.d\.ts$/.test(f) && !/(test|spec|__tests__|node_modules|\.test\.|\.spec\.)/i.test(f);
function fnsOf(text, fname) {
  const sf = ts.createSourceFile(fname, text, ts.ScriptTarget.Latest, true);
  const out = new Map();
  const add = (name, node) => { let n = name, i = 1; while (out.has(n)) n = name + '#' + (++i); out.set(n, node); };
  const visit = (n, scope) => {
    if (ts.isFunctionDeclaration(n) && n.name) add(scope + n.name.text, n);
    else if (ts.isVariableStatement(n)) {
      for (const d of n.declarationList.declarations)
        if (ts.isIdentifier(d.name) && d.initializer && (ts.isArrowFunction(d.initializer) || ts.isFunctionExpression(d.initializer))) add(scope + d.name.text, d.initializer);
    } else if (ts.isClassDeclaration(n) && n.name) {
      n.members.forEach(m => { if (ts.isMethodDeclaration(m) && ts.isIdentifier(m.name)) add(n.name.text + '.' + m.name.text, m); });
    }
    if (ts.isSourceFile(n) || ts.isModuleBlock(n)) ts.forEachChild(n, c => visit(c, scope));
  };
  visit(sf, '');
  return { sf, fns: out };
}
const why = {};
const liftable = (node, sf) => { try { lift(node, sf, []); return true; } catch (e) { const m = String(e.message).replace(/'[^']*'/g, "'_'").replace(/\b\d+\b/g, 'N').slice(0, 50); why[m] = (why[m] || 0) + 1; return false; } };
let total = { commits: 0, srcCommits: 0, fnCommits: 0, anyLift: 0, allLift: 0, nonFnOnly: 0, changedFns: 0, changedLift: 0, mixed: 0 };
const perRepo = {};
for (const repo of repos) {
  const name = path.basename(repo);
  const R = perRepo[name] = { commits: 0, srcCommits: 0, fnCommits: 0, anyLift: 0, allLift: 0, nonFnOnly: 0, changedFns: 0, changedLift: 0 };
  let log; try { log = git(repo, ['log', '--no-merges', '--format=%H', '-n', '600']).trim().split('\n'); } catch (e) { continue; }
  for (const h of log) {
    let files;
    try { files = git(repo, ['diff-tree', '--no-commit-id', '--name-status', '-r', '-M', h + '^!']).trim().split('\n').filter(Boolean).map(l => l.split('\t')); } catch (e) { continue; }
    if (!files.length) continue;
    R.commits++;
    const src = files.filter(f => isSrc(f[f.length - 1]));
    if (!src.length) continue;
    R.srcCommits++;
    let changed = 0, lifted = 0, nonFn = false;
    for (const f of src) {
      const st = f[0][0], file = f[f.length - 1], old = f.length > 2 ? f[1] : file;
      let before = '', after = '';
      try { if (st !== 'A') before = git(repo, ['show', h + '^:' + old]); } catch (e) {}
      try { if (st !== 'D') after = git(repo, ['show', h + ':' + file]); } catch (e) {}
      const A = fnsOf(before, old), B = fnsOf(after, file);
      let fnChangeInFile = false;
      for (const [nm, node] of B.fns) {
        const o = A.fns.get(nm);
        const tb = node.getText(B.sf), to = o ? o.getText(A.sf) : null;
        if (tb !== to) { fnChangeInFile = true; changed++; if (liftable(node, B.sf) && (!o || liftable(o, A.sf))) lifted++; }
      }
      for (const [nm, o] of A.fns) if (!B.fns.has(nm)) { fnChangeInFile = true; changed++; }
      if (!fnChangeInFile && before !== after) nonFn = true;
    }
    if (changed === 0) { if (nonFn) R.nonFnOnly++; continue; }
    R.fnCommits++; R.changedFns += changed; R.changedLift += lifted;
    if (lifted > 0) R.anyLift++;
    if (lifted === changed && !nonFn) R.allLift++;
  }
  for (const k of Object.keys(R)) total[k] = (total[k] || 0) + R[k];
}
const top = Object.entries(why).sort((a, b) => b[1] - a[1]).slice(0, 14);
console.log(JSON.stringify({ perRepo, total, top }, null, 1));

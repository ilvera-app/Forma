// Real-repo speed ceiling.
// Build the tree of a repo: folders -> files -> syntax nodes.
// Generating it top-down: every node is decided by ONE proposal; a node with exactly one child is
// decided together with that child (no extra step). A node's children can start once it is done.
// If a proposal succeeds with chance p, a node needs a random number of tries (1 + geometric).
// Sequential rounds = the longest chain of tries from the root to any leaf.
// Compare with a token-by-token model: one step per token.
const ts = require('typescript');
const fs = require('fs');
const path = require('path');

function listFiles(dir, out = []) {
  for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
    if (e.name.startsWith('.') || e.name === 'node_modules' || e.name === 'dist' || e.name === 'build') continue;
    const p = path.join(dir, e.name);
    if (e.isDirectory()) {
      if (/^(__tests__|tests?|test-d|benchmarks?|examples?|e2e|fixtures?)$/i.test(e.name)) continue;
      listFiles(p, out);
    } else if (/\.(ts|tsx)$/.test(e.name) && !/\.d\.ts$/.test(e.name) && !/\.(test|spec|bench)\.tsx?$/.test(e.name)) out.push(p);
  }
  return out;
}
function countTokens(text, isTsx) {
  const sc = ts.createScanner(ts.ScriptTarget.Latest, true, isTsx ? ts.LanguageVariant.JSX : ts.LanguageVariant.Standard, text);
  let n = 0;
  for (let k = sc.scan(); k !== ts.SyntaxKind.EndOfFileToken; k = sc.scan()) n++;
  return n;
}

let seed = 99;
const rnd = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return (seed + 0.5) / 4294967296; };

function buildTree(repo) {
  const files = listFiles(repo);
  const parent = [-1];            // node 0 = repo root
  const kids = [0];
  const dirNode = new Map([['', 0]]);
  let tokens = 0;
  const add = (par) => { parent.push(par); kids.push(0); kids[par]++; return parent.length - 1; };
  for (const f of files) {
    const rel = path.relative(repo, f);
    const parts = rel.split(path.sep);
    let cur = '', curNode = 0;
    for (let i = 0; i < parts.length - 1; i++) {
      cur = cur ? cur + '/' + parts[i] : parts[i];
      if (!dirNode.has(cur)) dirNode.set(cur, add(curNode));
      curNode = dirNode.get(cur);
    }
    const text = fs.readFileSync(f, 'utf8');
    const isTsx = f.endsWith('.tsx');
    tokens += countTokens(text, isTsx);
    const sf = ts.createSourceFile(f, text, ts.ScriptTarget.Latest, true, isTsx ? ts.ScriptKind.TSX : ts.ScriptKind.TS);
    const fileNode = add(curNode);
    const stack = [[sf, fileNode]];
    while (stack.length) {
      const [n, id] = stack.pop();
      ts.forEachChild(n, c => { stack.push([c, add(id)]); });
    }
  }
  return { parent, kids, tokens, files: files.length };
}

function simulate(tree, p) {
  const { parent, kids } = tree;
  const n = parent.length;
  const finish = new Float64Array(n);
  let best = 0;
  for (let i = 0; i < n; i++) {
    let cost = 0;
    if (kids[i] !== 1) {
      cost = 1;
      if (p < 1) cost = 1 + Math.floor(Math.log(rnd()) / Math.log(1 - p));
    }
    finish[i] = (i === 0 ? 0 : finish[parent[i]]) + cost;
    if (finish[i] > best) best = finish[i];
  }
  return best;
}

const PS = [1, 0.999, 0.99, 0.95, 0.9, 0.8, 0.7, 0.5];
console.log('repo         files  tokens   nodes   fan-out>8   rounds(p=1)  peak parallel   | steps-in-a-row speedup vs one-token-at-a-time, by proposal success chance p');
console.log(' '.repeat(100) + PS.map(p => ('p=' + p).padStart(9)).join(''));
const all = { tokens: 0, rounds: PS.map(() => 0) };
for (const repo of process.argv.slice(2)) {
  const t = buildTree(repo);
  // peak parallelism at p=1: how many nodes finish in the same round
  const n = t.parent.length;
  const fin = new Int32Array(n);
  let maxR = 0;
  for (let i = 0; i < n; i++) { fin[i] = (i === 0 ? 0 : fin[t.parent[i]]) + (t.kids[i] !== 1 ? 1 : 0); if (fin[i] > maxR) maxR = fin[i]; }
  const width = new Int32Array(maxR + 2);
  for (let i = 0; i < n; i++) if (t.kids[i] !== 1) width[fin[i]]++;
  const peak = Math.max(...width);
  let big = 0; for (let i = 0; i < n; i++) if (t.kids[i] > 8) big++;
  const speed = PS.map((p, k) => {
    const reps = p === 1 ? 1 : 5;
    let s = 0; for (let r = 0; r < reps; r++) s += simulate(t, p);
    const rounds = s / reps; all.rounds[k] += rounds;
    return t.tokens / rounds;
  });
  all.tokens += t.tokens;
  console.log(
    path.basename(repo).padEnd(11) + String(t.files).padStart(6) + String(t.tokens).padStart(8) + String(n).padStart(8) +
    String(big).padStart(10) + String(maxR).padStart(13) + String(peak).padStart(15) + '   |' +
    speed.map(x => (x >= 100 ? Math.round(x) : x.toFixed(1)).toString().padStart(9)).join(''));
}

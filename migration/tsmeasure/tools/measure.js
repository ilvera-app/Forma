// Measure size vs syntax-tree depth for TypeScript source files.
// Usage: node measure.js <repoDir> [<repoDir> ...]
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
    } else if (/\.(ts|tsx)$/.test(e.name) && !/\.d\.ts$/.test(e.name) && !/\.(test|spec|bench)\.tsx?$/.test(e.name)) {
      out.push(p);
    }
  }
  return out;
}

function countTokens(text, isTsx) {
  const scanner = ts.createScanner(ts.ScriptTarget.Latest, true, isTsx ? ts.LanguageVariant.JSX : ts.LanguageVariant.Standard, text);
  let n = 0, ids = 0;
  for (let k = scanner.scan(); k !== ts.SyntaxKind.EndOfFileToken; k = scanner.scan()) {
    n++;
    if (k === ts.SyntaxKind.Identifier) ids++;
  }
  return { n, ids };
}

// depth: raw syntax-node depth. cdepth: depth after merging single-child chains
// (a cheap stand-in for "one generation step can emit a small fragment").
function analyze(node) {
  const kids = [];
  ts.forEachChild(node, c => { kids.push(c); });
  let nodes = 1, depth = 1, cdepth = 1;
  if (kids.length) {
    let md = 0, mcd = 0;
    for (const k of kids) {
      const r = analyze(k);
      nodes += r.nodes;
      md = Math.max(md, r.depth);
      mcd = Math.max(mcd, r.cdepth);
    }
    depth = 1 + md;
    cdepth = (kids.length === 1 ? 0 : 1) + mcd;
  }
  return { nodes, depth, cdepth };
}

function isFunctionLike(n) {
  return ts.isFunctionDeclaration(n) || ts.isMethodDeclaration(n) || ts.isArrowFunction(n) ||
    ts.isFunctionExpression(n) || ts.isConstructorDeclaration(n) || ts.isGetAccessor(n) || ts.isSetAccessor(n);
}

const rows = [], funcs = [], repoStats = [];
for (const repo of process.argv.slice(2)) {
  const files = listFiles(repo);
  let repoTokens = 0, repoMaxFileDepth = 0, repoMaxDirDepth = 0, repoIds = 0;
  for (const f of files) {
    const text = fs.readFileSync(f, 'utf8');
    const isTsx = f.endsWith('.tsx');
    const sf = ts.createSourceFile(f, text, ts.ScriptTarget.Latest, true, isTsx ? ts.ScriptKind.TSX : ts.ScriptKind.TS);
    const { n, ids } = countTokens(text, isTsx);
    const a = analyze(sf);
    const dirDepth = path.relative(repo, f).split(path.sep).length;
    rows.push({ repo: path.basename(repo), file: path.relative(repo, f), tokens: n, ids, nodes: a.nodes, depth: a.depth, cdepth: a.cdepth });
    repoTokens += n; repoIds += ids;
    repoMaxFileDepth = Math.max(repoMaxFileDepth, a.cdepth);
    repoMaxDirDepth = Math.max(repoMaxDirDepth, dirDepth);
    const visit = (node) => {
      if (isFunctionLike(node) && node.body && ts.isBlock(node.body)) {
        const r = analyze(node);
        const t = countTokens(text.slice(node.getStart(sf), node.end), isTsx).n;
        funcs.push({ tokens: t, depth: r.depth, cdepth: r.cdepth });
      }
      ts.forEachChild(node, visit);
    };
    visit(sf);
  }
  repoStats.push({ repo: path.basename(repo), files: files.length, tokens: repoTokens, idShare: repoIds / repoTokens,
    treeDepthWholeRepo: repoMaxDirDepth + repoMaxFileDepth });
}

const q = (arr, p) => { const s = [...arr].sort((a, b) => a - b); return s[Math.min(s.length - 1, Math.floor(p * s.length))]; };
function bucketTable(items, label) {
  const buckets = [[0, 100], [100, 300], [300, 1000], [1000, 3000], [3000, 10000], [10000, 1e9]];
  console.log(`\n${label}: tokens bucket | count | median tokens | median raw depth | median merged depth | p95 merged depth`);
  for (const [lo, hi] of buckets) {
    const b = items.filter(r => r.tokens >= lo && r.tokens < hi);
    if (!b.length) continue;
    console.log(`${lo}-${hi === 1e9 ? 'inf' : hi} | ${b.length} | ${q(b.map(r => r.tokens), 0.5)} | ${q(b.map(r => r.depth), 0.5)} | ${q(b.map(r => r.cdepth), 0.5)} | ${q(b.map(r => r.cdepth), 0.95)}`);
  }
}

console.log('Per repo:');
for (const r of repoStats) console.log(JSON.stringify(r));
bucketTable(rows, 'Files');
bucketTable(funcs, 'Functions');
const tot = rows.reduce((s, r) => s + r.tokens, 0), totIds = rows.reduce((s, r) => s + r.ids, 0);
console.log(`\nTotal files ${rows.length}, functions ${funcs.length}, tokens ${tot}, identifier share ${(totIds / tot).toFixed(3)}`);
console.log(`Node count / token count ratio: ${(rows.reduce((s, r) => s + r.nodes, 0) / tot).toFixed(2)}`);
const big = rows.sort((a, b) => b.tokens - a.tokens).slice(0, 5);
console.log('Largest files:'); for (const r of big) console.log(`${r.repo}/${r.file} tokens=${r.tokens} rawDepth=${r.depth} mergedDepth=${r.cdepth}`);

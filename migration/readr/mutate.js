'use strict';
// MUTANTS: make small wrong versions of a test module (one change each), replay each against the ORIGINAL wish file.
// A mutant is "caught" when the replay checker finds at least one mismatch (or the mutant cannot run).
// Usage: node mutate.js MODULE_PATH WISH.json OUT.json
const ts = require('typescript');
const fs = require('fs');
const path = require('path');
const os = require('os');
const { moduleFiles } = require('./sandbox.js');
const { replay } = require('./replay.js');

const K = ts.SyntaxKind;
const OPS = {
  [K.LessThanToken]: [['<=', 'offby1'], ['>', 'compare']], [K.LessThanEqualsToken]: [['<', 'offby1'], ['>=', 'compare']],
  [K.GreaterThanToken]: [['>=', 'offby1'], ['<', 'compare']], [K.GreaterThanEqualsToken]: [['>', 'offby1'], ['<=', 'compare']],
  [K.EqualsEqualsEqualsToken]: [['!==', 'compare']], [K.ExclamationEqualsEqualsToken]: [['===', 'compare']],
  [K.AmpersandAmpersandToken]: [['||', 'logic']], [K.BarBarToken]: [['&&', 'logic'], ['??', 'nullish']], [K.QuestionQuestionToken]: [['||', 'nullish']],
  [K.PlusToken]: [['-', 'arith']], [K.MinusToken]: [['+', 'arith']], [K.AsteriskToken]: [['/', 'arith']], [K.SlashToken]: [['*', 'arith']],
  [K.PercentToken]: [['/', 'arith']], [K.GreaterThanGreaterThanToken]: [['>>>', 'arith']], [K.GreaterThanGreaterThanGreaterThanToken]: [['>>', 'arith']],
  [K.PlusEqualsToken]: [['-=', 'arith']], [K.AmpersandToken]: [['|', 'arith']], [K.BarToken]: [['^', 'arith']],
};
const METHODS = { slice: ['substring', 'substr'], substring: ['slice'], toUpperCase: ['toLowerCase'], toLowerCase: ['toUpperCase'],
  indexOf: ['lastIndexOf'], lastIndexOf: ['indexOf'], startsWith: ['endsWith', 'includes'], endsWith: ['startsWith', 'includes'], includes: ['startsWith'],
  trim: ['trimStart', 'trimEnd'], padStart: ['padEnd'], padEnd: ['padStart'], push: ['unshift'], unshift: ['push'], pop: ['shift'], shift: ['pop'],
  some: ['every'], every: ['some'], find: ['findLast'], floor: ['ceil', 'round', 'trunc'], ceil: ['floor'], round: ['trunc', 'floor'], trunc: ['floor'],
  min: ['max'], max: ['min'], isInteger: ['isFinite'], isNaN: ['isFinite'], isFinite: ['isInteger'], replace: ['replaceAll'], toFixed: ['toPrecision'],
  sqrt: ['cbrt'], abs: ['sign'], charAt: ['at'], has: ['delete'], isSafeInteger: ['isInteger'] };
const SURR = { codePointAt: 'charCodeAt', fromCodePoint: 'fromCharCode', charCodeAt: 'codePointAt' };

function mutationsOf(file) {
  const text = fs.readFileSync(file, 'utf8');
  const sf = ts.createSourceFile(file, text, ts.ScriptTarget.ES2022, true, ts.ScriptKind.TS);
  const out = [];
  const add = (node, repl, kind, start, end) => {
    const s = start === undefined ? node.getStart(sf) : start, e = end === undefined ? node.getEnd() : end;
    out.push({ file, start: s, end: e, repl, kind, line: sf.getLineAndCharacterOfPosition(s).line + 1, desc: text.slice(s, e).slice(0, 40) + ' -> ' + repl.slice(0, 40) });
  };
  function inType(n) { for (let p = n.parent; p; p = p.parent) if (ts.isTypeNode(p)) return true; return false; }
  function visit(n) {
    if (ts.isImportDeclaration(n) || ts.isExportDeclaration(n) || ts.isTypeAliasDeclaration(n) || ts.isInterfaceDeclaration(n)) return;
    if (ts.isTypeNode(n)) return;
    if (ts.isBinaryExpression(n) && OPS[n.operatorToken.kind]) for (const [r, k] of OPS[n.operatorToken.kind]) add(n.operatorToken, r, k);
    if (ts.isNumericLiteral(n) && !inType(n)) { const v = Number(n.text); add(n, String(v + 1), 'offby1'); add(n, String(v - 1), 'offby1'); }
    if ((ts.isStringLiteral(n) || ts.isNoSubstitutionTemplateLiteral(n)) && !inType(n) && !(n.parent && ts.isImportDeclaration(n.parent)))
      add(n, n.text.length ? JSON.stringify(n.text.slice(0, -1)) : '"x"', 'strlit');
    if (n.kind === K.TrueKeyword) add(n, 'false', 'bool'); if (n.kind === K.FalseKeyword) add(n, 'true', 'bool');
    if (ts.isPrefixUnaryExpression(n) && n.operator === K.ExclamationToken) add(n, text.slice(n.operand.getStart(sf), n.operand.getEnd()), 'logic');
    if (ts.isPropertyAccessExpression(n)) {
      const nm = n.name.text;
      for (const r of METHODS[nm] || []) add(n.name, r, ['slice', 'substring', 'toUpperCase', 'toLowerCase', 'indexOf', 'lastIndexOf', 'startsWith', 'endsWith', 'includes', 'trim', 'padStart', 'padEnd', 'replace', 'charAt'].includes(nm) ? 'strmethod' : 'method');
      if (SURR[nm]) add(n.name, SURR[nm], 'surrogate');
    }
    if (ts.isCallExpression(n) && ts.isPropertyAccessExpression(n.expression) && n.expression.expression.getText(sf) === 'Array' && n.expression.name.text === 'from' && n.arguments.length === 1)
      add(n, '(' + n.arguments[0].getText(sf) + ').split(\'\')', 'surrogate');
    if (ts.isArrayLiteralExpression(n) && n.elements.length === 1 && ts.isSpreadElement(n.elements[0]))
      add(n, '(' + n.elements[0].expression.getText(sf) + ' as any).split(\'\')', 'surrogate');
    if (ts.isForOfStatement(n)) add(n.expression, '(' + n.expression.getText(sf) + ' as any).split?.(\'\') ?? ' + n.expression.getText(sf), 'surrogate');
    if (ts.isReturnStatement(n) && n.expression) {
      let f = n.parent; while (f && !ts.isFunctionLike(f)) f = f.parent;
      if (f && f.type && f.type.getText(sf) === 'number') add(n.expression, '(' + n.expression.getText(sf) + ') + 0', 'neg0');
    }
    ts.forEachChild(n, visit);
  }
  visit(sf);
  return { text, list: out };
}

function main() {
  const [, , modPath, wishPath, outPath] = process.argv;
  const wish = JSON.parse(fs.readFileSync(wishPath, 'utf8'));
  const mod = moduleFiles(modPath);
  const isDir = fs.statSync(modPath).isDirectory();
  const results = [];
  const tmpRoot = fs.mkdtempSync(path.join(os.tmpdir(), 'readr_mut_'));
  let id = 0;
  for (const file of mod.files) {
    const { text, list } = mutationsOf(file);
    for (const m of list) {
      const dir = path.join(tmpRoot, String(id++));
      fs.mkdirSync(dir);
      for (const f of mod.files) {
        const rel = path.relative(mod.root, f); const dest = path.join(dir, rel);
        fs.mkdirSync(path.dirname(dest), { recursive: true });
        fs.writeFileSync(dest, f === file ? text.slice(0, m.start) + m.repl + text.slice(m.end) : fs.readFileSync(f, 'utf8'));
      }
      const cand = isDir ? dir : path.join(dir, path.basename(file));
      let rep, caught, err = null;
      try { rep = replay(wish, cand); caught = rep.mismatches > 0 || rep.missing > 0; }
      catch (e) { caught = true; err = String(e.message || e).slice(0, 100); }
      const per = rep ? rep.per.filter(p => p.mismatches || p.missing).map(p => p.name + '=' + (p.mismatches || 'missing')) : [];
      results.push({ module: modPath, file: path.relative(mod.root, file).replace(/\\/g, '/'), line: m.line, kind: m.kind, desc: m.desc, caught, by: per, err });
      fs.rmSync(dir, { recursive: true, force: true });
    }
  }
  fs.rmSync(tmpRoot, { recursive: true, force: true });
  fs.writeFileSync(outPath, JSON.stringify(results, null, 1));
  const c = results.filter(r => r.caught).length;
  console.log(`${modPath}: mutants ${results.length}, caught ${c}, survived ${results.length - c}`);
}
main();

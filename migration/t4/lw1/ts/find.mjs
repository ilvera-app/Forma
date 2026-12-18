import { ts } from './lift.mjs';
const K = ts.SyntaxKind;
export function findFns(sf) {
  const out = []; // {name, node}
  const add = (name, node) => out.push({ name, node });
  const isFn = n => n && (ts.isFunctionDeclaration(n) || ts.isFunctionExpression(n) || ts.isArrowFunction(n));
  const unwrap = n => { while (n && (ts.isParenthesizedExpression(n) || ts.isAsExpression(n))) n = n.expression; return n; };
  const visitTop = (n) => {
    if (ts.isFunctionDeclaration(n) && n.name) { add(n.name.text, n); return; }
    if (ts.isFunctionDeclaration(n) && !n.name) { add('default', n); return; }
    if (ts.isVariableStatement(n)) for (const d of n.declarationList.declarations) { const i = unwrap(d.initializer); if (isFn(i) && ts.isIdentifier(d.name)) add(d.name.text, i); }
    if (ts.isExpressionStatement(n) && ts.isBinaryExpression(n.expression) && n.expression.operatorToken.kind === K.EqualsToken) {
      const l = n.expression.left, r = unwrap(n.expression.right);
      const ln = l.getText(sf);
      if (isFn(r)) { add(ln, r); const m = /^(?:module\.)?exports\.(\w+)$/.exec(ln); if (m) add(m[1], r); if (r.name) add(r.name.text, r); }
    }
    if (ts.isExportAssignment(n)) { const e = unwrap(n.expression); if (isFn(e)) add('default', e); }
    if (ts.isBlock(n) || ts.isModuleBlock(n)) n.statements.forEach(visitTop);
    if (ts.isExpressionStatement(n)) { // IIFE wrappers
      let e = unwrap(n.expression); if (ts.isCallExpression(e)) { const f = unwrap(e.expression); if (isFn(f) && f.body && ts.isBlock(f.body)) f.body.statements.forEach(visitTop); }
    }
  };
  sf.statements.forEach(visitTop);
  return out;
}


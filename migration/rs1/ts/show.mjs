// pseudo-JS printer for LW1 terms (for reading examples only; not a code generator)
const ind = (n) => '  '.repeat(n);
const lit = (v) => v;
export function ex(e) {
  if (!Array.isArray(e)) return String(e);
  switch (e[0]) {
    case 'num': return String(e[1]); case 'str': return JSON.stringify(e[1]); case 'bool': return String(e[1]); case 'null': return 'null'; case 'undef': return 'undefined';
    case 'var': return e[1]; case 'this': return 'this'; case 'args': return 'arguments';
    case 'regex': return '/' + e[1] + '/' + e[2];
    case 'tpl': { let s = '`'; e[1].forEach((t, i) => { s += t + (i < e[2].length ? '${' + ex(e[2][i]) + '}' : ''); }); return s + '`'; }
    case 'arr': return '[' + e[1].map(x => x[0] === 'spread' ? '...' + ex(x[1]) : ex(x)).join(', ') + ']';
    case 'obj': return '{' + e[1].map(p => p[0] === 'kv' ? (p[1][0] === 'str' ? p[1][1] : '[' + ex(p[1]) + ']') + ': ' + ex(p[2]) : p[0] === 'spread' ? '...' + ex(p[1]) : p[0]).join(', ') + '}';
    case 'fn': return fnText(e[1], 0);
    case 'un': return ({ not: '!', neg: '-', pos: '+', bitnot: '~', typeof: 'typeof ', void: 'void ' })[e[1]] + ex(e[2]);
    case 'bin': return '(' + ex(e[2]) + ' ' + ({ add: '+', sub: '-', mul: '*', div: '/', mod: '%', pow: '**', band: '&', bor: '|', bxor: '^', shl: '<<', shr: '>>', ushr: '>>>', lt: '<', le: '<=', gt: '>', ge: '>=', seq: '===', sne: '!==', leq: '==', lne: '!=', in: 'in', instanceof: 'instanceof' })[e[1]] + ' ' + ex(e[3]) + ')';
    case 'and': return '(' + ex(e[1]) + ' && ' + ex(e[2]) + ')'; case 'or': return '(' + ex(e[1]) + ' || ' + ex(e[2]) + ')'; case 'nullish': return '(' + ex(e[1]) + ' ?? ' + ex(e[2]) + ')';
    case 'cond': return '(' + ex(e[1]) + ' ? ' + ex(e[2]) + ' : ' + ex(e[3]) + ')';
    case 'get': return e[2][0] === 'str' && /^[A-Za-z_$][\w$]*$/.test(e[2][1]) ? ex(e[1]) + (e[3] ? '?.' : '.') + e[2][1] : ex(e[1]) + '[' + ex(e[2]) + ']';
    case 'call': return ex(e[1]) + '(' + e[2].map(ex).join(', ') + ')';
    case 'mcall': return ex(e[1]) + '.' + (typeof e[2] === 'string' ? e[2] : '[' + ex(e[2]) + ']') + '(' + e[3].map(ex).join(', ') + ')';
    case 'new': return 'new ' + ex(e[1]) + '(' + e[2].map(ex).join(', ') + ')';
    case 'assign': return ex(e[2]) + ' ' + e[1] + ' ' + ex(e[3]);
    case 'update': return e[2] ? e[1] + ex(e[3]) : ex(e[3]) + e[1];
    case 'opt-chain': return ex(e[1]); case 'seq': return '(' + e[1].map(ex).join(', ') + ')'; case 'require': return 'require(' + e[1] + ')'; case 'delete': return 'delete ' + ex(e[1]);
    case 'pvar': return e[1]; case 'pobj': return '{' + e[1].map(q => ex(q[0]) + ': ' + ex(q[1])).join(', ') + '}'; case 'parr': return '[' + e[1].map(q => q ? ex(q) : '').join(', ') + ']'; case 'pdef': return ex(e[1]) + ' = ' + ex(e[2]);
    default: return '<' + e[0] + '>';
  }
}
export function st(s, n) {
  const I = ind(n); if (!s) return '';
  switch (s[0]) {
    case 'let': case 'const': case 'var': return I + s[0] + ' ' + ex(s[1]) + (s[2] ? ' = ' + ex(s[2]) : '') + ';\n';
    case 'multi': return s[1].map(d => st(d, n)).join('');
    case 'expr': return I + ex(s[1]) + ';\n';
    case 'return': return I + 'return' + (s[1] ? ' ' + ex(s[1]) : '') + ';\n';
    case 'throw': return I + 'throw ' + ex(s[1]) + ';\n';
    case 'break': return I + 'break;\n'; case 'continue': return I + 'continue;\n';
    case 'block': return I + '{\n' + s[1].map(x => st(x, n + 1)).join('') + I + '}\n';
    case 'if': return I + 'if (' + ex(s[1]) + ')\n' + st(s[2], n + 1) + (s[3] ? I + 'else\n' + st(s[3], n + 1) : '');
    case 'while': return I + 'while (' + ex(s[1]) + ')\n' + st(s[2], n + 1);
    case 'dowhile': return I + 'do\n' + st(s[1], n + 1) + I + 'while (' + ex(s[2]) + ')\n';
    case 'for': return I + 'for (' + (s[1] ? st(s[1], 0).trim() : ';') + ' ' + (s[2] ? ex(s[2]) : '') + '; ' + (s[3] ? ex(s[3]) : '') + ')\n' + st(s[4], n + 1);
    case 'forof': return I + 'for (' + s[1] + ' ' + ex(s[2]) + ' of ' + ex(s[3]) + ')\n' + st(s[4], n + 1);
    case 'forin': return I + 'for (' + s[1] + ' ' + ex(s[2]) + ' in ' + ex(s[3]) + ')\n' + st(s[4], n + 1);
    case 'fndecl': return I + 'function ' + s[1] + fnText(s[2], n).replace(/^function\s*/, '');
    case 'try': return I + 'try {\n' + s[1].map(x => st(x, n + 1)).join('') + I + '}' + (s[3] ? ' catch (' + (s[2] ? ex(s[2]) : '') + ') {\n' + s[3].map(x => st(x, n + 1)).join('') + I + '}' : '') + (s[4] ? ' finally {\n' + s[4].map(x => st(x, n + 1)).join('') + I + '}' : '') + '\n';
    case 'switch': return I + 'switch (' + ex(s[1]) + ') {...}\n';
    case 'label': return I + s[1] + ':\n' + st(s[2], n);
    default: return I + '<' + s[0] + '>\n';
  }
}
export function fnText(f, n) {
  const ps = f.params.map(p => (p.rest ? '...' : '') + ex(p.pat) + (p.def ? ' = ' + ex(p.def) : '')).join(', ');
  if (f.exprBody) return '(' + ps + ') => ' + ex(f.body);
  return 'function ' + (f.name || '') + '(' + ps + ') {\n' + f.body.map(s => st(s, n + 1)).join('') + ind(n) + '}';
}
export const show = (fn) => fnText(fn, 0);

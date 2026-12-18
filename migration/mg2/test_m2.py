"""mg2/test_m2.py: M2 = every new construct of the MG2 checker equals REAL JavaScript on unit cases.
For each case: expr (wire JSON of the checker language), js (a real JS function body as text), inputs. Real JS runs in node; the checker runs m2srv.ts 'eval'. Outputs are compared in wire form."""
import sys, json, subprocess, os
sys.path.insert(0, (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[1].as_posix()) + '/mg2/lib'))
from srv import Srv
V = lambda n: ['var', n]; L_ = lambda x: ['lit', x]
C = []
def case(name, names, expr, js, inputs): C.append(dict(name=name, names=names, expr=expr, js=js, inputs=inputs))
S = ['', 'banana', 'a-b-c', 'Hello World', '  12 ', '0x1f', 'x\U0001F600y', 'abcabc']
N = [0, 1, 5, -3, 2.5, 10]
case('foldc count a', ['s'], ['foldc', V('s'), L_(0), 'acc', 'ch', ['if', ['eq', V('ch'), L_('a')], ['add', V('acc'), L_(1)], V('acc')]], "let acc=0; for (let i=0;i<s.length;i++){const ch=s[i]; acc = ch==='a'?acc+1:acc;} return acc;", [[x] for x in S])
case('foldc reverse', ['s'], ['foldc', V('s'), L_(''), 'acc', 'ch', ['cat', V('ch'), V('acc')]], "let acc=''; for (let i=0;i<s.length;i++){const ch=s[i]; acc = ch+acc;} return acc;", [[x] for x in S])
case('foldc record acc', ['s'], ['get', ['foldc', V('s'), ['rec', [['x', L_(0)], ['y', L_(0)]]], 'a', 'c', ['rec', [['x', ['add', ['get', V('a'), 'x'], L_(1)]], ['y', ['add', ['get', V('a'), 'y'], ['if', ['eq', V('c'), L_('a')], L_(1), L_(0)]]]]]], 'y'], "let a={x:0,y:0}; for (let i=0;i<s.length;i++){const c=s[i]; a={x:a.x+1,y:a.y+(c==='a'?1:0)};} return a.y;", [[x] for x in S])
case('foldn sum', ['n'], ['foldn', V('n'), L_(0), 'acc', 'i', ['add', V('acc'), V('i')]], "let acc=0; for (let i=0;i<n;i++){acc=acc+i;} return acc;", [[x] for x in N])
case('foldn string build', ['n'], ['foldn', V('n'), L_(''), 'acc', 'i', ['cat', V('acc'), ['tostr', V('i')]]], "let acc=''; for (let i=0;i<n;i++){acc=acc+String(i);} return acc;", [[x] for x in N])
case('some list', ['l', 'k'], ['some', V('l'), 'x', ['lt', V('x'), V('k')]], "return l.some(x=>x<k);", [[[1, 2, 3], 2], [[], 5], [[5, 6], 1], [[0], 1]])
case('every list', ['l', 'k'], ['every', V('l'), 'x', ['lt', V('x'), V('k')]], "return l.every(x=>x<k);", [[[1, 2, 3], 2], [[], 5], [[5, 6], 9], [[0], 1]])
case('findIndex list', ['l', 'k'], ['findi', V('l'), 'x', ['eq', V('x'), V('k')]], "return l.findIndex(x=>x===k);", [[[1, 2, 3], 2], [[], 5], [[5, 6], 1], [[7, 7], 7]])
case('find list default', ['l', 'k'], ['find', V('l'), 'x', ['lt', V('k'), V('x')], L_(-1)], "const r=l.find(x=>k<x); return r===undefined?-1:r;", [[[1, 2, 3], 1], [[], 5], [[5, 6], 9]])
case('indexOf chars', ['s'], ['findic', V('s'), 'c', ['eq', V('c'), L_('a')]], "for (let i=0;i<s.length;i++){ if (s[i]==='a') return i;} return -1;", [[x] for x in S])
case('some chars', ['s'], ['somec', V('s'), 'c', ['eq', V('c'), L_('-')]], "for (let i=0;i<s.length;i++){ if (s[i]==='-') return true;} return false;", [[x] for x in S])
case('every chars', ['s'], ['everyc', V('s'), 'c', ['lt', ['prim', 's_charCodeAt', V('c'), L_(0)], L_(128)]], "for (let i=0;i<s.length;i++){ if (!(s.charCodeAt(i)<128)) return false;} return true;", [[x] for x in S])
case('findin range', ['n'], ['findin', V('n'), 'i', ['lt', L_(10), ['mul', V('i'), V('i')]]], "for (let i=0;i<n;i++){ if (10<i*i) return i;} return -1;", [[x] for x in [0, 3, 4, 10, 20]])
case('everyn range', ['n'], ['everyn', V('n'), 'i', ['lt', V('i'), L_(5)]], "for (let i=0;i<n;i++){ if (!(i<5)) return false;} return true;", [[x] for x in [0, 3, 5, 6, 10]])
case('join', ['l'], ['prim', 'a_join:s', V('l'), L_(', ')], "return l.join(', ');", [[[]], [['a']], [['a', 'b', 'c']]])
case('padStart', ['n', 'w'], ['prim', 's_padStart', ['tostr', V('n')], V('w'), L_('0')], "return String(n).padStart(w,'0');", [[5, 3], [-12, 5], [123456, 2], [0.5, 6]])
case('padEnd/repeat', ['s', 'w'], ['cat', ['prim', 's_padEnd', V('s'), V('w'), L_('.')], ['prim', 's_repeat', L_('-'), ['sub', V('w'), L_(2)]]], "return s.padEnd(w,'.')+'-'.repeat(w-2);", [['ab', 5], ['', 3], ['abcdef', 2]])
case('template', ['s', 'n'], ['cat', L_('<'), ['cat', V('s'), ['cat', L_(':'), ['cat', ['tostr', V('n')], L_('>')]]]], "return `<${s}:${n}>`;", [['a', 1], ['', -0.5], ['x', 1e21]])
case('Number()', ['s'], ['tonum', V('s')], "return Number(s);", [[x] for x in S + ['1e3', '-5', '.5', 'Infinity', '12px']])
case('+x on any', ['x'], ['tonum', V('x')], "return +x;", [[True], [None], [[]], [[5]], [['7']], [{'$rec': {}}], [3.5]])
case('String(x) on any', ['x'], ['tostr', V('x')], "return String(x);", [[True], [None], [[]], [[1, 2]], [{'$rec': {}}], [-0.0], [1e-7]])
M = {'$map': []}
case('Map build/get/has/size', ['l'], ['mget', ['foldc', V('l'), ['mnew'], 'm', 'c', ['mset', V('m'), V('c'), ['if', ['mhas', V('m'), V('c')], ['add', ['mget', V('m'), V('c')], L_(1)], L_(1)]]], L_('a')],
     "const m=new Map(); for (let i=0;i<l.length;i++){const c=l[i]; m.set(c, m.has(c)? m.get(c)+1 : 1);} return m.get('a');", [[x] for x in S])
case('Map size', ['l'], ['msize', ['foldc', V('l'), ['mnew'], 'm', 'c', ['mset', V('m'), V('c'), L_(1)]]], "const m=new Map(); for (let i=0;i<l.length;i++){m.set(l[i],1);} return m.size;", [[x] for x in S])
case('Set size / has', ['l', 'k'], ['shas', ['fold', V('l'), ['snew'], 'a', 'x', ['sadd', V('a'), V('x')]], V('k')], "const s=new Set(); for (const x of l) s.add(x); return s.has(k);", [[['a', 'b'], 'a'], [[], 'a'], [['b', 'b'], 'c']])
case('Set size num', ['l'], ['ssize', ['fold', V('l'), ['snew'], 'a', 'x', ['sadd', V('a'), V('x')]]], "const s=new Set(); for (const x of l) s.add(x); return s.size;", [[[1, 2, 2, 3]], [[]], [[0, -0.0, 1]]])
case('recursion fact', ['n'], ['if', ['le', V('n'), L_(1)], L_(1), ['mul', V('n'), ['self', ['sub', V('n'), L_(1)]]]], "function f(n){ return n<=1?1:n*f(n-1);} return f(n);", [[x] for x in [0, 1, 5, 10, -3, 20]])
case('recursion string', ['s'], ['if', ['eq', V('s'), L_('')], L_(''), ['cat', ['self', ['slice', V('s'), L_(1), ['slen', V('s')]]], ['sat', V('s'), L_(0)]]], "function f(s){ return s===''?'':f(s.slice(1))+s[0];} return f(s);", [[x] for x in S])
case('recursion 2 args gcd', ['a', 'b'], ['if', ['eq', V('b'), L_(0)], V('a'), ['self', V('b'), ['mod', V('a'), V('b')]]], "function g(a,b){ return b===0?a:g(b,a%b);} return g(a,b);", [[12, 18], [7, 0], [100, 75], [5, 5]])
# ---- run
js = "const cases=" + json.dumps([{'names': c['names'], 'js': c['js'], 'inputs': c['inputs']} for c in C]) + """;
const W=(v)=>{ if (v===null) return {$null:1}; if (v===undefined) return {$absent:1}; if (typeof v==='number'){ if (Number.isNaN(v)) return {$num:'NaN'}; if (v===Infinity) return {$num:'Infinity'}; if (v===-Infinity) return {$num:'-Infinity'}; if (Object.is(v,-0)) return {$num:'-0'}; return v; } if (Array.isArray(v)) return v.map(W); if (v&&typeof v==='object'){ const o={}; for (const k of Object.keys(v)) o[k]=W(v[k]); return {$rec:o}; } return v; };
const F=(j)=>{ if (j&&typeof j==='object'&&!Array.isArray(j)){ if ('$null' in j) return null; if ('$num' in j) return j.$num==='-0'?-0:Number(j.$num); if ('$rec' in j){const o={}; for (const k of Object.keys(j.$rec)) o[k]=F(j.$rec[k]); return o;} } if (Array.isArray(j)) return j.map(F); return j; };
const out=cases.map(c=>{ const f=new Function(...c.names, c.js); return c.inputs.map(a=>{ try { return {v:W(f(...a.map(F)))}; } catch(e){ return {fail:1}; } }); });
process.stdout.write(JSON.stringify(out));"""
r = subprocess.run(['node', '-e', js], capture_output=True, text=True, encoding='utf8')
if r.returncode != 0: print(r.stderr[:500]); sys.exit(1)
real = json.loads(r.stdout)
srv = Srv(); bad = 0; tot = 0
def norm(x): return json.dumps(x, sort_keys=True)
for c, rr in zip(C, real):
    ev = srv.call('eval', names=c['names'], cand=c['expr'], rows=[[({'$num': 'NaN'} if x != x else x) if not isinstance(x, (list, dict)) else x for x in a] for a in c['inputs']])['outs']
    nb = 0
    for a, want, got in zip(c['inputs'], rr, ev):
        tot += 1
        if 'fail' in want:
            ok = got is None or (isinstance(got.get('v'), dict) and '$fail' in got['v'])      # real JS throws / never ends (stack) -> the checker gives an error or a failure
        else: ok = got is not None and norm(got['v']) == norm(want['v'])
        if not ok:
            nb += 1; bad += 1
            if nb <= 2: print('  MISMATCH', c['name'], json.dumps(a)[:80], 'real', norm(want)[:80], 'checker', norm(got)[:80])
    print(('OK  ' if nb == 0 else 'BAD ') + c['name'], len(c['inputs']), 'cases')
srv.close()
print('TOTAL cases', tot, 'mismatches', bad)

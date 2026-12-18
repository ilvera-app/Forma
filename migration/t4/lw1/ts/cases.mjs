// Construct test cases: [family, id, source of function f, optional extra pool {strs, nums}]
// Every case is run by node (real) and by lift -> LW1 evaluator; results, thrown failure classes and argument mutation must be identical.
export const CASES = [];
const add = (family, id, src, pool) => CASES.push({ family, id, src, pool });

// ---- REGEX (runtime primitive concepts with exact JS semantics)
const RS = { strs: ['ab', 'aab', 'a1b22', '2020-01-02', 'foo=bar', 'x@y.com', ' a  b ', 'AbC', 'a.b', '$1', 'ccc', '\n', 'a\nb', '<b>x</b>', 'k1=v1;k2=v2', '\u{1F600}', 'ÉÀ', '0xFF', '1e5', '-12.5'] };
add('regex', 'test-simple', 'function f(s){ return /^[a-z]+\\d*$/.test(s); }', RS);
add('regex', 'test-flags-i', 'function f(s){ return /ab+c/i.test(s); }', { strs: ['ABBC', 'abc', 'xabbbcx', 'ac', 'AbC'] });
add('regex', 'test-global-state', 'function f(s){ const re=/a/g; re.test(s); return re.lastIndex; }', RS);
add('regex', 'exec-groups', 'function f(s){ const m=/(\\d+)-(\\d+)/.exec(s); return m ? [m[0],m[1],m[2],m.index] : null; }', { strs: ['10-20', 'a1-2b', '--', '5-', '123-456-789'] });
add('regex', 'exec-loop-global', 'function f(s){ const re=/(\\w)(\\d)/g; const out=[]; let m; while((m=re.exec(s))!==null){ out.push(m[1]+m[2]+m.index); if(out.length>50) break; } return out; }', { strs: ['a1b2c3', 'x9', 'a', '1a2b', 'zz1zz2zz'] });
add('regex', 'exec-sticky', 'function f(s){ const re=/\\d+/y; re.lastIndex=2; const m=re.exec(s); return m ? m[0] : re.lastIndex; }', { strs: ['ab123', '12345', 'a1', '  7'] });
add('regex', 'match-global', 'function f(s){ return s.match(/\\d+/g); }', RS);
add('regex', 'match-nonglobal', 'function f(s){ const m=s.match(/(a)(b)?/); return m ? [m.length, m[0], m[1], m[2], m.index] : m; }', RS);
add('regex', 'matchAll', 'function f(s){ return [...s.matchAll(/(\\w)=(\\w+)/g)].map(m=>m[1]+":"+m[2]+"@"+m.index); }', RS);
add('regex', 'replace-regex-global', 'function f(s){ return s.replace(/a/g, "X"); }', RS);
add('regex', 'replace-dollar-groups', 'function f(s){ return s.replace(/(\\w+)=(\\w+)/, "$2=$1[$&]$`|$\'$$"); }', RS);
add('regex', 'replace-fn', 'function f(s){ return s.replace(/\\d+/g, (m, off)=> "<" + (Number(m)*2) + "@" + off + ">"); }', RS);
add('regex', 'replace-named', 'function f(s){ return s.replace(/(?<y>\\d{4})-(?<m>\\d\\d)/, "$<m>/$<y>"); }', RS);
add('regex', 'named-groups', 'function f(s){ const m=/(?<k>\\w+)=(?<v>\\w*)/.exec(s); return m ? [m.groups.k, m.groups.v] : null; }', RS);
add('regex', 'split-regex', 'function f(s){ return s.split(/[,;]\\s*/); }', { strs: ['a, b;c', 'x', '', ',;', 'a,b'] });
add('regex', 'split-capture', 'function f(s){ return s.split(/(\\d)/); }', RS);
add('regex', 'split-limit', 'function f(s,n){ return s.split(/\\s+/, n); }', RS);
add('regex', 'search', 'function f(s){ return s.search(/[A-Z]/); }', RS);
add('regex', 'new-RegExp-dynamic', 'function f(s,t){ const re=new RegExp(t.replace(/[.*+?^${}()|[\\]\\\\]/g,"\\\\$&"), "g"); return s.replace(re, "#"); }', RS);
add('regex', 'unicode-flag', 'function f(s){ return s.match(/./gu); }', RS);
add('regex', 'lookahead', 'function f(s){ return s.replace(/\\B(?=(\\d{3})+(?!\\d))/g, ","); }', { strs: ['1234567', '12', '1000', '123456'] });
add('regex', 'backreference', 'function f(s){ return /(\\w)\\1/.test(s); }', RS);
add('regex', 'multiline-dotall', 'function f(s){ return [/^b$/m.test(s), /a.b/s.test(s), /a.b/.test(s)]; }', RS);
add('regex', 'regex-source-flags', 'function f(s){ const re=/a+/gi; return [re.source, re.flags, re.global, re.test(s), re.lastIndex]; }', RS);

// ---- STRING BUILDING
add('strbuild', 'plus-equals-loop', 'function f(s,n){ let r=""; for(let i=0;i<n && i<20;i++){ r+=s+i; } return r; }', RS);
add('strbuild', 'template', 'function f(a,b){ return `${a}-${b}:${a+b}`; }');
add('strbuild', 'array-push-join', 'function f(xs){ const o=[]; for(const x of xs){ o.push("<"+x+">"); } return o.join(","); }');
add('strbuild', 'repeat-pad', 'function f(s,n){ return s.padStart(8,"ab") + "|" + s.padEnd(6) + "|" + s.repeat(n%4>=0?n%4:0); }', RS);
add('strbuild', 'char-codes', 'function f(s){ let o=[]; for(let i=0;i<s.length;i++){ o.push(s.charCodeAt(i).toString(16)); } return o.join(" "); }', RS);
add('strbuild', 'fromCharCode', 'function f(n){ return String.fromCharCode(n, n+1) + String.fromCodePoint(Math.abs(n)%1000); }');
add('strbuild', 'concat-number-format', 'function f(n){ return "n=" + n + ";" + n.toFixed(2) + ";" + n.toString(2) + ";" + String(n); }');
add('strbuild', 'escape-builder', 'function f(s){ let r=""; for(const ch of s){ const c=ch.charCodeAt(0); r += c<32||c>126 ? "\\\\u"+("0000"+c.toString(16)).slice(-4) : ch==="\\"" ? "\\\\\\"" : ch; } return r; }', RS);
add('strbuild', 'substring-slice-substr', 'function f(s,a,b){ return [s.slice(a,b), s.substring(a,b), s.substr(a,b), s.at(a), s.codePointAt(a)]; }', RS);
add('strbuild', 'upper-lower-trim', 'function f(s){ return [s.toUpperCase(), s.toLowerCase(), s.trim(), s.trimStart(), s.trimEnd(), s.localeCompare("b")]; }', RS);
add('strbuild', 'split-join-reverse', 'function f(s){ return s.split("").reverse().join(""); }', RS);
add('strbuild', 'string-compare-sort', 'function f(xs){ return xs.map(String).sort(); }');
add('strbuild', 'str-index-ops', 'function f(s,t){ return [s.indexOf(t), s.lastIndexOf(t), s.includes(t), s.startsWith(t), s.endsWith(t), s.concat(t,"!")]; }', RS);

// ---- OBJECTS AS VALUES
add('object', 'literal-get-set', 'function f(k,v){ const o={a:1,b:2}; o[k]=v; o.z=o.a+(o[k]||0); return o; }', { strs: ['a', 'b', 'c', 'z', '', 'length', '__proto__', 'constructor', 'hasOwnProperty'] });
add('object', 'keys-values-entries', 'function f(o){ return [Object.keys(o), Object.values(o), Object.entries(o)]; }');
add('object', 'spread-merge', 'function f(o,p){ return {...o, x:1, ...p}; }');
add('object', 'delete-prop', 'function f(o,k){ const c={...o}; const r=delete c[k]; return [r, c]; }', { strs: ['a', 'b', 'x', 'id'] });
add('object', 'hasOwn-in', 'function f(o,k){ return [Object.prototype.hasOwnProperty.call(o,k), k in o, o[k]===undefined]; }', { strs: ['a', 'b', 'x', 'id', 'toString', 'constructor', '__proto__'] });
add('object', 'for-in-loop', 'function f(o){ const r=[]; for(const k in o){ r.push(k+"="+o[k]); } return r; }');
add('object', 'computed-keys', 'function f(k,v){ return {[k]:v, [k+"2"]:v+1, "q-r":3}; }', { strs: ['a', 'b', 'x'] });
add('object', 'object-assign', 'function f(o,p){ const t=Object.assign({}, o, p); return [t, Object.keys(t).length]; }');
add('object', 'getter-setter-literal', 'function f(n){ const o={ _v:n, get v(){ return this._v*2; }, set v(x){ this._v=x+1; } }; o.v=o.v; return [o.v, o._v]; }');
add('object', 'object-as-map-count', 'function f(xs){ const m={}; for(const x of xs){ m[x]=(m[x]||0)+1; } return m; }', { strs: ['a', 'b', 'c', '1', '2', 'toString'] });
add('object', 'destructure-object', 'function f(o){ const {a, b=5, ...rest} = o || {}; return [a, b, rest]; }');
add('object', 'destructure-array-swap', 'function f(xs){ let [a,b=2,...r]=xs||[]; [a,b]=[b,a]; return [a,b,r]; }');
add('object', 'destructure-param', 'function f({a, b=3}={}, [c,d]=[1,2]){ return [a,b,c,d]; }');
add('object', 'optional-chain-nullish', 'function f(o){ return [o?.a?.b, o?.["a"], o?.f?.(1), o?.a ?? "dflt", o?.n ?? 0]; }');
add('object', 'array-mutation-methods', 'function f(xs){ const a=xs.slice(); a.push(1,2); a.unshift(0); const p=a.pop(); const s=a.shift(); a.splice(1,1,"x","y"); a.reverse(); return [a,p,s,a.length]; }');
add('object', 'array-index-assign-length', 'function f(xs){ const a=[...xs]; a[a.length+2]=1; a.length=a.length-1; return [a, a.length, 3 in a]; }');
add('object', 'array-hof', 'function f(xs){ return [xs.map(x=>x+1), xs.filter(x=>x), xs.reduce((a,x)=>a+x,0), xs.some(x=>x>2), xs.every(x=>x), xs.find(x=>x>1), xs.findIndex(x=>x>1), xs.indexOf(1), xs.includes(2), xs.flat(), xs.join("-")]; }');
add('object', 'array-sort-compare', 'function f(xs){ return xs.slice().sort((a,b)=>a<b?-1:a>b?1:0).concat(xs.slice().sort()); }');
add('object', 'array-from-isArray', 'function f(n){ return [Array.isArray(n), Array.from({length:3},(_, i)=>i*2), Array.from("ab"), new Array(3).fill(n)]; }');
add('object', 'Map-Set', 'function f(xs){ const m=new Map(), s=new Set(); for(const x of xs){ m.set(x,(m.get(x)||0)+1); s.add(x); } return [[...m], [...s], m.size, s.has(1), m.has("a")]; }');
add('object', 'instanceof-typeof', 'function f(x){ return [typeof x, x instanceof Array, x instanceof Object, x instanceof RegExp, typeof x === "object" && x === null]; }');
add('object', 'new-constructor-fn', 'function f(n){ function P(a){ this.a=a; this.b=a*2; } P.prototype.sum=function(){ return this.a+this.b; }; const p=new P(n); return [p.sum(), p instanceof P, Object.keys(p)]; }');
add('object', 'prototype-chain-create', 'function f(k){ const base={x:1}; const o=Object.create(base); o.y=2; const r=[]; for(const q in o) r.push(q); return [r, o.x, o.hasOwnProperty("x"), k in o]; }', { strs: ['x', 'y', 'z'] });
add('object', 'JSON', 'function f(x){ let s; try { s=JSON.stringify(x); } catch(e){ return e.name; } return [s, JSON.stringify(x,null,2), s===undefined?undefined:JSON.parse(s)]; }');
add('object', 'JSON-parse-error', 'function f(s){ try { return JSON.parse(s); } catch(e){ return e.name; } }', { strs: ['{"a":1}', '[1,2', 'null', '"x"', '', '{a:1}', '12.5e3', '[]'] });

// ---- CLOSURES / LAMBDAS
add('closure', 'counter', 'function f(n){ function mk(){ let c=0; return ()=>++c; } const a=mk(), b=mk(); a(); a(); b(); return [a(), b(), n]; }');
add('closure', 'curry', 'function f(a,b){ const add=x=>y=>x+y; return [add(a)(b), add(1)(2)]; }');
add('closure', 'let-per-iteration', 'function f(n){ const fs=[]; for(let i=0;i<4;i++){ fs.push(()=>i+n); } return fs.map(g=>g()); }');
add('closure', 'var-shared-iteration', 'function f(n){ const fs=[]; for(var i=0;i<4;i++){ fs.push(()=>i+n); } return fs.map(g=>g()); }');
add('closure', 'iife-hoist', 'function f(n){ return (function(x){ return g(x); function g(y){ return y*2+n; } })(n); }');
add('closure', 'callback-argument', 'function f(xs, cb){ const r=[]; for(const x of xs) r.push(typeof cb==="function"?cb(x):x); return r; }');
add('closure', 'this-call-apply', 'function f(a,b){ function g(x,y){ return [this&&this.k, x, y]; } return [g.call({k:a},b,1), g.apply({k:b},[a,2]), g.bind({k:1},a)(b)]; }');
add('closure', 'arguments-object', 'function f(){ function g(){ return arguments.length + ":" + Array.prototype.slice.call(arguments).join(","); } return g.apply(null, arguments); }');
add('closure', 'rest-spread-call', 'function f(a,...r){ const g=(...xs)=>xs.length; return [g(...r), g(a,...r,a), Math.max(...r.filter(x=>typeof x==="number"))]; }');
add('closure', 'default-param-closure', 'function f(a, b=a+1, c=()=>a+b){ return [a,b,c()]; }');
add('closure', 'recursion-fn-expr', 'function f(n){ const fact=function g(k){ return k<=1?1:k*g(k-1); }; return fact(n%10>=0?n%10:0); }');
add('closure', 'recursion-self', 'function f(n){ return n<=1 ? 1 : (n%7>=0?n%7:0) + f(n-1-(n>50?30:0)); }');
add('closure', 'memoise', 'function f(xs){ const cache={}; const sq=x=>cache[x]||(cache[x]=x*x); return xs.map(sq).concat(Object.keys(cache)); }');
add('closure', 'fn-in-object-method', 'function f(n){ const o={n, inc(){ this.n++; return this; }, get(){ return this.n; }}; return o.inc().inc().get(); }');

// ---- TRY / THROW
add('throw', 'throw-catch-class', 'function f(x){ try { if(x===1) throw new TypeError("t"); if(x===2) throw new RangeError("r"); if(x===3) throw "str"; if(x===4) throw {c:4}; return "ok"; } catch(e){ return [e instanceof TypeError, e instanceof Error, typeof e, e && e.message, e && e.name]; } }');
add('throw', 'finally-order', 'function f(x){ const log=[]; try { log.push("t"); if(x) throw new Error("e"); log.push("t2"); } catch(e){ log.push("c"+e.message); } finally { log.push("f"); } return log; }');
add('throw', 'finally-overrides-return', 'function f(x){ try { return "try"; } finally { if(x) return "fin"; } }');
add('throw', 'finally-in-loop-continue', 'function f(n){ let r=0; for(let i=0;i<5;i++){ try { if(i===n) continue; r+=i; } finally { r+=100; } } return r; }');
add('throw', 'rethrow-nested', 'function f(x){ try { try { throw new Error("in"+x); } catch(e){ throw new RangeError(e.message+"!"); } finally { x++; } } catch(e2){ return [e2.name, e2.message, x]; } }');
add('throw', 'uncaught-throws', 'function f(x){ if(typeof x!=="number") throw new TypeError("need number: "+typeof x); if(x<0) throw new RangeError("neg"); return Math.sqrt(x); }');
add('throw', 'engine-errors-caught', 'function f(x){ try { return x.a.b.c; } catch(e){ return e.name; } }');
add('throw', 'engine-error-uncaught', 'function f(x){ return x.length + x[0].y; }');
add('throw', 'throw-in-callback', 'function f(xs){ try { return xs.map(x=>{ if(x==null) throw new Error("null"); return x*2; }); } catch(e){ return e.message; } }');
add('throw', 'error-props', 'function f(m){ const e=new Error(m); e.code=7; return [e.message, e.name, e.code, e instanceof Error, String(e), Object.keys(e)]; }');
add('throw', 'catch-without-binding', 'function f(s){ try { return JSON.parse(s); } catch { return "bad"; } }', { strs: ['1', '{', '[1]', ''] });

// ---- LOOPS: break / continue / labelled / forms
add('loop', 'while-break', 'function f(n){ let i=0, s=0; while(true){ if(i>n||i>30) break; s+=i; i++; } return [s,i]; }');
add('loop', 'for-continue', 'function f(xs){ let s=0; for(let i=0;i<xs.length;i++){ if(typeof xs[i]!=="number") continue; if(xs[i]>100) break; s+=xs[i]; } return s; }');
add('loop', 'do-while', 'function f(n){ let i=0; do { i+=2; } while(i<n && i<50); return i; }');
add('loop', 'labelled-break', 'function f(n){ let c=0; outer: for(let i=0;i<5;i++){ for(let j=0;j<5;j++){ if(i*j>n) break outer; c++; } } return c; }');
add('loop', 'labelled-continue', 'function f(n){ let c=0; outer: for(let i=0;i<5;i++){ for(let j=0;j<5;j++){ if(j>n) continue outer; c++; } } return c; }');
add('loop', 'labelled-block-break', 'function f(n){ let r=0; blk: { r=1; if(n>0) break blk; r=2; } return r; }');
add('loop', 'for-of-break', 'function f(xs){ let r=[]; for(const x of xs){ if(x===null) break; r.push(x); } return r; }');
add('loop', 'for-of-string-unicode', 'function f(s){ const r=[]; for(const ch of s) r.push(ch.length); return r; }', RS);
add('loop', 'for-in-array', 'function f(xs){ const r=[]; for(const k in xs) r.push(k); return r; }');
add('loop', 'comma-for', 'function f(n){ let s=0; for(let i=0,j=10;i<j&&i<20;i++,j--){ s+=i*j; } return s; }');
add('loop', 'switch-fallthrough', 'function f(x){ let r=""; switch(x){ case 1: r+="a"; case 2: r+="b"; break; case "3": r+="c"; default: r+="d"; case 4: r+="e"; } return r; }');
add('loop', 'switch-in-loop-continue', 'function f(xs){ let r=0; for(const x of xs){ switch(x){ case 0: continue; case 1: r+=1; break; default: r+=10; } r+=100; } return r; }');
add('loop', 'nested-return-in-loop', 'function f(xs,t){ for(let i=0;i<xs.length;i++){ for(let j=i+1;j<xs.length;j++){ if(xs[i]+xs[j]===t) return [i,j]; } } return null; }');
add('loop', 'while-assign-cond', 'function f(s){ let i=0, m; const re=/\\d/g; while((m=re.exec(s))&&i<9) i++; return i; }', RS);
add('loop', 'loop-var-hoisting', 'function f(n){ for(var i=0;i<3;i++){ var q=i*n; } return [i,q]; }');

// ---- BIT OPS and numeric
add('bit', 'and-or-xor-not', 'function f(a,b){ return [a&b, a|b, a^b, ~a, ~~a]; }');
add('bit', 'shifts', 'function f(a,b){ return [a<<b, a>>b, a>>>b, a<<32, a>>>0, (a|0)>>>0, -1>>>b]; }');
add('bit', 'toInt32-wrap', 'function f(a){ return [a|0, a>>>0, a&0xFFFF, (a*65537)|0, 2147483648|0, 4294967296|0, 1e21|0]; }');
add('bit', 'compound-bit-assign', 'function f(a,b){ let x=a; x&=b; let y=a; y|=b; let z=a; z^=b; let s=a; s<<=b&31; let t=a; t>>=b&31; let u=a; u>>>=b&31; return [x,y,z,s,t,u]; }');
add('bit', 'popcount-loop', 'function f(n){ let c=0; n=n>>>0; while(n){ c+=n&1; n>>>=1; } return c; }');
add('bit', 'hash-mix', 'function f(s){ let h=0x811c9dc5; for(let i=0;i<s.length;i++){ h^=s.charCodeAt(i); h=Math.imul(h,0x01000193)>>>0; } return h; }', RS);
add('bit', 'int-div-mod', 'function f(a,b){ return [a%b, Math.floor(a/b), (a/b)|0, Math.trunc(a/b), a**2, a**b, -a%b]; }');
add('bit', 'number-coercions', 'function f(x){ return [+x, Number(x), parseInt(x), parseInt(x,16), parseFloat(x), x*1, x-0, Number.isInteger(x), Number.isSafeInteger(x), isNaN(x), Number.isNaN(x), isFinite(x)]; }', RS);
add('bit', 'loose-equality', 'function f(a,b){ return [a==b, a!=b, a===b, a<b, a>=b, a==null, a===undefined]; }');
add('bit', 'plus-mixed-types', 'function f(a,b){ return [a+b, a-b, a*b, [a]+b, a+""+b]; }');
add('bit', 'increment-decrement', 'function f(n){ let a=n, b=n; const r=[a++, ++a, b--, --b, a, b]; return r; }');
add('bit', 'compound-assign-members', 'function f(o){ const c={n:1, s:"a"}; c.n+=2; c.n*=3; c.s+="b"; c["n"]-=1; c.n**=2; c.m=(c.m||0)+1; c.m||=5; c.q??=7; c.n&&=c.n+1; return c; }');
add('bit', 'bigint', 'function f(a){ const x=BigInt(Math.trunc(a%1000)); return [String(x*x), typeof x, x>5n, String(x**3n)]; }');

// ---- MATH
add('math', 'math-basic', 'function f(a,b){ return [Math.floor(a), Math.ceil(a), Math.round(a), Math.trunc(a), Math.abs(a), Math.sign(a), Math.sqrt(a), Math.min(a,b), Math.max(a,b), Math.min(), Math.max(a,b,3), Math.hypot(a,b), Math.cbrt(a)]; }');
add('math', 'math-trig', 'function f(a){ return [Math.sin(a), Math.cos(a), Math.tan(a), Math.atan(a), Math.atan2(a,2), Math.asin(a%1), Math.acos(a%1), Math.exp(a%50), Math.log(a), Math.log2(a), Math.log10(a), Math.pow(a,2.5), Math.PI, Math.E]; }');
add('math', 'math-imul-clz-fround', 'function f(a,b){ return [Math.imul(a,b), Math.clz32(a), Math.fround(a), Math.expm1(a%10), Math.sinh(a%10)]; }');
add('math', 'number-statics', 'function f(a){ return [Number.MAX_SAFE_INTEGER, Number.EPSILON, Number.MIN_VALUE, a.toFixed(3), a.toPrecision(4), (a).toString(16), Number("0x1f"), (255).toString(2)]; }');
add('math', 'Date-utc', 'function f(a){ const d=new Date(Date.UTC(2020, 0, 1) + a*1000); return [d.getTime(), d.getUTCFullYear(), d.getUTCDay(), isNaN(d.getTime())?"inv":d.toISOString()]; }');
add('math', 'Date-valueOf-arith', 'function f(a){ const d=new Date(a*1e9); return [d.valueOf(), +d, d - new Date(0), Date.UTC(1970,0,1,0,0,a)]; }');
add('math', 'uri-codec', 'function f(s){ try { return [encodeURIComponent(s), decodeURIComponent(s), escape(s)]; } catch(e){ return e.name; } }', RS);
add('math', 'math-rounding-edge', 'function f(a){ return [Math.round(a), Math.round(-a), Math.floor(a*100)/100, Math.ceil(-a), Math.trunc(a/3), Math.round(a+0.5), Math.round(0.49999999999999994), Math.round(-0.5)]; }');
add('math', 'json-nested-roundtrip', 'function f(x){ const o={a:[x,{b:x}],c:"s"}; let s; try { s=JSON.stringify(o); } catch(e){ return e.name; } return [s, JSON.parse(s), JSON.stringify(o,["a","c"]), JSON.stringify([x,undefined,function(){}])]; }');
add('math', 'json-parse-reviver', 'function f(s){ try { return JSON.parse(s, (k,v)=> typeof v==="number" ? v*2 : v); } catch(e){ return e.name; } }', { strs: ['[1,2,{"a":3}]', '{"a":1}', '5', '"x"', '[', 'tru'] });
add('math', 'parse-radix', 'function f(s,r){ return [parseInt(s,r), parseInt(s), Number(s), parseFloat(s), +s, Number.parseFloat(s)]; }', { strs: ['12', '0x1f', ' 7 ', '1e3', '-0', '1_0', 'abc', '12abc', '.5', '5.', 'Infinity', '0b11', '08'], nums: [0, 2, 8, 10, 16, 36, 37, 1] });
add('math', 'date-parse-fields', 'function f(a){ const d=new Date(Date.UTC(2000, a%12, 1+(a%28))); return [d.getUTCMonth(), d.getUTCDate(), d.getTime()%86400000, Date.parse("2020-02-29T00:00:00Z"), new Date(NaN).getTime(), new Date(2020, 0, 1).getFullYear()]; }');
add('math', 'pow-and-exponent-op', 'function f(a,b){ return [Math.pow(a,b), a**b, Math.pow(a,0), Math.pow(NaN,0), Math.pow(-8,1/3), (-2)**2, 2**-1074, Math.sqrt(a)**2]; }');

import {R,P,imp,rng,ri,pick,rstr,ASCII,UNI,fact,safe,show,eq,loop} from './fw.mjs';
const ww=R(P('word-wrap','index.js'));
const cv=R(P('compare-versions','lib/umd/index.js'));
const ct=await imp('content-type','dist/index.js');
const rp=await imp('range-parser','dist/index.js');
const pl=R(P('parse-link-header','index.js'));
const qs=R(P('querystringify','index.js'));
const td=await imp('tinyduration','dist/index.js');
const fd=R(P('fast-diff','diff.js'));
const mm=R(P('minimist','index.js'));
const sj=(await imp('strip-json-comments','index.js')).default;
const WORDS=['a','bb','ccc','hello','wörld','x','​','\t','  ','\n','-'];
const wtext=r=>{let n=ri(r,0,12),s='';for(let i=0;i<n;i++)s+=pick(r,WORDS)+pick(r,[' ',' ','\n','']);return s};
// ---------- word-wrap
fact({lib:'word-wrap',fn:'module.exports',id:'ww.nolost',text:'wrapping never loses or adds non-space characters',source:'README+name',conf:'high',domain:'string, width>=1',
 run:(r,N)=>loop(N,()=>({s:wtext(r),w:ri(r,1,20),cut:r()<.5}),({s,w,cut})=>{const o=ww(s,{width:w,cut,indent:''});const f=x=>x.replace(/[\s​]/g,'');if(f(o)!==f(s))return{why:'non-space chars changed',output:show(o)}})});
fact({lib:'word-wrap',fn:'module.exports',id:'ww.width',text:'with cut:true, trim:true each output line (minus indent) is at most width chars',source:'README (width: default 50, cut: break long words)',conf:'high',domain:'string, width>=1, cut',
 run:(r,N)=>loop(N,()=>({s:wtext(r),w:ri(r,1,20)}),({s,w})=>{const o=ww(s,{width:w,cut:true,indent:'',trim:true});const bad=o.split('\n').find(l=>l.length>w);if(bad!==undefined)return{why:'line longer than width: '+bad.length,output:show(o)}})});
fact({lib:'word-wrap',fn:'module.exports',id:'ww.nullpass',text:'string input returns string',source:'source guard+JSDoc',conf:'high',domain:'any',
 run:(r,N)=>loop(N,()=>wtext(r),(s)=>{const o=ww(s);if(typeof o!=='string')return{why:'non-string for string input',output:show(o)}})});
fact({lib:'word-wrap',fn:'module.exports',id:'ww.width0',text:'odd width options do not throw',source:'law',conf:'medium',domain:'edge (outside: width<=0)',
 run:(r,N)=>{const viol=[];for(const w of [0,-1,'5',NaN,1.5,Infinity]){const x=safe(()=>ww('hello world foo',{width:w}));if(x.e)viol.push({input:show({width:String(w)}),output:x.e,why:'throws on width option',inDomain:false});}
  return{viol,trials:6}}});
// ---------- compare-versions
const sem=r=>{let s=ri(r,0,12)+'.'+ri(r,0,12)+'.'+ri(r,0,12);const k=r();if(k<.2)s+='-'+pick(r,['alpha','beta.1','rc.2','1','0','alpha.1','a.b.c','01x']);if(k>.9)s+='+build'+ri(r,0,3);return s};
fact({lib:'compare-versions',fn:'compareVersions',id:'cv.antisym',text:'compare(a,b) = -compare(b,a) for valid semver',source:'README + law',conf:'high',domain:'valid semver',
 run:(r,N)=>loop(N,()=>[sem(r),sem(r)],([a,b])=>{const x=cv.compareVersions(a,b),y=cv.compareVersions(b,a);if(x!==-y)return{why:'not antisymmetric',output:show([x,y])}})});
fact({lib:'compare-versions',fn:'compareVersions',id:'cv.refl',text:'compare(a,a)=0',source:'law',conf:'high',domain:'valid semver',
 run:(r,N)=>loop(N,()=>sem(r),(a)=>{const x=cv.compareVersions(a,a);if(x!==0)return{why:'not reflexive',output:show(x)}})});
fact({lib:'compare-versions',fn:'compareVersions',id:'cv.trans',text:'compare is transitive',source:'law',conf:'high',domain:'valid semver',
 run:(r,N)=>loop(N*2,()=>[sem(r),sem(r),sem(r)],([a,b,c])=>{const f=cv.compareVersions;if(f(a,b)<=0&&f(b,c)<=0&&f(a,c)>0)return{why:'transitivity broken',output:'a<=b<=c but a>c'}})});
fact({lib:'compare-versions',fn:'compareVersions',id:'cv.meta',text:'build metadata (+x) ignored; prerelease < release',source:'semver.org spec (README says semver)',conf:'high',domain:'valid semver',
 run:(r,N)=>loop(N,()=>sem(r).split('+')[0],(a)=>{if(cv.compareVersions(a,a+'+meta')!==0)return{why:'build metadata changes result',output:''};if(!a.includes('-')&&cv.compareVersions(a+'-rc.1',a)!==-1)return{why:'prerelease not lower than release',output:''}})});
fact({lib:'compare-versions',fn:'validate',id:'cv.valid_nothrow',text:'validate(v)==true => compareVersions(v,..) does not throw',source:'cross-function rule',conf:'high',domain:'any string',
 run:(r,N)=>loop(N,()=>rstr(r,[...'0123456789.-+xX*abc'],9),(s)=>{if(cv.validate(s)){const x=safe(()=>cv.compareVersions(s,'1.0.0'));if(x.e)return{why:'validate true but compare throws',output:x.e}}})});
fact({lib:'compare-versions',fn:'compare',id:'cv.ops',text:'compare(a,b,op) agrees with compareVersions',source:'README',conf:'high',domain:'valid semver',
 run:(r,N)=>loop(N,()=>[sem(r),sem(r)],([a,b])=>{const c=cv.compareVersions(a,b);const exp={'>':c>0,'>=':c>=0,'<':c<0,'<=':c<=0,'=':c===0};for(const op in exp)if(cv.compare(a,b,op)!==exp[op])return{why:'op '+op+' inconsistent',output:''}})});
fact({lib:'compare-versions',fn:'satisfies',id:'cv.sat_self',text:'a version satisfies its own exact range, >=v, <=v, ^v, ~v, *',source:'README+law',conf:'high',domain:'valid release semver',
 run:(r,N)=>loop(N,()=>ri(r,1,9)+'.'+ri(r,0,9)+'.'+ri(r,0,9),(v)=>{for(const rg of [v,'='+v,'>='+v,'<='+v,'^'+v,'~'+v,'*'])if(!cv.satisfies(v,rg))return{why:'v does not satisfy '+rg,output:'false'}})});
fact({lib:'compare-versions',fn:'satisfies',id:'cv.sat_vs_compare',text:'satisfies(v,">=a") == compare>=0; "<a" same',source:'cross-function rule',conf:'high',domain:'valid release semver',
 run:(r,N)=>loop(N,()=>[ri(r,0,3)+'.'+ri(r,0,3)+'.'+ri(r,0,3),ri(r,0,3)+'.'+ri(r,0,3)+'.'+ri(r,0,3)],([v,a])=>{const c=cv.compareVersions(v,a);if(cv.satisfies(v,'>='+a)!==(c>=0))return{why:'>= differs',output:''};if(cv.satisfies(v,'<'+a)!==(c<0))return{why:'< differs',output:''}})});
fact({lib:'compare-versions',fn:'satisfies',id:'cv.sat_range',text:'">=a <b" is AND of both; "||" is OR',source:'README',conf:'high',domain:'valid release semver',
 run:(r,N)=>loop(N,()=>[1,2,3].map(()=>ri(r,0,3)+'.'+ri(r,0,3)+'.'+ri(r,0,3)),([v,a,b])=>{const e=cv.compareVersions(v,a)>=0&&cv.compareVersions(v,b)<0;if(cv.satisfies(v,'>='+a+' <'+b)!==e)return{why:'AND range wrong',output:''};if(cv.satisfies(v,'<'+a+' || >='+b)!==(cv.compareVersions(v,a)<0||cv.compareVersions(v,b)>=0))return{why:'OR range wrong',output:''}})});
fact({lib:'compare-versions',fn:'validate',id:'cv.validate_total',text:'validate never throws on strings and returns boolean',source:'name + law',conf:'high',domain:'strings',
 run:(r,N)=>loop(N,()=>rstr(r,[...'0123456789.-+xX*abc '],10),(s)=>{const x=safe(()=>cv.validate(s));if(x.e||typeof x.v!=='boolean')return{why:'validate throws/non-boolean',output:show(x)}})});
fact({lib:'compare-versions',fn:'validate',id:'cv.validate_nonstring',text:'validate(non-string) returns false',source:'README',conf:'medium',domain:'outside (non-string)',
 run:(r,N)=>{const viol=[];for(const v of [undefined,null,1,{},[],true]){const x=safe(()=>cv.validate(v));if(x.e||x.v!==false)viol.push({input:show(v),output:show(x),why:'validate(non-string) not false',inDomain:false})}return{viol,trials:6}}});
// ---------- content-type
const TOK=[...'abcXYZ019!#$%&\'*+-.^_`|~'];const tk=r=>{let s=rstr(r,TOK,6);return s||'a'};
fact({lib:'content-type',fn:'parse/format',id:'ct.roundtrip',text:'parse(format(o)) == o (type/param names lowercased)',source:'cross-function inverse; README',conf:'high',domain:'valid type, token names, visible-ASCII values',
 run:(r,N)=>loop(N,()=>{const o={type:tk(r).toLowerCase()+'/'+tk(r).toLowerCase(),parameters:{}};for(let i=0;i<ri(r,0,3);i++)o.parameters[tk(r).toLowerCase()]=rstr(r,ASCII.filter(c=>c!=='\t'&&c!=='\r'&&c!=='\n'),6);return o},(o)=>{
   const f=safe(()=>ct.format(o));if(f.e)return{why:'format throws on valid input: '+f.e,output:f.e};const p=safe(()=>ct.parse(f.v));if(p.e)return{why:'parse throws on format output: '+p.e,output:f.v};
   const q={type:p.v.type,parameters:p.v.parameters};if(!eq(q,o))return{why:'round trip differs',output:show(q)+' via '+show(f.v)}})});
fact({lib:'content-type',fn:'parse',id:'ct.nothrow_garbage',text:'parse(any string) returns object or throws TypeError only',source:'law: error type',conf:'medium',domain:'strings',
 run:(r,N)=>loop(N,()=>rstr(r,UNI,14),(s)=>{const x=safe(()=>ct.parse(s));if(x.e&&x.ename!=='TypeError')return{why:'non-TypeError '+x.ename,output:x.e}})});
fact({lib:'content-type',fn:'isTokenValid/isTypeValid',id:'ct.valid_agree',text:'format accepts type iff isTypeValid',source:'cross-function rule',conf:'medium',domain:'strings',
 run:(r,N)=>loop(N,()=>rstr(r,[...TOK,'/',' ','"',';','='],6),(s)=>{const t=safe(()=>ct.isTypeValid(s));const f=safe(()=>ct.format({type:s}));const ok=!f.e;if(!t.e&&t.v!==ok)return{why:'isTypeValid='+t.v+' but format '+(ok?'ok':'throws'),output:f.e||f.v}})});
// ---------- range-parser
fact({lib:'range-parser',fn:'parse',id:'rp.bounds',text:'every returned range satisfies 0<=start<=end<=size-1',source:'README: valid and satisfiable ranges, inclusive',conf:'high',domain:'safe-int size, any header',
 run:(r,N)=>loop(N,()=>({size:ri(r,0,200),h:pick(r,['bytes=','Bytes=','x='])+Array.from({length:ri(r,0,4)},()=>pick(r,['0-5','-3','5-','2-1','x-','-',' 7 - 9','10-9999','300-400',''+ri(r,0,250)+'-'+ri(r,0,250),'-0','0-0','99999999999999999999-','1-99999999999999999999999'])).join(pick(r,[',',', ',',,']))}),({size,h})=>{const o=rp.parse(size,h);for(const g of o.ranges)if(!(g.start>=0&&g.start<=g.end&&g.end<=size-1))return{why:'range outside [0,size-1]',output:show(o)}})});
fact({lib:'range-parser',fn:'parse/format',id:'rp.roundtrip',text:'parse(size, format(ranges)).ranges == ranges for in-bound ranges',source:'cross-function inverse',conf:'high',domain:'valid ranges',
 run:(r,N)=>loop(N,()=>{const size=ri(r,1,1000);const rs=[];for(let i=0;i<ri(r,1,4);i++){const a=ri(r,0,size-1);rs.push({start:a,end:ri(r,a,size-1)})}return{size,rs}},({size,rs})=>{const h=rp.format({type:'bytes',ranges:rs});const o=rp.parse(size,h);if(o.code!==0||!eq(o.ranges,rs))return{why:'round trip differs',output:show(o)+' via '+h}})});
fact({lib:'range-parser',fn:'combineRanges',id:'rp.combine',text:'combined ranges cover same bytes, disjoint and non-adjacent',source:'JSDoc "Combine overlapping & adjacent ranges"',conf:'high',domain:'valid ranges',
 run:(r,N)=>loop(N,()=>Array.from({length:ri(r,0,6)},()=>{const a=ri(r,0,30);return{start:a,end:ri(r,a,35)}}),(rs)=>{const c=rp.combineRanges(rs);const cov=x=>{const s=new Set();for(const g of x)for(let i=g.start;i<=g.end;i++)s.add(i);return[...s].sort((a,b)=>a-b).join()};if(cov(c)!==cov(rs))return{why:'coverage changed',output:show(c)};const o=[...c].sort((a,b)=>a.start-b.start);for(let i=1;i<o.length;i++)if(o[i].start<=o[i-1].end+1)return{why:'not merged',output:show(c)}})});
fact({lib:'range-parser',fn:'parse',id:'rp.bigdigits',text:'huge digit strings (beyond 2^53) must not give imprecise but accepted ranges',source:'README: max supported size is MAX_SAFE_INTEGER',conf:'medium',domain:'outside (beyond safe int)',
 run:(r,N)=>{const viol=[];for(const h of ['bytes=9007199254740993-','bytes=0-9007199254740993','bytes=-9007199254740993']){const o=rp.parse(9007199254740991,h);for(const g of o.ranges)if(!Number.isSafeInteger(g.start)||!Number.isSafeInteger(g.end))viol.push({input:h,output:show(o),why:'unsafe integer in range',inDomain:false});}return{viol,trials:3}}});
// ---------- parse-link-header
fact({lib:'parse-link-header',fn:'parse',id:'pl.basic',text:'each <url>; rel="x" gives result[x].url==url',source:'README / own test',conf:'high',domain:'well-formed header',
 run:(r,N)=>loop(N,()=>Array.from({length:ri(r,1,3)},(_,i)=>({u:'http://h/'+rstr(r,[...'abc/?=&'],5)+i,rel:pick(r,['next','prev','first','last'])+i})),(ls)=>{const h=ls.map(l=>`<${l.u}>; rel="${l.rel}"`).join(', ');const o=safe(()=>pl(h));if(o.e)return{why:'throws on valid',output:o.e};for(const l of ls)if(!o.v||!o.v[l.rel]||o.v[l.rel].url!==l.u)return{why:'missing/wrong link '+l.rel,output:show(o.v)}})});
fact({lib:'parse-link-header',fn:'parse',id:'pl.nothrow',text:'parse(any string) returns null or an object, never throws',source:'law + README',conf:'medium',domain:'strings',
 run:(r,N)=>loop(N,()=>rstr(r,[...'<>;=," \tabrelnxt/?&-'],14),(s)=>{const x=safe(()=>pl(s));if(x.e)return{why:'throws '+x.ename,output:x.e}})});
fact({lib:'parse-link-header',fn:'parse',id:'pl.protopollute',text:'rel named __proto__/constructor must not pollute or crash',source:'security law',conf:'medium',domain:'strings',
 run:(r,N)=>{const viol=[];for(const rel of ['__proto__','constructor','toString','hasOwnProperty']){const x=safe(()=>pl(`<http://a>; rel="${rel}"`));if(x.e)viol.push({input:rel,output:x.e,why:'throws on rel name '+rel,inDomain:true});if(({}).url!==undefined||({}).rel!==undefined)viol.push({input:rel,output:'polluted',why:'prototype polluted',inDomain:true})}return{viol,trials:4}}});
// ---------- querystringify
const SV=[...ASCII,'é','😀','\u0000'];
fact({lib:'querystringify',fn:'stringify/parse',id:'qs.roundtrip',text:'parse(stringify(obj)) == obj for objects of non-empty string keys and string values',source:'cross-function inverse; README',conf:'high',domain:'string keys (non-empty), string values',
 run:(r,N)=>loop(N,()=>{const o={};for(let i=0;i<ri(r,0,4);i++)o[rstr(r,SV,5)||'k']=rstr(r,SV,5);return o},(o)=>{const s=qs.stringify(o);const p=qs.parse(s);if(!eq(Object.assign({},p),o))return{why:'round trip differs',output:show(p)+' via '+s}})});
fact({lib:'querystringify',fn:'stringify/parse',id:'qs.roundtrip_proto',text:'keys like "__proto__", "constructor", "toString" survive round trip',source:'cross-function inverse',conf:'low',domain:'string keys',
 run:(r,N)=>{const viol=[];for(const k of ['__proto__','constructor','toString','hasOwnProperty','valueOf']){const o=JSON.parse('{"'+k+'":"v"}');const p=qs.parse(qs.stringify(o));if(!(Object.prototype.hasOwnProperty.call(p,k)&&p[k]==='v'))viol.push({input:show(o),output:show(p),why:'key "'+k+'" lost in round trip (parse uses `key in result`)',inDomain:true})}return{viol,trials:5}}});
fact({lib:'querystringify',fn:'stringify/parse',id:'qs.emptykey',text:'empty-string key survives round trip',source:'cross-function inverse',conf:'low',domain:'edge key ""',
 run:(r,N)=>{const o={'':'v'};const p=qs.parse(qs.stringify(o));return{viol:eq(Object.assign({},p),o)?[]:[{input:show(o),output:show(p)+' via '+qs.stringify(o),why:'empty key lost',inDomain:false}],trials:1}}});
fact({lib:'querystringify',fn:'parse',id:'qs.nothrow',text:'parse never throws and never changes Object.prototype',source:'law/security',conf:'high',domain:'strings',
 run:(r,N)=>loop(N,()=>rstr(r,[...'?&=#%+abc_.[]_proto'],12),(s)=>{const x=safe(()=>qs.parse(s));if(x.e)return{why:'throws',output:x.e};if(({}).polluted)return{why:'polluted'}})});
fact({lib:'querystringify',fn:'stringify',id:'qs.values',text:'stringify encodes number/boolean values as string; null/undefined/NaN as empty',source:'README + source comment',conf:'medium',domain:'primitive values',
 run:(r,N)=>{const viol=[];for(const [v,e] of [[0,'a=0'],[false,'a=false'],[null,'a='],[undefined,'a='],[NaN,'a='],[1.5,'a=1.5'],['','a=']]){const s=qs.stringify({a:v});if(s!==e)viol.push({input:show({a:v}),output:s,why:'expected '+e,inDomain:true})}return{viol,trials:7}}});
// ---------- tinyduration
const rn=r=>pick(r,[0,1,2,7,10,59,100]);
fact({lib:'tinyduration',fn:'parse/serialize',id:'td.roundtrip',text:'parse(serialize(d)) == d for non-empty durations with non-negative integer parts',source:'cross-function inverse; README',conf:'high',domain:'valid durations',
 run:(r,N)=>loop(N,()=>{const d={};for(const k of ['years','months','weeks','days','hours','minutes','seconds'])if(r()<.4)d[k]=rn(r);if(r()<.2)d.negative=true;return d},(d)=>{const nz=Object.keys(d).filter(k=>k!=='negative');if(!nz.length)return;const s=safe(()=>td.serialize(d));if(s.e)return{why:'serialize throws',output:s.e};const p=safe(()=>td.parse(s.v));if(p.e)return{why:'parse(serialize) throws: '+p.e,output:s.v};const g=Object.fromEntries(Object.entries(p.v).filter(([k,v])=>k==='negative'?v:v!==0));const e=Object.fromEntries(Object.entries(d).filter(([k,v])=>k==='negative'?v:v!==0));if(!eq(g,e))return{why:'round trip differs',output:show(p.v)+' via '+s.v}})});
fact({lib:'tinyduration',fn:'parse',id:'td.nothrow',text:'parse returns object or throws InvalidDurationError/MultipleFractionsError only; values finite >=0',source:'law: error type',conf:'medium',domain:'strings',
 run:(r,N)=>loop(N,()=>rstr(r,[...'P-+T0123456789.,YMWDHSX '],10),(s)=>{const x=safe(()=>td.parse(s));if(x.e&&!/Invalid duration|fraction|Multiple/i.test(x.e))return{why:'unexpected error message',output:x.e};if(x.v){for(const [k,v] of Object.entries(x.v))if(k!=='negative'&&!(typeof v==='number'&&isFinite(v)&&v>=0))return{why:'bad value '+k,output:show(x.v)}}})});
fact({lib:'tinyduration',fn:'serialize',id:'td.zero',text:'serialize of all-zero/empty duration is a parseable duration string',source:'law',conf:'high',domain:'edge',
 run:(r,N)=>{const viol=[];for(const d of [{},{seconds:0},{days:0,negative:true},{negative:true}]){const s=safe(()=>td.serialize(d));if(s.e){viol.push({input:show(d),output:s.e,why:'serialize throws',inDomain:true});continue}const p=safe(()=>td.parse(s.v));if(p.e)viol.push({input:show(d),output:s.v+' -> '+p.e,why:'serialized value is not parseable',inDomain:true})}return{viol,trials:4}}});
// ---------- fast-diff
const DS=[...'abc \n','😀','\ud83d','\ude00','é'];
const apply=(d,w)=>d.filter(([o])=>o!==w).map(([,t])=>t).join('');
fact({lib:'fast-diff',fn:'diff',id:'fd.reconstruct',text:'dropping INSERTs gives a, dropping DELETEs gives b (well-formed inputs)',source:'README + name',conf:'high',domain:'any strings',
 run:(r,N)=>loop(N,()=>[rstr(r,DS,10),rstr(r,DS,10)],([a,b])=>{const d=fd(a,b);if(apply(d,fd.INSERT)!==a)return{why:'old text not recoverable',output:show(d)};if(apply(d,fd.DELETE)!==b)return{why:'new text not recoverable',output:show(d)}})});
fact({lib:'fast-diff',fn:'diff',id:'fd.nosplitpair',text:'no segment starts with lone low surrogate / ends with lone high surrogate when inputs well-formed',source:'source helpers is_surrogate_pair_*',conf:'high',domain:'well-formed UTF-16',
 run:(r,N)=>loop(N,()=>[rstr(r,['a','b','😀','😁','é'],8),rstr(r,['a','b','😀','😁','é'],8)],([a,b])=>{const d=fd(a,b);for(const [,t] of d){if(/^[\udc00-\udfff]/.test(t)||/[\ud800-\udbff]$/.test(t))return{why:'segment splits a surrogate pair',output:show(d)}}})});
fact({lib:'fast-diff',fn:'diff',id:'fd.normalform',text:'no empty segments, no adjacent same-op segments, identity is [] or single EQUAL',source:'law (normal form)',conf:'medium',domain:'any strings',
 run:(r,N)=>loop(N,()=>[rstr(r,DS,10),rstr(r,DS,10)],([a,b])=>{const d=fd(a,b);for(let i=0;i<d.length;i++){if(d[i][1]==='')return{why:'empty segment',output:show(d)};if(i&&d[i][0]===d[i-1][0])return{why:'adjacent same-op segments',output:show(d)}}if(a===b&&!(d.length===0||(d.length===1&&d[0][0]===0)))return{why:'identity not single EQUAL',output:show(d)}})});
fact({lib:'fast-diff',fn:'diff',id:'fd.cursor',text:'diff with cursor_pos: reconstruction still holds, no throw',source:'README cursor_pos',conf:'high',domain:'cursor in [0,len(b)]',
 run:(r,N)=>loop(N,()=>{const a=rstr(r,DS,8),b=rstr(r,DS,8);return[a,b,ri(r,0,b.length)]},([a,b,c])=>{const x=safe(()=>fd(a,b,c));if(x.e)return{why:'throws with cursor',output:x.e};const d=x.v;if(apply(d,fd.INSERT)!==a||apply(d,fd.DELETE)!==b)return{why:'reconstruction broken with cursor',output:show(d)}})});
fact({lib:'fast-diff',fn:'diff',id:'fd.prefix',text:'common prefix is kept as EQUAL',source:'law',conf:'medium',domain:'any strings',
 run:(r,N)=>loop(N,()=>{const p=rstr(r,'abc',4);return[p+rstr(r,'abc',5),p+rstr(r,'abc',5)]},([a,b])=>{const d=fd(a,b);let p=0;while(p<a.length&&p<b.length&&a[p]===b[p])p++;if(p>0&&!(d.length&&d[0][0]===0&&d[0][1].length>=p-1))return{why:'common prefix not kept equal',output:show(d)}})});
// ---------- minimist
fact({lib:'minimist',fn:'parse',id:'mm.noproto',text:'no argument vector can modify Object.prototype',source:'CHANGELOG security fixes',conf:'high',domain:'any args',
 run:(r,N)=>{const viol=[];for(const a of [['--__proto__.polluted=1'],['--constructor.prototype.polluted=1'],['--constructor.polluted=1'],['-a.__proto__.polluted=1'],['--__proto__','x'],['--a.__proto__.polluted','1'],['--a.constructor.prototype.polluted=1']]){safe(()=>mm(a));if(({}).polluted!==undefined){viol.push({input:show(a),output:'polluted',why:'prototype pollution',inDomain:true});delete Object.prototype.polluted}}return{viol,trials:7}}});
fact({lib:'minimist',fn:'parse',id:'mm.basic',text:'--k=v, --k v, -k v, positional to _, numbers parsed, -- stops options',source:'README',conf:'high',domain:'simple args',
 run:(r,N)=>{const t=[[['--a=1'],{a:1,_:[]}],[['--a','b'],{a:'b',_:[]}],[['-x','3','y'],{x:3,_:['y']}],[['--no-c'],{c:false,_:[]}],[['-abc'],{a:true,b:true,c:true,_:[]}],[['--','--x'],{_:['--x']}],[['--a=0x10'],{a:16,_:[]}],[['--a=1e3'],{a:1000,_:[]}],[['-n5'],{n:5,_:[]}],[['--s=007'],{s:7,_:[]}]];const viol=[];for(const [a,e] of t){const o=mm(a);if(!eq(o,e))viol.push({input:show(a),output:show(o),why:'expected '+show(e),inDomain:true})}return{viol,trials:t.length}}});
fact({lib:'minimist',fn:'parse',id:'mm.nothrow',text:'parse never throws on string arrays; _ is array',source:'law',conf:'high',domain:'string arrays',
 run:(r,N)=>loop(N,()=>Array.from({length:ri(r,0,4)},()=>rstr(r,[...'-=.a_1 x_proto'],7)),(a)=>{const x=safe(()=>mm(a));if(x.e)return{why:'throws',output:x.e};if(!Array.isArray(x.v._))return{why:'_ not array',output:show(x.v)}})});
fact({lib:'minimist',fn:'parse',id:'mm.bigint',text:'numeric-looking arg beyond float precision keeps exact value',source:'law: no silent precision loss',conf:'low',domain:'outside',
 run:(r,N)=>{const o=mm(['--a=12345678901234567890']);return{viol:typeof o.a==='number'&&String(o.a)!=='12345678901234567890'?[{input:'--a=12345678901234567890',output:show(o),why:'silently rounded to a float',inDomain:false}]:[],trials:1}}});
// ---------- strip-json-comments
const jv=(r,d=0)=>{const k=r();if(d>2||k<.3)return pick(r,[1,-2.5,'s','a//b','a/*b*/c','x\\"y//z',true,null,'']);if(k<.6)return Array.from({length:ri(r,0,3)},()=>jv(r,d+1));const o={};for(let i=0;i<ri(r,0,3);i++)o[pick(r,['a','b','//k','/*'])+ri(r,0,3)]=jv(r,d+1);return o};
fact({lib:'strip-json-comments',fn:'stripJsonComments',id:'sj.json_unchanged',text:'valid JSON without comments is returned unchanged',source:'README',conf:'high',domain:'valid JSON',
 run:(r,N)=>loop(N,()=>JSON.stringify(jv(r),null,r()<.5?2:0),(s)=>{const o=sj(s);if(o!==s)return{why:'changes comment-free JSON',output:show(o)}})});
fact({lib:'strip-json-comments',fn:'stripJsonComments',id:'sj.comment_removed',text:'JSON.parse(strip(json with comments)) equals original value',source:'README',conf:'high',domain:'valid JSON + comments in whitespace',
 run:(r,N)=>loop(N,()=>{const v=jv(r);const s=JSON.stringify(v,null,2);const withc=s.replace(/\n/g,()=>pick(r,['\n','// c\n','/* c */\n','/* a\nb */\n','//\n']));return{v,withc}},({v,withc})=>{const o=safe(()=>JSON.parse(sj(withc)));if(o.e||!eq(o.v,v))return{why:'comment stripping changed value',output:show(o)}})});
fact({lib:'strip-json-comments',fn:'stripJsonComments',id:'sj.whitespace_len',text:'default keeps length and line count',source:'README (replace comments with whitespace)',conf:'high',domain:'any string',
 run:(r,N)=>loop(N,()=>rstr(r,[...'/*"\\\n abc,]}{ ','//'],14),(s)=>{const o=sj(s);if(o.length!==s.length)return{why:'length changed',output:show(o)};if(o.split('\n').length!==s.split('\n').length)return{why:'line count changed',output:show(o)}})});
fact({lib:'strip-json-comments',fn:'stripJsonComments',id:'sj.idem',text:'strip is idempotent',source:'law',conf:'high',domain:'any string',
 run:(r,N)=>loop(N,()=>rstr(r,[...'/*"\\\n a,]}{ ','//'],14),(s)=>{const o=sj(s);if(sj(o)!==o)return{why:'not idempotent',output:show(o)+' -> '+show(sj(o))}})});
fact({lib:'strip-json-comments',fn:'stripJsonComments',id:'sj.trailing',text:'trailingCommas:true removes comma before ] or }',source:'README',conf:'high',domain:'valid JSONC',
 run:(r,N)=>loop(N,()=>{const v=jv(r);return{v,s:JSON.stringify(v).replace(/([\]}])/g,',$1').replace(/\[,/g,'[').replace(/\{,/g,'{')}},({v,s})=>{const o=safe(()=>JSON.parse(sj(s,{trailingCommas:true})));if(o.e||!eq(o.v,v))return{why:'trailing comma strip wrong',output:show(o)+' src '+s}})});
// ---- oracle: npm's own semver (reference implementation of the intended semantics)
const SV2=R('C:/Program Files/nodejs/node_modules/npm/node_modules/semver');
const rv=r=>ri(r,0,3)+'.'+ri(r,0,3)+'.'+ri(r,0,3);
const rr=r=>{const k=r();const a=rv(r);const p=a.split('.');
  if(k<.12)return '^'+a; if(k<.24)return '~'+a; if(k<.34)return '^'+p[0]+'.'+p[1]; if(k<.42)return '~'+p[0]+'.'+p[1]; if(k<.5)return p[0]+'.x'; if(k<.56)return p[0]+'.'+p[1]+'.x'; if(k<.62)return '*';
  if(k<.7)return pick(r,['>','>=','<','<=','='])+a; if(k<.76)return a+' - '+rv(r); if(k<.8)return p[0]; if(k<.84)return p[0]+'.'+p[1]; if(k<.88)return pick(r,['>','>=','<','<='])+p[0]+'.'+p[1];
  return rr0(r)+' || '+rr0(r)};
const rr0=r=>pick(r,['^','~','>=','<','='])+rv(r);
fact({lib:'compare-versions',fn:'satisfies',id:'cv.oracle_sat',text:'satisfies(v, range) equals npm semver.satisfies for release versions and npm ranges',source:'README claims npm version ranges; oracle = npm semver',conf:'high',domain:'release versions, npm ranges',
 run:(r,N)=>loop(N*3,()=>[rv(r),rr(r)],([v,g])=>{const e=SV2.satisfies(v,g);const x=safe(()=>cv.satisfies(v,g));if(x.e)return{why:'throws on npm range "'+g+'"',output:x.e};if(x.v!==e)return{why:'differs from npm semver for range "'+g+'"',output:show(x.v)+' vs npm '+e}})});
fact({lib:'compare-versions',fn:'compareVersions',id:'cv.oracle_cmp',text:'compareVersions equals semver.compare for strict versions (with prerelease)',source:'semver.org; oracle=npm semver',conf:'high',domain:'strict semver',
 run:(r,N)=>loop(N*2,()=>[sem(r).split('+')[0],sem(r).split('+')[0]],([a,b])=>{if(!SV2.valid(a)||!SV2.valid(b))return;const e=SV2.compare(a,b);const x=cv.compareVersions(a,b);if(x!==e)return{why:'differs from npm semver compare',output:x+' vs '+e}})});
fact({lib:'fast-diff',fn:'diff',id:'fd.wf_nocrash',text:'well-formed UTF-16 inputs never crash (stack overflow)',source:'law: valid input never throws',conf:'high',domain:'well-formed strings',
 run:(r,N)=>loop(N*3,()=>[rstr(r,['a','b',' ','\n','\ud83d\ude00','\ud83d\ude01','\u00e9'],14),rstr(r,['a','b',' ','\n','\ud83d\ude00','\ud83d\ude01','\u00e9'],14)],([a,b])=>{const x=safe(()=>fd(a,b));if(x.e)return{why:'throws on well-formed input',output:x.e}})});
fact({lib:'fast-diff',fn:'diff',id:'fd.lone_nocrash',text:'any JS string (incl lone surrogates) never crashes',source:'law: total on strings',conf:'medium',domain:'outside (malformed UTF-16)',
 run:(r,N)=>loop(N*3,()=>[rstr(r,DS,10),rstr(r,DS,10)],([a,b])=>{const x=safe(()=>fd(a,b));if(x.e)return{why:'throws on string with lone surrogate',output:x.e,inDomain:false}})});

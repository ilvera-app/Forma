import fs from 'fs';
const p=(process.env.FORMA_MIGRATION_ROOT + '/in1/ts/specs3.mjs');
const L=fs.readFileSync(p,'utf8').split('\n');
const i=L.findIndex(l=>l.includes("id:'sq.bash_parse'"));
// find end: line before '// ---- ngeohash aimed'
const j=L.findIndex(l=>l.startsWith('// ---- ngeohash aimed'));
const BS=String.fromCharCode(92);
const body=[
"fact({lib:'shell-quote',fn:'parse',id:'sq.bash_parse',text:'parse(s) equals bash word splitting for strings of plain words, quotes and escapes (no $, globs, operators)',source:'README; oracle = real bash (one script file per case)',conf:'medium',domain:'quotes+escapes+spaces only',",
" run:(r,N)=>{const A=['a','b',' ','1',String.fromCharCode(9),String.fromCharCode(34),String.fromCharCode(39),String.fromCharCode(92),'\\u00e9','.','-','_'];const viol=[];let t=0;for(let i=0;i<Math.min(N,120);i++){const s=rstr(r,A,9);const x=runBash('printf \"[%s]\" x '+s+String.fromCharCode(10));if(x.status!==0)continue;const got=x.stdout.toString('utf8');const p=safe(()=>sq.parse('x '+s)).v;if(!p)continue;t++;const mine=p.map(w=>'['+w+']').join('');if(mine!==got&&viol.length<6)viol.push({input:show(s),output:show(mine),why:'bash gives '+show(got),inDomain:true})}return{viol,trials:t}}});"
];
L.splice(i,j-i,...body);
fs.writeFileSync(p,L.join('\n'));

import {createRequire} from 'module';
const R=createRequire((process.env.FORMA_MIGRATION_ROOT + '/rb1/deps/node_modules/x.js'));
const B=(process.env.FORMA_MIGRATION_ROOT + '/rb1/repos/');
for (const [n,f] of [['compare-versions','lib/umd/index.js'],['color-diff','index.cjs'],['shell-quote','index.js'],['jsesc','jsesc.js'],['suncalc','suncalc.cjs'],['leb128','index.js'],['kind-of','index.js'],['ngeohash','main.js'],['fast-diff','diff.js'],['strip-json-comments',null],['tinyduration',null],['content-type',null],['range-parser',null],['markdown-table',null]]) {
  try { const m = f? R(B+n+'/package/'+f) : await import('file:///'+B+n+'/package/'+({'strip-json-comments':'index.js','tinyduration':'dist/index.js','content-type':'dist/index.js','range-parser':'dist/index.js','markdown-table':'index.js'})[n]); console.log(n, typeof m, Object.keys(m)); } catch(e){console.log(n,'ERR',e.message.slice(0,100))}
}

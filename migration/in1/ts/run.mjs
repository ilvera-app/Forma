import {runAll} from './fw.mjs';
import fs from 'fs';
const which=process.argv.slice(2);
for(const w of which) await import('./'+w+'.mjs');
const N=+(process.env.N||300);
const res=await runAll(N);
const tag=which.join('_');
fs.writeFileSync((process.env.FORMA_MIGRATION_ROOT + '/in1/out/res_')+tag+'.json',JSON.stringify(res,null,1));
for(const r of res) console.log((r.nViol?'VIOL ':'ok   ')+r.lib+' '+r.id+' n='+r.trials+(r.nViol?' viol='+r.nViol+' :: '+r.viol[0].why+' | in='+r.viol[0].input.slice(0,90)+' | out='+String(r.viol[0].output).slice(0,90):''));

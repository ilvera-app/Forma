const fs=require('fs');const [a,b]=process.argv.slice(2);
const L=f=>fs.readFileSync(f,'utf8').trim().split('\n').map(JSON.parse);
const A=L(a),B=L(b);let diff=0,ca=0,cb=0,ma=0,mb=0,wa=0,wb=0;
A.forEach((x,i)=>{const y=B[i];ca+=x.checks;cb+=y.checks;ma+=x.ms;mb+=y.ms;wa+=(x.built&&!x.right)?1:0;wb+=(y.built&&!y.right)?1:0;
 const same=x.built===y.built&&x.prog===y.prog&&x.cant===y.cant&&x.checks===y.checks&&x.rounds===y.rounds&&x.right===y.right;
 if(!same){diff++;console.log('DIFF',i,x.name,x.built,y.built,x.checks,y.checks,x.cant,y.cant)}});
console.log(`programs ${A.length} differing ${diff}; built ${A.filter(x=>x.built).length}/${B.filter(x=>x.built).length}; WRONG ${wa}/${wb}; checks ${ca}/${cb}; ms ${ma}/${mb}; checks/s ${(ca/ma*1000).toFixed(1)} -> ${(cb/mb*1000).toFixed(1)}; speedup ${(ma/mb).toFixed(2)}x`);

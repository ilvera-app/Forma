// random arguments (small, medium, huge, huge-negative) -> V8's sin/cos/tan/asin/acos/atan/atan2/pow bit patterns
import fs from 'fs';
const dv=new DataView(new ArrayBuffer(8)); const bits=(x)=>{dv.setFloat64(0,x);return dv.getBigUint64(0).toString(16)};
let s=1234567; const r=()=>{s=(s*1103515245+12345)&0x7fffffff;return s/0x7fffffff};
const xs=[];for(let i=0;i<60000;i++){const k=i%6;xs.push(k==0?(r()-.5)*10:k==1?(r()-.5)*1e3:k==2?(r()-.5)*1e7:k==3?(r()-.5)*Math.pow(10,r()*300):k==4?Math.pow(2,r()*1023)*(r()<.5?-1:1):(r()-.5)*1e22)}
let out=[];for(const x of xs){const y=(r()-.5)*40; out.push([x,Math.sin(x),Math.cos(x),Math.tan(x),Math.asin(x/1e3%1),Math.acos(x/1e3%1),Math.atan(x),Math.atan2(y,x),Math.pow(Math.abs(x%100),y%8)].map(bits).join(' ')+' '+bits(y)+' '+bits(x/1e3%1));}
fs.writeFileSync('tests/trig_cases.txt',out.join('\n'));

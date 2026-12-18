import {R,P,rng,ri,pick,rstr} from './fw.mjs';const fd=R(P('fast-diff','diff.js'));
let a="😀\nb\ude00\ud83dé\ud83da",b="\ud83d \ude00\n\nc";
const bad=(x,y)=>{try{fd(x,y);return false}catch(e){return /call stack/.test(e.message)}};
console.log(bad(a,b));
let ch=true;while(ch){ch=false;for(let i=0;i<a.length;i++){const t=a.slice(0,i)+a.slice(i+1);if(bad(t,b)){a=t;ch=true;break}}for(let i=0;i<b.length;i++){const t=b.slice(0,i)+b.slice(i+1);if(bad(a,t)){b=t;ch=true;break}}}
console.log(JSON.stringify([a,b]));

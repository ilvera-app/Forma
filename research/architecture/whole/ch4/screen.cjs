/* Offline local evaluation. Chromium's own sandbox stays enabled. No native execution of site code. */
'use strict';
const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const {chromium} = require('./vendor/node_modules/playwright-core');
const root = path.join(__dirname,'raw','front');
const sha = data => crypto.createHash('sha256').update(data).digest('hex');
const read = f => JSON.parse(fs.readFileSync(path.join(root,f)));
const hashFile = f=>sha(fs.readFileSync(f));
const origin = 'https://preview.invalid';
const target = path.join(root,'screens');
const types = {js:'application/javascript',mjs:'application/javascript',json:'application/json',
  css:'text/css',html:'text/html; charset=utf-8',svg:'image/svg+xml',gif:'image/gif',png:'image/png',
  jpg:'image/jpeg',jpeg:'image/jpeg',webp:'image/webp',ico:'image/x-icon',avif:'image/avif',
  woff2:'font/woff2',woff:'font/woff',ttf:'font/ttf',eot:'application/vnd.ms-fontobject',txt:'text/plain'};
const policy = ["default-src 'none'", "script-src 'self' 'unsafe-inline'", "style-src 'self' 'unsafe-inline'",
  "font-src 'self' data:", "img-src 'self' data: blob:", "worker-src 'none'", "media-src 'none'", "frame-src 'none'",
  "object-src 'none'", "connect-src 'self'", "base-uri 'none'", "form-action 'none'", "frame-ancestors 'none'"].join('; ');
function safeFile(info) {
  if(!/^[a-f0-9]{64}\.[A-Za-z0-9]+$/.test(info.local)) throw Error('unexpected asset key');
  const bytes=fs.readFileSync(path.join(root,'static',info.local));
  if(sha(bytes)!==info.digest) throw Error('asset mismatch');
  return bytes;
}
async function inspect(browser,site,entries,size,mode,write) {
  const [width,height]=size;
  const route=sha(site+':'+width);
  const dest=path.join(target,route+'.json');
  const key=sha(JSON.stringify([hashFile(__filename),browser.version(),entries,width,height,mode]));
  if(write&&fs.existsSync(dest)) {
    const data=JSON.parse(fs.readFileSync(dest));
    if(data.key!==key||hashFile(path.join(target,route+'.png'))!==data.image) throw Error('inconsistent earlier capture');
    return data;
  }
  const sources=new Map(entries.map(([name,info])=>['/'+name.slice(site.length+1),info]));
  if(!sources.has('/index.html')) throw Error('no root document');
  const context=await browser.newContext({offline:true,serviceWorkers:'block',acceptDownloads:false,
    baseURL:origin,viewport:{width,height},screen:{width,height},locale:'en-US',timezoneId:'UTC',colorScheme:'light',
    javaScriptEnabled:mode==='page',deviceScaleFactor:1,reducedMotion:'reduce'});
  const events={external:0,absent:0,errors:0,served:0,failed_reads:0};
  try{
    await context.route('**/*',async r=>{
      const req=r.request();
      try{
        const u=new URL(req.url());
        if(u.origin!==origin||req.method()!=='GET'||req.resourceType()==='media'){
          events.external++;return await r.abort();
        }
        let name=decodeURIComponent(u.pathname);
        if(name.endsWith('/')) name+='index.html';
        if(!sources.has(name)) { events.absent++;return await r.fulfill({status:404,body:''});}
        const rec=sources.get(name);
        const ext=rec.local.split('.').at(-1);
        if(!types[ext]) {events.absent++;return await r.abort();}
        const body=safeFile(rec);
        events.served++;
        return await r.fulfill({status:200,body,contentType:types[ext],headers:{
          'Content-Security-Policy':policy,'Cache-Control':'no-store','Permissions-Policy':'camera=(), microphone=(), geolocation=(), payment=(), autoplay=()'}});
      }catch(e){events.failed_reads++;try{await r.abort();}catch{}}
    });
    await context.routeWebSocket('**/*',w=>w.close());
    const p=await context.newPage();
    context.on('page',other=>{if(other!==p) other.close().catch(()=>{});});
    p.setDefaultTimeout(7500);
    p.on('dialog',d=>d.dismiss().catch(()=>{}));
    p.on('pageerror',()=>{events.errors++;});
    const res=await p.goto(origin+'/',{waitUntil:'load',timeout:18000});
    if(!res||res.status()!==200||!p.url().startsWith(origin+'/')) throw Error('no local document');
    await p.waitForTimeout(1400);
    const image=await p.screenshot({fullPage:false,animations:'disabled',timeout:9000});
    const metrics=await p.evaluate(()=>{
      if(!document.body) return null;
      const W=innerWidth,H=innerHeight;
      let top=0,under=0,links=0,visible=0,clipped=0,overflow=0,txt=0;
      const styles=new Set(),hues=new Set();
      for(const el of [...document.querySelectorAll('h1,h2,h3,h4,p,li,a,span,button,label')].slice(0,2000)){
        const rect=el.getBoundingClientRect();
        const s=getComputedStyle(el);
        if(rect.width<=0||rect.height<=0||s.visibility==='hidden'||s.display==='none'||Number(s.opacity)<.01)continue;
        visible++;
        if(rect.bottom>0&&rect.top<H)top++;else under++;
        if(rect.left< -2||rect.right>W+2)overflow++;
        if(el.scrollWidth>el.clientWidth+3&&el.clientWidth>0&&['hidden','clip'].includes(s.overflowX))clipped++;
        if(/^(A|BUTTON)$/.test(el.tagName))links++;
        if((el.innerText||'').trim())txt++;
        styles.add(s.fontFamily+'|'+s.fontSize+'|'+s.fontWeight);
        hues.add(s.color);
      }
      const pics=[...document.images].filter(el=>{const b=el.getBoundingClientRect();return b.width>0&&b.height>0&&b.top<H&&b.bottom>0;});
      return {page_width:document.documentElement.scrollWidth,height:document.documentElement.scrollHeight,
        top,under,links,visible,clipped,overflow,txt,styles:styles.size,hues:hues.size,
        images:pics.length,broken:pics.filter(item=>!item.complete||!item.naturalWidth).length,
        text:document.body.innerText.slice(0,24000)};
    });
    if(!metrics||events.failed_reads)throw Error('capture failed');
    const blob={key,route,width,height,metrics,events,image:sha(image),version:browser.version()};
    if(write){
      fs.writeFileSync(path.join(target,route+'.png'),image,{flag:'wx'});
      fs.writeFileSync(dest,JSON.stringify(blob),{flag:'wx'});
    }
    return blob;
  }finally{await context.close();}
}
async function main(){
  const dry=process.argv.includes('--preview');
  const extra=process.argv.includes('--review');
  const listing=extra?read('manifest-unrated.json'):{...read(dry?'manifest-roots.json':'manifest-rated.json'),...read('manifest-linked.json')};
  const sites=Object.keys(read(extra?'manifest-review-roots.json':'manifest-roots.json')).map(k=>k.split('/').slice(0,3).join('/')).sort((a,b)=>sha(a).localeCompare(sha(b)));
  if(!dry)fs.mkdirSync(target,{recursive:true});
  const browser=await chromium.launch({channel:'chrome',headless:true,chromiumSandbox:true,
    args:['--disable-background-networking','--disable-extensions','--disable-sync','--no-default-browser-check','--disable-component-update','--disable-notifications','--no-first-run','--disable-features=MediaRouter','--autoplay-policy=user-gesture-required']});
  let failed=0;
  try{
    const rows={};
    for(const site of dry?sites.slice(0,2):sites){
      const entries=Object.entries(listing).filter(([k])=>k.startsWith(site+'/'));
      rows[site]=[];
      for(const size of [[1360,820],[390,844]]){
        let data;
        for(let trial=0;trial<2;trial++){
          try{data=await inspect(browser,site,entries,size,'page',!dry);break;}
          catch(e){if(trial===1)console.log('unavailable',sha(site).slice(0,8),size[0],String(e).slice(0,135));}
        }
        if(!data){failed++;rows[site].push(null);continue;}
        rows[site].push(data.route);
        if(dry)console.log(size,data.metrics.top,data.metrics.text.length,data.events);
      }
      if(Object.keys(rows).length%10===0)console.log('observed',Object.keys(rows).length,failed);
    }
    if(!dry){
      const manifest={rows,failed,code:hashFile(__filename),browser:browser.version(),conditions:hashFile(path.join(__dirname,'frontier.md'))};
      const final=path.join(root,extra?'screens-review.json':'screens.json');
      if(!fs.existsSync(final))fs.writeFileSync(final,JSON.stringify(manifest),{flag:'wx'});
      else if(JSON.stringify(manifest)!==fs.readFileSync(final,'utf8'))throw Error('changed measurement');
    }
    console.log('sites',Object.keys(rows).length,'missing',failed);
  }finally{await browser.close();}
}
main().catch(e=>{console.error(e);process.exitCode=1;});

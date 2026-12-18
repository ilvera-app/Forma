/* Observe locally generated pages in Chrome. No network, page scripts or project files. */
'use strict';
const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const { chromium } = require('../../Forma-research/architecture/whole/ch4/vendor/node_modules/playwright-core');
const sha = bytes => crypto.createHash('sha256').update(bytes).digest('hex');
const sizes = [[1200,820],[375,800]];
async function measure(page, text, width, height, output) {
  await page.setViewportSize({width,height});
  await page.setContent(text,{waitUntil:'domcontentloaded'});
  const metrics = await page.evaluate(async () => {
    await document.fonts.ready;
    const boxes = [...document.querySelectorAll('[data-box]')].map(e=>{
      const r=e.getBoundingClientRect();
      return {name:e.dataset.box,left:r.left,right:r.right,top:r.top,bottom:r.bottom,
              hidden:getComputedStyle(e).visibility!=='visible'||r.width===0||r.height===0};
    });
    let overlaps=[];
    for(const a of boxes) for(const b of boxes) {
      if(a.name>=b.name)continue;
      if(Math.min(a.right,b.right)-Math.max(a.left,b.left)>1 &&
         Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top)>1) overlaps.push([a.name,b.name]);
    }
    const luma = rgb=>rgb.slice(0,3).map(v=>v/255).map(v=>v<=.04045?v/12.92:((v+.055)/1.055)**2.4)
      .reduce((a,v,i)=>a+v*[.2126,.7152,.0722][i],0);
    const color=s=>s.match(/[.\d]+/g).map(Number);
    const contrast=[...document.querySelectorAll('[data-copy]')].map(e=>{
      let bg=e;
      while(bg.parentElement && color(getComputedStyle(bg).backgroundColor)[3]===0)bg=bg.parentElement;
      const a=luma(color(getComputedStyle(e).color));
      const b=luma(color(getComputedStyle(bg).backgroundColor));
      return (Math.max(a,b)+.05)/(Math.min(a,b)+.05);
    });
    return {boxes,overlaps,contrast,scroll:document.documentElement.scrollWidth,
            height:document.documentElement.scrollHeight,heading:document.querySelector('h1')?.textContent,
            note:document.querySelector('[data-box="note"]')?.innerText};
  });
  const image=await page.screenshot({path:output,fullPage:false,animations:'disabled'});
  return {width,height,metrics,image:sha(image),bytes:image.length};
}
async function run(){
  const folder=path.resolve(process.argv[2]);
  const count=Number(process.argv[3]);
  if(!Number.isInteger(count)||count<1||count>32)throw Error('invalid page count');
  const browser=await chromium.launch({channel:'chrome',headless:true,chromiumSandbox:true,
      args:['--disable-background-networking','--disable-sync','--no-first-run']});
  try {
    const context=await browser.newContext({offline:true,serviceWorkers:'block',acceptDownloads:false,
      javaScriptEnabled:false,deviceScaleFactor:1,locale:'en-US',timezoneId:'UTC',reducedMotion:'reduce'});
    await context.route('**/*',route=>route.abort());
    const page=await context.newPage();
    const seen=[];
    for(let i=0;i<count;i++){
      const text=fs.readFileSync(path.join(folder,i+'.html'),'utf8');
      if(text.length>200000||!text.startsWith('<!doctype html>'))throw Error('invalid page');
      const observations=[];
      for(const [w,h] of sizes){
        observations.push(await measure(page,text,w,h,path.join(folder,i+'-'+w+'.png')));
      }
      seen.push({observations,source:sha(text),browser:browser.version()});
    }
    fs.writeFileSync(path.join(folder,'camera.json'),JSON.stringify(seen));
    await context.close();
  } finally { await browser.close(); }
}
run().catch(e=>{console.error(e);process.exitCode=1;});

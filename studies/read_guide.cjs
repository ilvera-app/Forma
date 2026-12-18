/* Offline integration checks for the shipped workshop. No installed server or external requests. */
'use strict';
const fs=require('node:fs');
const path=require('node:path');
const assert=require('node:assert/strict');
const {pathToFileURL,fileURLToPath}=require('node:url');
const {chromium}=require('../../Forma-research/architecture/whole/ch4/vendor/node_modules/playwright-core');
const root=path.resolve(__dirname,'..');
const file=path.resolve(root,process.argv[2]||'START.html');
const dest=path.join(root,'results','viewer',process.argv[3]||'initial');
const origin=pathToFileURL(file);
const checks=[], errors=[], links=new Set();
async function run(){
 fs.mkdirSync(dest,{recursive:true});
 const browser=await chromium.launch({channel:'chrome',headless:true,chromiumSandbox:true,
  args:['--disable-background-networking','--disable-sync','--no-first-run']});
 try{
  const c=await browser.newContext({offline:true,serviceWorkers:'block',acceptDownloads:false,
    deviceScaleFactor:1,locale:'en-US',timezoneId:'UTC',reducedMotion:'reduce'});
  const p=await c.newPage();
  p.setDefaultTimeout(5000);
  p.on('pageerror',e=>{errors.push(e.message);console.error(e.message)});
  p.on('console',e=>{if(e.type()==='error')errors.push(e.text())});
  p.on('request',req=>{if(!req.url().startsWith('file:'))errors.push('External resource requested')});
  p.setDefaultTimeout(5000);
  await p.goto(origin.href);
  const screens=[[1440,940],[1280,790],[1024,840],[768,980],[390,844],[320,720]];
  const menu=await p.locator('.steps a,.nav a').evaluateAll(a=>Array.from(new Set(a.map(t=>t.hash))));
  console.log(menu);
  assert(menu.length>=8);
  for(const [w,h] of screens){
   await p.setViewportSize({width:w,height:h});
   for(const route of menu){
    await p.goto(origin.href+route);
    await p.waitForFunction(token=>document.querySelector('.steps a[aria-current]')?.hash===token||
      !document.querySelector('.steps')&&document.querySelector('.nav a[aria-current]')?.hash===token,route);
    const record=await p.evaluate(async()=>{
      await document.fonts.ready;
      await Promise.all([...document.images].map(e=>e.decode()));
      const bad=[...document.querySelectorAll('a,button,output,pre,.lab,.card,.box,td,p,h1,h2')].filter(e=>
         e.clientWidth&&e.scrollWidth-e.clientWidth>3).map(e=>[e.tagName,e.className,e.scrollWidth-e.clientWidth]);
      return {page:location.hash,full:document.body.scrollWidth,height:document.body.scrollHeight,bad,
                 links:[...document.links].filter(e=>e.target).map(x=>x.href)}
    });
    for(const a of record.links)links.add(a);
    delete record.links;
    if(record.full>w+1||record.bad.length)console.log(w,record);
    checks.push({width:w,...record});
    if([1440,390].includes(w)||[320,1280].includes(w)&&route==='#invoice'){
      await p.screenshot({path:path.join(dest,route.slice(1)+'-'+w+'.png'),fullPage:true,animations:'disabled'});
    }
    const click=async selector=>p.locator(selector).click();
    if(route==='#invoice'){
      assert.equal(await p.locator('#fee').textContent(),'15¢');
      await click('#negative');
      assert.equal(await p.locator('#fee').textContent(),'0¢');
      await click('#reset');
      await p.locator('#rate').press('ArrowRight');
      assert.equal(await p.locator('#fee').textContent(),'18¢');
    }else if(route==='#learning'){
      assert.equal(await p.locator('#dayStock').innerText(),'11');
      assert.equal(await p.locator('#endStock').innerText(),'6');
      await click('#vSwap');
      assert.equal(await p.locator('#dayStock').innerText(),'13');
      assert.equal(await p.locator('#endStock').innerText(),'6');
      await click('#emptyHistory');
      assert((await p.locator('#priorStatus').innerText()).includes('Hold'));
      await click('#warmHistory');
      assert((await p.locator('#priorStatus').innerText()).includes('Checked preview'));
      await click('#undoHistory');
      assert((await p.locator('#priorStatus').innerText()).includes('Hold'));
      await click('#vClear');
      assert.equal(await p.locator('#dayStock').innerText(),'0');
      await p.locator('#days').fill('x,+4');
      assert(!(await p.locator('#receiptStock').isVisible()));
      await p.locator('#days').fill('-99,-99,-99,-99,-99,-99');
      assert.equal(await p.locator('#dayStock').innerText(),'−2,079');
      assert(await p.locator('body').evaluate(n=>n.scrollWidth<=window.innerWidth+1));
      await click('#vReset');
      assert.equal(await p.locator('#dayStock').innerText(),'11');
    }else if(route==='#limits'){
      assert((await p.locator('#proofView').innerText()).includes('Different results'));
      await click('#border');assert((await p.locator('#proofView').innerText()).includes('Equal in this case'));
    }else if(route==='#retry'){
      await click('#mode0');assert((await p.locator('#traces').innerText()).includes('2 entries'));
      await click('#mode2');assert((await p.locator('#traces').innerText()).includes('179'));
    }else if(route==='#covers'){
      await click('#slim');await click('#thumb0');
      await p.locator('#plate').evaluate(e=>e.decode());
      assert((await p.locator('#plate').getAttribute('src')).endsWith('1-375.png'));
      await click('#wide');
    }else if(route==='#inside'){
      await p.locator('#moment').selectOption('0');
      assert((await p.locator('#mind').innerText()).includes('expressions'));
    }
   }
  }
  await p.locator('.nav a').first().click();
  await p.locator('.actionbar .next').click();
  await p.waitForSelector('a[href="#revise"][aria-current="step"]');
  await p.locator('.prev').click();
  await p.waitForSelector('a[href="#invoice"][aria-current="step"]');
  const absent=[...links].filter(x=>!fs.existsSync(fileURLToPath(x))).map(x=>path.relative(root,fileURLToPath(x)));
  const summary={screens:screens.length,layouts:checks.length,measurements:checks,errors,targets:links.size,absent,
         browser:browser.version()};
  fs.writeFileSync(path.join(dest,'checks.json'),JSON.stringify(summary,null,2));
  console.log('Layouts',checks.length,'errors',errors,'missing',absent);
  assert(!errors.length && checks.every(x=>x.full<=x.width+1&&!x.bad.length));
  if(process.argv.includes('--final'))assert(!absent.length);
  await c.close();
 }finally{await browser.close()}
}
run().catch(e=>{console.error(e);process.exitCode=1;});

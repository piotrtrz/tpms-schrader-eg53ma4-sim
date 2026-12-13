const assert = require('node:assert/strict');
const puppeteer = require('puppeteer');
const {pathToFileURL} = require('node:url');
const path = require('node:path');
(async()=>{
 const browser=await puppeteer.launch({args:process.env.CONTAINER?['--no-sandbox']:[]});
 try {
  const page=await browser.newPage();
  const errors=[];
  page.on('pageerror',err=>errors.push(err.message));
  await page.setViewport({width:1280,height:910});
  await page.goto(pathToFileURL(path.resolve('web/index.html')).href);
  const text=sel=>page.$eval(sel,el=>el.textContent);
  const click=sel=>page.click(sel);
  const checkLabels=async()=>{
    assert.equal(await text('#stage'),'Parowanie czujników');
    assert.match(await text('#sweep'),/Automatyczne parowanie/);
    assert.deepEqual(await page.$$eval('.wheel label',els=>els.map(el=>el.textContent)),
      ['Lewy przód','Prawy przód','Prawy tył','Lewy tył']);
    assert.equal(await page.$('footer'),null);
  };
  assert.match(await text('#stage'),/cykliczna/);
  assert(await page.$eval('#randomize',el=>el.disabled));
  await click('#stop');
  await checkLabels();
  await page.screenshot({path:'desktop.png',fullPage:true});
  const led = i=>click('#led button:nth-child('+(i+1)+')');
  const selectedLed = i=>page.waitForFunction(n=>document.querySelector('#led').children[n].getAttribute('aria-pressed')==='true',{},i);
  await selectedLed(0);
  await led(1);
  assert.match(await text('#ledInfo'), /30 s/);
  await click('#units button:last-child');
  await click('.wheel button:last-child');
  assert.equal(await text('.readout b'),'265');
  assert.equal(await page.$('#counts'),null);
  assert.equal(await text('#pressureLabel'),'Ciśnienie w czterech kołach');
  assert(!(await text('body')).includes('Liczba czujników'));
  assert.equal(await page.$$eval('.wheel:not([hidden])',els=>els.length),4);
  assert(await page.$eval('#next',el=>el.disabled));
  await click('summary');
  const readIds=()=>page.$$eval('#ids input',els=>els.map(el=>el.value));
  const before=await readIds();
  await click('#randomize');
  const generated=await readIds();
  assert.equal(new Set(generated).size,4);
  assert(generated.every(id=>!before.includes(id)&&/^[0-9A-F]{6}$/.test(id)));
  const setId=value=>page.$eval('#id0',(el,v)=>{el.value=v;el.dispatchEvent(new Event('input'))},value);
  for(const bad of ['000000','ffffff','ABC','zzzzzz',generated[1]]){
    await setId(bad);
    assert(await page.$eval('#save',el=>el.disabled));
  }
  await setId(generated[0].toLowerCase());
  await click('#save');
  await page.evaluate(()=>{
    const saved=JSON.parse(localStorage.getItem(key));
    if('count' in saved)throw Error('Unexpected count');
    localStorage.setItem(key,JSON.stringify({...saved,count:1,values:[265,240,250,280]}));
  });
  await page.reload();
  assert.deepEqual(await readIds(),generated);
  await click('#stop');
  assert.deepEqual(await page.$$eval('.readout b',els=>els.map(el=>el.textContent)),['2,65','2,40','2,50','2,80']);
  await selectedLed(1);
  assert.equal(await text('.readout b'),'2,65');
  await click('#sweep');
  assert.match(await text('#stage'),/^Automatyczne parowanie/);
  assert.match(await text('#hint'),/6 sekund na koło/);
  await led(2);
  await selectedLed(2);
  await page.waitForFunction(()=>document.querySelector('#stage').textContent.includes('Prawy przód'));
  assert(await page.evaluate(()=>last-started>=6000));
  await click('#stop');
  await page.reload();
  assert.deepEqual(await readIds(),generated);
  await selectedLed(2);
  await page.setViewport({width:390,height:844,isMobile:true,hasTouch:true});
  await click('#stop');
  await checkLabels();
  assert(await page.$eval('#sweep',el=>el.scrollWidth<=el.clientWidth && el.offsetHeight<=48));
  await page.screenshot({path:'mobile.png',fullPage:true});
  await click('#periodic');
  assert.match(await text('#stage'),/cykliczna/);
  await click('#stop');
  await click('#next');
  await click('#next');
  assert.match(await text('#stage'),/Prawy przód/);
  await click('#stop');
  for(let i=1;i<=4;i++){
    await click('#next');
    assert((await text('#stage')).includes(i+' z 4'));
  }
  assert.match(await text('#next'),/Włącz cykl/);
  await click('#next');
  assert.match(await text('#stage'),/cykliczna/);
  assert.match(await text('#hint'),/30 s/);
  assert(await page.$eval('#next',el=>el.hidden));
  await page.evaluate(()=>{last-=30000;demoTick()});
  assert.match(await text('#hint'),/30 s/);
  await click('#stop');
  await click('#next');
  await page.evaluate(()=>{started-=59000;demoTick()});
  await click('#next');
  assert.match(await text('#hint'),/Pozostało 1 s/);
  await page.evaluate(()=>{started-=1000;demoTick()});
  assert.match(await text('#stage'),/Minął czas/);
  await page.$eval('#p0',el=>{el.value='5.01';el.dispatchEvent(new Event('input'))});
  assert(await page.$eval('#save',el=>el.disabled));
  await page.setViewport({width:320,height:680,isMobile:true,hasTouch:true});
  assert(await page.evaluate(()=>document.body.scrollWidth<=innerWidth));
  await page.$eval('#p0',el=>{el.value='2,43';el.dispatchEvent(new Event('input'))});
  assert.equal(await text('.readout b'),'2,43');
  assert.equal(await page.$eval('#save',el=>el.disabled),false);
  // Exercise the on-device adapter without networking or a real radio.
  const html=require('node:fs').readFileSync('web/index.html','utf8')
    .replace('const device = false;', 'const device = true;');
  const state={count:4,ids:['000123','ABCD12','000987','456789'],values:[240,250,260,270],rev:42,mode:'idle',step:0,led:0};
  const calls=[];
  await page.setRequestInterception(true);
  page.on('request',req=>{
    const url=new URL(req.url());
    if(url.pathname==='/')return req.respond({contentType:'text/html; charset=utf-8',body:html});
    if(url.pathname!=='/api/state')return req.respond({status:404});
    let status=200;
    if(req.method()==='POST'){
      assert.equal(req.headers()['x-studio'],'1');
      const p=new URLSearchParams(req.postData());
      assert(!p.has('count'));
      calls.push(p.get('action'));
      if(p.get('action')==='led')state.led=Number(p.get('led'));
      else if(p.get('rev')!==String(state.rev))status=409;
      else{
        ++state.rev;
        if(p.get('action')==='save'){
          state.values[0]=Number(p.get('p0'));
          state.ids=state.ids.map((_,i)=>p.get('id'+i));
        }
        if(p.get('action')==='periodic'){state.mode='periodic';state.left=30;}
        if(p.get('action')==='learn'){state.mode='learn';state.step=1;state.left=60;}
        if(p.get('action')==='next'&&state.step===state.count){
          state.mode='periodic';state.step=0;state.left=30;
        }
        if(p.get('action')==='stop'){state.mode='idle';state.step=0;}
      }
    }
    return req.respond({status,contentType:'application/json',body:JSON.stringify(state)});
  });
  await page.goto('http://192.168.4.1/');
  await page.waitForFunction(()=>!document.querySelector('#next').disabled);
  await checkLabels();
  assert.equal(await text('.readout b'),'2,40');
  await click('.wheel button:last-child');
  await click('summary');
  assert.deepEqual(await readIds(),state.ids);
  await setId('00abcd');
  state.led=2;
  await selectedLed(2);
  await led(1);
  await selectedLed(1);
  assert.equal(await text('.readout b'),'2,45');
  assert.equal(state.values[0],240);
  await click('#save');
  await page.waitForFunction(()=>!document.querySelector('#next').disabled);
  assert.equal(state.values[0],245);
  assert.equal(state.ids[0],'00ABCD');
  await click('#next');
  await page.waitForFunction(()=>!document.querySelector('#stop').hidden);
  assert.match(await text('#stage'),/Lewy przód/);
  await led(2);
  await selectedLed(2);
  assert.equal(state.rev,44);
  assert.match(await text('#stage'),/Lewy przód/);
  state.step=2; ++state.rev;
  await page.waitForFunction(()=>document.querySelector('#stage').textContent.includes('Prawy przód'));
  state.left=17;
  await page.waitForFunction(()=>document.querySelector('#hint').textContent.includes('17 s'));
  assert.match(await text('#next'),/Następne koło/);
  state.step=4; ++state.rev;
  await page.waitForFunction(()=>document.querySelector('#next').textContent.includes('Włącz cykl'));
  await click('#next');
  await page.waitForFunction(()=>document.querySelector('#stage').textContent.includes('cykliczna'));
  assert.match(await text('#hint'),/30 s/);
  await click('#stop');
  await page.waitForFunction(()=>document.querySelector('#stop').hidden);
  await click('#periodic');
  await page.waitForFunction(()=>document.querySelector('#stage').textContent.includes('cykliczna'));
  assert.deepEqual(calls,['led','save','learn','led','next','stop','periodic']);
  assert.deepEqual(errors,[]);
  console.log('PASS');
 }finally{await browser.close();}
})().catch(err=>{console.error(err);process.exitCode=1});

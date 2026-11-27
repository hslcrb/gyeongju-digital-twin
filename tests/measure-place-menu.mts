/** Compare real bundles. BEFORE_DIST/AFTER_DIST can share the exact GLBs in AFTER_DIST. */
import assert from 'node:assert/strict';
import {createReadStream} from 'node:fs';
import {stat} from 'node:fs/promises';
import {createServer} from 'node:http';
import type {AddressInfo} from 'node:net';
import {extname,resolve,sep} from 'node:path';
import {chromium,type Browser} from 'playwright-core';

const after=resolve(process.env.AFTER_DIST??'dist');
const before=resolve(process.env.BEFORE_DIST??'');
assert(process.env.BEFORE_DIST,'Set BEFORE_DIST to the exact baseline production directory');
const roots={before,after};
const usableModels=new Set(['gyeongju.glb','city-detail.glb','daereungwon-exterior.glb','cheonmachong-portal.glb']);
const mime:Record<string,string>={'.html':'text/html','.js':'text/javascript','.css':'text/css','.glb':'model/gltf-binary','.json':'application/json'};
const server=createServer(async(req,res)=>{
 const url=new URL(req.url??'/','http://localhost'),match=/^\/(before|after)\/(.*)$/.exec(url.pathname);
 if(!match)return res.writeHead(404).end();
 const variant=match[1]==='before'?'before':'after';
 const filename=match[2]||'index.html';
 if(filename.endsWith('.glb')&&!usableModels.has(filename)||filename==='gyeongju-forest.bin')return res.writeHead(404).end();
 const dir=roots[variant];
 const paths=[resolve(dir,filename),resolve(after,filename)];
 if(!paths[0].startsWith(dir+sep)||!paths[1].startsWith(after+sep))return res.writeHead(400).end();
 for(const p of paths){
  if(!await stat(p).then(f=>f.isFile(),()=>false))continue;
  if(filename==='index.html'){
   const buf=await import('node:fs/promises').then(m=>m.readFile(p,'utf8'));
   res.writeHead(200,{'content-type':'text/html'});
   // Vite output has root-relative script tags. Let each side load its own bundle.
   return res.end(buf.replace(/(["'])\/(assets\/[^"']+)/g,'$1/'+variant+'/$2'));
  }
  res.writeHead(200,{'content-type':mime[extname(p)]??'application/octet-stream'});
  return createReadStream(p).pipe(res);
 }
 return res.writeHead(404).end();
});
type ListenerWindow=Window&{__menuClicks?:WeakMap<EventTarget,number>};
async function inspect(browser:Browser,base:string,variant:'before'|'after',touch:boolean){
 const page=await browser.newPage({viewport:touch?{width:390,height:844}:{width:1140,height:760},hasTouch:touch,isMobile:touch,reducedMotion:'reduce'});
 await page.addInitScript(()=>{
   const claims=new WeakMap<EventTarget,number>();(window as ListenerWindow).__menuClicks=claims;
   const original=EventTarget.prototype.addEventListener;
   EventTarget.prototype.addEventListener=function(this:EventTarget,type:string,listener:EventListenerOrEventListenerObject|null,options?:boolean|AddEventListenerOptions){
     if(type==='click')claims.set(this,(claims.get(this)??0)+1);
     original.call(this,type,listener,options);
   };
 });
 try{
  const errors:string[]=[];page.on('pageerror',e=>errors.push(e.message));
  // Absolute app GLB URLs and resources should be routed to the variant server prefix.
  await page.route('**/*',route=>{
   const u=new URL(route.request().url());
   if(u.origin===base&&!/^\/(before|after)\//.test(u.pathname)){u.pathname='/'+variant+u.pathname;return route.continue({url:u.toString()});}
   return route.continue();
  });
  await page.goto(base+'/'+variant+'/',{waitUntil:'domcontentloaded'});
  const place=page.getByRole('button',{name:'황리단길',exact:true});await page.locator('#reset:enabled').waitFor({state:'attached',timeout:40000});
  const m=await page.evaluate(()=>{
   const map=(window as ListenerWindow).__menuClicks,d=document.querySelector('#places');
   if(!map||!d)throw Error('Listener instrument unavailable');
   const items=Array.from(d.querySelectorAll('.place-set button'));
   return {buttons:items.length,buttonListeners:items.reduce((a,b)=>a+(map.get(b)??0),0),menuListeners:map.get(d)??0,
    labels:items.map(b=>b.textContent)};
  });
  if(touch)await place.tap();else{await place.focus();await place.press('Enter');}
  assert.equal(await place.getAttribute('aria-current'),'true');
  await page.locator('#map[data-detail="city-detail.glb"]').waitFor({timeout:45000});
  assert.deepEqual(errors,[]);
  return m;
 }finally{await page.close();}
}
await new Promise<void>(r=>server.listen(0,'127.0.0.1',r));
const base='http://127.0.0.1:'+(server.address() as AddressInfo).port;
const browser=await chromium.launch({executablePath:process.env.CHROMIUM,args:['--no-sandbox','--disable-dev-shm-usage','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
try{
 for(const touch of [false,true]){
  const a=await inspect(browser,base,'before',touch),b=await inspect(browser,base,'after',touch);
  assert.deepEqual(a.labels,b.labels);assert(a.buttons>100);assert.equal(a.buttonListeners,a.buttons);
  assert.equal(b.buttonListeners,0);assert.equal(b.menuListeners,a.menuListeners+1);
  console.log(JSON.stringify({touch,buttons:a.buttons,clickListenersBefore:a.buttonListeners+a.menuListeners,clickListenersAfter:b.buttonListeners+b.menuListeners}));
 }
}finally{await browser.close();server.close();}

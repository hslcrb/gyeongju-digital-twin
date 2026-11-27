declare global {interface Window{debugInput:[string,boolean,string|undefined][]}}
import {tcpPort} from './browser-support.ts';
import {loadPlaywright} from './browser-support.ts';
/* Actual production bundle + keyboard event path using local Chromium.
 * Run DEPLOY_DIST=dist PLAYWRIGHT_REQUIRE=playwright-core CHROMIUM=chromium node tests/browser-flight-solid.cjs
 */
const {chromium}=loadPlaywright(process.env.PLAYWRIGHT_REQUIRE);
import {createServer} from "node:http";
import {readFileSync,mkdirSync} from "node:fs";
import {resolve,extname} from "node:path";
import assert from "node:assert/strict";
const root=resolve(process.env.DEPLOY_DIST??'dist');
const shots=process.env.SHOT_DIR;
if(shots)mkdirSync(shots,{recursive:true});
const required=new Set(['gyeongju.glb','city-detail.glb','hwangridan-streetfronts.glb','gyeongju-sipwonppang-frontage.glb','gyeongju-museum-exterior.glb','bulguksa.glb']);
const server=createServer((req,res)=>{try{
 const p=new URL(req.url??'/','http://local').pathname;
 if(p.endsWith('.glb')&&!required.has(p.slice(1)))return res.writeHead(404).end();
 const f=resolve(root,'.'+(p==='/'?'/index.html':p));
 if(!f.startsWith(root+'/'))return res.writeHead(404).end();
 const types: Readonly<Record<string,string>> = {'.html':'text/html','.js':'text/javascript','.css':'text/css','.wasm':'application/wasm','.glb':'model/gltf-binary'};
 if(types[extname(f)])res.setHeader('Content-Type',types[extname(f)]);
 return res.end(readFileSync(f));
}catch{return res.writeHead(404).end()}});
(async()=>{
 await new Promise<void>(r =>server.listen(0,'127.0.0.1',r));
 const browser=await chromium.launch({executablePath:process.env.CHROMIUM??'chromium',headless:true,args:['--no-sandbox','--disable-dev-shm-usage','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
 try{
  const width=Number(process.env.WIDTH)||1280;
  const page=await browser.newPage({viewport:{width,height:820},reducedMotion:'reduce'});
  const errors:string[]=[];page.on('pageerror',e=>errors.push(String(e)));page.on('console',e=>{if(e.type()==='error'&&/shader|compile|validat|INVALID_OPERATION/i.test(e.text()))errors.push(e.text());});
  const get=()=>page.evaluate(()=>({...document.querySelector<HTMLElement>('#map')!.dataset}));
  const state=async()=>{const d=await get();return {position:d.flightPosition,agl:Number(d.flightAgl),mode:d.flight,hit:d.flightObstacle,owner:d.sipwonFrontage,mesh:d.flightObstacleMesh};};
  const sample=async()=>console.log(JSON.stringify(await state()));
  const press=(code:string,type:string)=>page.evaluate(([code,type])=>window.dispatchEvent(new KeyboardEvent(type,{code,key:code.slice(3).toLowerCase(),bubbles:true,cancelable:true})),[code,type]);
  const checkInput=()=>page.evaluate(()=>{window.debugInput=[];window.addEventListener('keydown',e=>window.debugInput.push([e.code,e.defaultPrevented,(e.target instanceof Element?e.target.id:undefined)]));});
  const route='gyeongju-sipwonppang',asset='gyeongju-sipwonppang-frontage.glb';
  await page.goto('http://127.0.0.1:'+tcpPort(server)+'/?date=2026-11-26&light=day&place='+route,{waitUntil:'domcontentloaded'});
  await page.waitForFunction(asset=>document.querySelector<HTMLElement>('#map')?.dataset.detail===asset&&document.querySelector<HTMLElement>('#map')!.dataset.worldStream==='settled',asset,{timeout:90000});
  await page.keyboard.press('f');await page.waitForFunction(()=>document.querySelector<HTMLElement>('#map')!.dataset.flight==='active');
  console.log('start',asset);await sample();await checkInput();
  await page.keyboard.down('q');
  try{await page.waitForFunction(()=>Number(document.querySelector<HTMLElement>('#map')!.dataset.flightAgl)<4.8,{}, {timeout:25000});}
  finally{await page.keyboard.up('q');}
  console.log('low');await sample();
  await press('KeyW','keydown');
  let hit;
  try{
   for(let z=0;z<25;z++){await page.waitForTimeout(750);const st=await state();console.log('push',z,JSON.stringify(st));if(st.hit==='solid')break;}
   console.log('input',await page.evaluate(()=>window.debugInput),errors);
   await page.waitForFunction(()=>document.querySelector<HTMLElement>('#map')!.dataset.flightObstacle==='solid',{}, {timeout:30000});
   hit=await state();assert.match(hit.mesh??'',/^Sipwon_/);console.log('wall',JSON.stringify(hit));await page.waitForTimeout(1200);
   const held=(await state()).position;assert.equal(held,hit.position,'repeated W never crosses');
   if(shots)await page.screenshot({path:resolve(shots,'flight-front-block-'+width+'.png'),animations:'disabled'});
  }finally{await press('KeyW','keyup');}
  await press('KeyS','keydown');
  try{
    await page.waitForFunction(p=>document.querySelector<HTMLElement>('#map')!.dataset.flightPosition!==p,hit.position,{timeout:10000});
  }finally{await press('KeyS','keyup');}
  const retreated=await state();await sample();
  await press('KeyE','keydown');
  try{await page.waitForFunction(()=>Number(document.querySelector<HTMLElement>('#map')!.dataset.flightAgl)>24,{}, {timeout:20000});}
  finally{await press('KeyE','keyup');}
  await press('KeyW','keydown');
  try{
    await page.waitForFunction(()=>Number(document.querySelector<HTMLElement>('#map')!.dataset.flightPosition?.split(',')[0])<-121,{}, {timeout:16000});
  }finally{await press('KeyW','keyup');}
  const over=await state();console.log('over',JSON.stringify(over));assert.notEqual(over.hit,'solid');
  assert.notEqual(over.position,retreated.position);assert.ok(over.agl>15);
  if(shots)await page.screenshot({path:resolve(shots,'flight-over-roof-'+width+'.png'),animations:'disabled'});
  await page.keyboard.press('Escape');assert.equal((await state()).mode,'off');
  if(process.env.MOUNTAIN){
    await page.getByRole('button',{name:'토함산',exact:true}).evaluate(e=>(e as HTMLElement).click());
    await page.keyboard.press('f');
    await page.waitForFunction(()=>document.querySelector<HTMLElement>('#map')!.dataset.flight==='active',{}, {timeout:10000});
    const mountain=await state(),floor=Number((await get()).flightFloor);assert.ok(floor>300);
await press('ShiftLeft','keydown');await press('KeyQ','keydown');
    try{
      await page.waitForFunction(()=>+(document.querySelector<HTMLElement>('#map')!.dataset.flightAgl??Infinity)<3.25,{}, {timeout:45000});
      await page.waitForTimeout(400);
      const summit=await state();assert.ok(summit.agl>=3.19&&summit.agl<=3.25);
      console.log('mountain',JSON.stringify({mountain,floor,summit}));
      if(shots)await page.screenshot({path:resolve(shots,'flight-mountain-floor-'+width+'.png'),animations:'disabled'});
    }finally{await press('KeyQ','keyup');await press('ShiftLeft','keyup');}
    await page.keyboard.press('Escape');assert.equal((await state()).mode,'off');
  }
  assert.deepEqual(errors,[]);
 }finally{await browser.close();server.close();}
})().catch(e=>{console.error(e);server.close();process.exitCode=1});

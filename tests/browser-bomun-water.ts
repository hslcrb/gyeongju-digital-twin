declare global {interface Window{__realLakePose(eye:number[],target:number[]):{floor:number}}}
import {tcpPort} from './browser-support.ts';
import {loadPlaywright} from './browser-support.ts';
/* Actual viewer. A blocked optional GLB exercises the original-water fallback with the same camera. */
const {chromium}=loadPlaywright(process.env.PLAYWRIGHT_REQUIRE);
import {createServer} from "node:http";
import {readFileSync,mkdirSync} from "node:fs";
import {extname,resolve} from "node:path";
import assert from "node:assert/strict";
const src=resolve(process.env.WORK_DIST||'dist'), out=resolve(process.env.SHOT_DIR||'bomun-proof');
mkdirSync(out,{recursive:true});
const date='2026-11-26';
const time=Array.from({length:24},(_,i)=>date+'T'+String(i).padStart(2,'0')+':00');
const weather=JSON.stringify({timezone:'Asia/Seoul',hourly:{time,weather_code:time.map(()=>0),cloud_cover:time.map(()=>6),visibility:time.map(()=>24000),precipitation:time.map(()=>0)}});
const assets=new Set(['gyeongju.glb','bomun-water.glb','bomun-north-shore.glb','bomun-mulneoul.glb','bomun-stage-exterior.glb','bomun-north-verge.glb','bomun-woodland.glb']);
const mime: Readonly<Record<string,string>> = {'.html':'text/html','.js':'text/javascript','.css':'text/css','.glb':'model/gltf-binary','.wasm':'application/wasm'};
const server=createServer((req,res)=>{
 try{
  const p=new URL(req.url??'/','http://localhost').pathname;
  if(p==='/api/weather')return res.writeHead(200,{'Content-Type':'application/json'}).end(weather);
  if(p.endsWith('.glb')&&!assets.has(p.split('/').at(-1)??'')||p.startsWith('/forest-')||p.endsWith('gyeongju-forest.bin'))return res.writeHead(404).end();
  const f=resolve(src,'.'+(p==='/'?'/index.html':p));if(!f.startsWith(src+'/'))return res.writeHead(404).end();
  if(mime[extname(f)])res.setHeader('Content-Type',mime[extname(f)]);
  res.end(readFileSync(f));
 }catch{res.writeHead(404).end();}
});
async function snap(page:import('playwright-core').Page,scene:import('playwright-core').Locator,path:string){
 const clip=await scene.boundingBox();assert(clip);
 assert.ok(clip);
 for(let i=0;i<3;i++){
  try{return await page.screenshot({clip,path,timeout:30000});}
  catch(e){if(i===2)throw e;await page.waitForTimeout(250);}
 }
}
(async()=>{
 await new Promise<void>(r =>server.listen(0,'127.0.0.1',r));
 const base='http://127.0.0.1:'+tcpPort(server);
 const browser=await chromium.launch({executablePath:process.env.CHROMIUM||'chromium',headless:true,
   args:['--no-sandbox','--disable-dev-shm-usage','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
 try{
   if(process.env.BOMUN_POSE_PROOF==='1'){
     const p=await browser.newPage({viewport:{width:900,height:620},reducedMotion:'reduce'});
     const errors:string[]=[];
     p.on('pageerror',e=>errors.push(String(e)));
     p.on('console',e=>{if(e.type()==='error'&&/shader|compile|validat|INVALID_OPERATION/i.test(e.text()))errors.push(e.text())});
     await p.goto(base+'/?date='+date+'&light=day&place=bomun');
     await p.waitForFunction(()=>{const d=document.querySelector<HTMLElement>('#map')!.dataset;return d.bomunWater==='verified'&&d.worldStream==='settled'&&window.__realLakePose;},null,{timeout:90000});
     // Test-only initial position; real controls and DSM are then left untouched.
     const initial=await p.evaluate(()=>window.__realLakePose([5.038,.202,-1.771],[5.070,.208,-1.757]));
     assert.ok(initial.floor> .186&&initial.floor<.189,JSON.stringify(initial));
     const scene=p.locator('#scene'),map=p.locator('#map');
     await snap(p,scene,out+'/actual-above.png');
     await p.locator('#flight-toggle').evaluate(n=>(n as HTMLElement).click());
     await p.waitForFunction(()=>document.querySelector<HTMLElement>('#map')!.dataset.flight==='active',null,{timeout:20000});
     await p.keyboard.down('q');
     await p.waitForFunction(()=>Number(document.querySelector<HTMLElement>('#map')!.dataset.flightPosition?.split(',')[1])<193.5,null,{timeout:25000});
     await p.keyboard.up('q');
     const below=await map.evaluate(n=>({...(n as HTMLElement).dataset}));
     assert.equal(below.bomunWater,'verified');
     assert.ok(Number(below.flightAgl)>=3.2);
     // Look up through the transmissive window rather than along the DSM horizon.
     const clip=await scene.boundingBox();assert(clip);
     await p.mouse.move(clip.x+clip.width*.50,clip.y+clip.height*.22);
     await p.mouse.down();await p.mouse.move(clip.x+clip.width*.50,clip.y+clip.height*.57,{steps:5});await p.mouse.up();
     await snap(p,scene,out+'/actual-below.png');
     await p.keyboard.down('q');await p.waitForFunction(()=>Number(document.querySelector<HTMLElement>('#map')!.dataset.flightAgl)<=3.21,null,{timeout:25000});
     await p.waitForTimeout(500);await p.keyboard.up('q');
     const floor=await map.evaluate(n=>({...(n as HTMLElement).dataset}));
     assert.equal(floor.flightAgl,'3.20');
     assert.equal(floor.flightFloor,below.flightFloor);
     assert.deepEqual(errors,[]);
     console.log({initial,below:below.flightPosition,flightAgl:below.flightAgl,clamped:floor.flightPosition,clampedAgl:floor.flightAgl,errors});
     await p.close();
   }else for(const [width,height,place,mode] of ([
     [900,620,'bomun','before'],[900,620,'bomun','after'],
     [900,620,'bomun-north-shore','before'],[900,620,'bomun-north-shore','after'],
     [390,660,'bomun-north-shore','mobile']
   ] as const).filter(x=>(!process.env.BOMUN_WIDTH||x[0]===Number(process.env.BOMUN_WIDTH))&&(!process.env.BOMUN_CASE||x[2]+':'+x[3]===process.env.BOMUN_CASE))){
     const p=await browser.newPage({viewport:{width,height},isMobile:width===390,hasTouch:width===390,reducedMotion:'reduce'});
     const errors:string[]=[];
     p.on('pageerror',e=>errors.push(String(e)));
     p.on('console',e=>{if(e.type()==='error'&&/shader|compile|validat|INVALID_OPERATION/i.test(e.text()))errors.push(e.text())});
     if(mode==='before')await p.route(/bomun-water\.glb(?:\?|$)/,r=>r.fulfill({status:404,body:''}));
     await p.goto(base+'/?date='+date+'&light=day&place='+place,{waitUntil:'domcontentloaded'});
     await p.waitForFunction(x=>{const d=document.querySelector<HTMLElement>('#map')?.dataset;
       return d?.bomunWater===x&&d.worldStream==='settled';
     },mode==='before'?'fallback':'verified',{timeout:90000});
     const scene=p.locator('#scene'),map=p.locator('#map');
     assert.equal(await scene.getAttribute('data-light'),'day');
     assert.equal(await map.getAttribute('data-bomun-water-motion'),'still');
     const shot=(label:string)=>snap(p,scene,out+'/'+mode+'-'+width+'-'+place+'-'+label+'.png');
     await shot('day');
     if(mode!=='before'&&place==='bomun-north-shore'){
       await shot('still-2');
       await p.emulateMedia({reducedMotion:'no-preference'});
       await p.waitForFunction(()=>document.querySelector<HTMLElement>('#map')?.dataset.bomunWaterMotion==='moving',null,{timeout:30000});
       await shot('moving-1');await p.waitForTimeout(350);await shot('moving-2');
       await p.emulateMedia({reducedMotion:'reduce'});
       await p.waitForFunction(()=>document.querySelector<HTMLElement>('#map')?.dataset.bomunWaterMotion==='still',null,{timeout:30000});
       await p.locator('#street-light').evaluate(e=>(e as HTMLElement).click());
       await p.waitForFunction(()=>document.querySelector<HTMLCanvasElement>('#scene')!.dataset.light==='night',null,{timeout:18000});
       await shot('night');
       assert.equal(await map.getAttribute('data-bomun-water'),'verified');
     }
     assert.deepEqual(errors,[]);console.log({width,place,mode,errors});
     await p.close();
   }
 }finally{await browser.close();server.close();}
})().catch(e=>{console.error(e);server.close();process.exitCode=1;});

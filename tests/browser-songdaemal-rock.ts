import {tcpPort} from './browser-support.ts';
import {loadPlaywright} from './browser-support.ts';
const {chromium}=loadPlaywright(process.env.PLAYWRIGHT_REQUIRE);
import {createServer} from "node:http";
import {existsSync,readFileSync,mkdirSync} from "node:fs";
import {extname,resolve} from "node:path";
import assert from "node:assert/strict";
const dist=resolve(process.env.DIST||'dist'), assets=resolve(process.env.ASSETS||'assets'), out=resolve(process.env.SHOT_DIR||'coast-proof');
mkdirSync(out,{recursive:true});
const set=new Set(['gyeongju.glb','gampo.glb','gampo-nature-coast.glb','songdaemal-lighthouse-exterior.glb','songdaemal-rock-shore.glb']);
const mime: Readonly<Record<string,string>> = {'.html':'text/html','.js':'text/javascript','.css':'text/css','.glb':'model/gltf-binary','.wasm':'application/wasm'};
const server=createServer((req,res)=>{try{
  const path=new URL(req.url??'/','http://localhost').pathname;
  const n=path.split('/').at(-1);
  if(path==='/api/weather'||path.endsWith('.glb')&&!set.has(n??'')||path.includes('forest-')||path.endsWith('gyeongju-forest.bin'))
    return res.writeHead(404).end();
  const lookup=path==='/'?'/index.html':path;
  const f=resolve(dist,'.'+lookup),g=resolve(assets,'.'+lookup);
  if(!f.startsWith(dist+'/')||!g.startsWith(assets+'/'))return res.writeHead(404).end();
  if(mime[extname(f)])res.setHeader('Content-Type',mime[extname(f)]);
  return res.end(readFileSync(existsSync(f)?f:g));
}catch{return res.writeHead(404).end()}});
(async()=>{
 await new Promise<void>(r =>server.listen(0,'127.0.0.1',r));
 const browser=await chromium.launch({executablePath:process.env.CHROMIUM||'chromium',headless:true,
  args:['--no-sandbox','--disable-dev-shm-usage','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
 try{
  for(const [mode,width,blocked] of ([
    ['before',850,'songdaemal-rock-shore.glb'],['after',850,null],['mobile',390,null],
    ['missing-host',390,'gampo.glb'],
  ] as const).filter(r=>!process.env.CASE||r[0]===process.env.CASE)){
   const p=await browser.newPage({viewport:{width,height:600},hasTouch:width===390,isMobile:width===390,reducedMotion:'reduce'});
   const errors:string[]=[];
   p.on('pageerror',e=>errors.push(String(e)));
   p.on('console',e=>{if(e.type()==='error'&&/shader|compile|validat|INVALID_OPERATION/i.test(e.text()))errors.push(e.text())});
   if(blocked)await p.route(new RegExp('/'+blocked+'(?:\\?|$)'),r=>r.fulfill({status:404,body:''}));
   await p.goto('http://127.0.0.1:'+tcpPort(server)+'/?place=songdaemal-rock-shore&date=2026-11-26&light=day', {waitUntil:'domcontentloaded'});
   await p.waitForFunction(()=>document.querySelector<HTMLElement>('#map')?.dataset.worldStream==='settled',null,{timeout:90000});
   const data=()=>p.locator('#map').evaluate(n=>({...(n as HTMLElement).dataset}));
   const d=await data();
   assert.equal(d.rockShore,mode==='before'?undefined:mode==='missing-host'?'waiting':'verified');
   const shot=async (label:string)=>{
    const clip=await p.locator('#scene').boundingBox();assert.ok(clip);
    for(let i=0;i<3;i++)try{return await p.screenshot({clip,path:out+'/'+mode+'-'+label+'.png',timeout:30000});}
      catch(e){if(i===2)throw e;await p.waitForTimeout(250);}
   };
   if(mode!=='missing-host')await shot('fixed');
   if(mode==='after'||mode==='mobile'){
     assert.equal(d.seaWaves,'still');
     await shot('fixed-2');
     await p.emulateMedia({reducedMotion:'no-preference'});
     await p.waitForFunction(()=>document.querySelector<HTMLElement>('#map')?.dataset.seaWaves==='moving',null,{timeout:15000});
     await shot('wave-a');await p.waitForTimeout(420);await shot('wave-b');
   }
   assert.deepEqual(errors,[]);
   console.log({mode,width,rockShore:d.rockShore,seaWaves:d.seaWaves,errors});
   await p.close();
  }
 }finally{await browser.close();server.close();}
})().catch(e=>{console.error(e);server.close();process.exitCode=1;});

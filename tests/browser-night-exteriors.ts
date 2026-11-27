import {tcpPort} from './browser-support.ts';
import {loadPlaywright} from './browser-support.ts';
/* Paired local production bundles; no live endpoint or external weather. */
const {chromium}=loadPlaywright(process.env.PLAYWRIGHT_REQUIRE);
import {createServer} from "node:http";
import {readFileSync,mkdirSync} from "node:fs";
import {resolve,extname} from "node:path";
import assert from "node:assert/strict";
const date='2026-11-26';
const shotDir=resolve(process.env.SHOT_DIR??'night-exterior-check');mkdirSync(shotDir,{recursive:true});
const days=[...new Set([date,new Date(Date.now()+32400000).toISOString().slice(0,10)])];
const time=days.flatMap(d=>Array.from({length:24},(_,i)=>d+'T'+String(i).padStart(2,'0')+':00'));
const weather=JSON.stringify({timezone:'Asia/Seoul',hourly:{time,weather_code:time.map(()=>0),cloud_cover:time.map(()=>5),visibility:time.map(()=>23000),precipitation:time.map(()=>0)}});
let root:string;
const required=new Set(['gyeongju.glb','city-detail.glb','hwangridan-streetfronts.glb','gyeongju-sipwonppang-frontage.glb','gyeongju-museum-exterior.glb','bulguksa.glb']);
const types: Readonly<Record<string,string>> = {'.html':'text/html','.js':'text/javascript','.css':'text/css','.wasm':'application/wasm','.glb':'model/gltf-binary'};
const server=createServer((req,res)=>{try{
  const p=new URL(req.url??'/','http://localhost').pathname;
  if(p==='/api/weather')return res.writeHead(200,{'Content-Type':'application/json'}).end(weather);
  if(p.endsWith('.glb')&&!required.has(p.slice(1))||p.startsWith('/forest-')||p.endsWith('gyeongju-forest.bin'))return res.writeHead(404).end();
  const f=resolve(root,'.'+(p==='/'?'/index.html':p));if(!f.startsWith(root+'/'))return res.writeHead(404).end();
  if(types[extname(f)])res.setHeader('Content-Type',types[extname(f)]);
  return res.end(readFileSync(f));
}catch{return res.writeHead(404).end()}});
(async()=>{
 await new Promise<void>(r =>server.listen(0,'127.0.0.1',r));
 const shot=process.env.WIDTH||'900';
 const width=Number(shot);
 for(const variant of (process.env.VARIANT?[process.env.VARIANT]:['before','after'])){
  root=resolve(variant==='before'?(process.env.BASELINE_DIST??'baseline/dist'):(process.env.CANDIDATE_DIST??'dist'));
  const browser=await chromium.launch({executablePath:process.env.CHROMIUM??'chromium',headless:true,args:['--no-sandbox','--disable-dev-shm-usage','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
  try{
   const page=await browser.newPage({viewport:{width,height:700},reducedMotion:'reduce'});
   const errors:string[]=[];
   page.on('pageerror',e=>errors.push(String(e)));
   page.on('console',e=>{if(e.type()==='error'&&/shader|compile|validat|INVALID_OPERATION/i.test(e.text()))errors.push(e.text())});
   for(const [route,asset] of [['gyeongju-sipwonppang','gyeongju-sipwonppang-frontage.glb'],['museum','gyeongju-museum-exterior.glb'],['bulguksa','bulguksa.glb']]){
    await page.goto('http://127.0.0.1:'+tcpPort(server)+'/?date='+date+'&light=day&place='+route+'&quiet=1',{waitUntil:'domcontentloaded'});
    await page.waitForFunction(asset=>document.querySelector<HTMLElement>('#map')?.dataset.detail===asset&&document.querySelector<HTMLElement>('#map')!.dataset.worldStream==='settled',asset,{timeout:90000});
    const dataset=()=>page.locator('#scene').evaluate(n=>({...n.dataset}));
    const a=await dataset();assert.equal(a.light,'day');if(variant==='after')assert.equal(a.nightExteriorWeight,'0.000');
    await page.waitForTimeout(700);
    await page.screenshot({path:shotDir+'/'+width+'-'+route+'-'+variant+'-day.png',animations:'disabled'});
    // Fixed same existing night time, controls and current camera.
    await page.locator('#street-light').evaluate(e=>(e as HTMLElement).click());
    await page.waitForFunction(()=>document.querySelector<HTMLCanvasElement>('#scene')!.dataset.light==='night',{}, {timeout:12000});
    await page.waitForTimeout(1100);
    const b=await dataset();assert.equal(b.light,'night');
    if(variant==='after')assert.ok(Number(b.nightExteriorWeight)>.66,JSON.stringify(b));
    await page.screenshot({path:shotDir+'/'+width+'-'+route+'-'+variant+'-night.png',animations:'disabled'});
    assert.deepEqual(errors,[]);
    console.log(width,variant,route,a.skyPreset,b.skyPreset,b.nightExteriorWeight??'original');
   }
  }finally{await browser.close();}
 }
 server.close();
})().catch(e=>{console.error(e);server.close();process.exitCode=1;});

import {tcpPort} from './browser-support.ts';
declare global {interface Window{savedWeatherCanvas:HTMLCanvasElement|null}}
import {loadPlaywright} from './browser-support.ts';
// Manual real-WebGL comparison: npm run build, then set PLAYWRIGHT_REQUIRE,
// CHROMIUM if needed, and SHOT_DIR. This server never contacts the forecast provider.
import {createServer} from "node:http";
import {readFile,mkdir} from "node:fs/promises";
import {resolve,join,extname,sep} from "node:path";
import assert from "node:assert/strict";
const {chromium}=loadPlaywright(process.env.PLAYWRIGHT_REQUIRE);
const root=resolve('dist'), out=resolve(process.env.SHOT_DIR??'out/night-weather');
const fixedDate='2026-11-26';
const cases:Record<string,number[]>={
  clear:[0,4,45000,0],
  fog:[48,4,150,0],
  rain:[65,4,10000,7],
  snow:[75,4,5000,1],
};
const media:Record<string,string>={'.html':'text/html','.css':'text/css','.js':'text/javascript','.jpg':'image/jpeg','.glb':'model/gltf-binary'};
async function run(){
 await mkdir(out,{recursive:true});
 const srv=createServer(async(req,res)=>{
  try {
   const u=new URL(req.url??'/','http://127.0.0.1');
   if(u.pathname==='/api/weather'){
    const label=new URL(req.headers.referer??'http://localhost').searchParams.get('fixture');
    const [code,cover,visibility,precipitation]=cases[label??'clear']??cases.clear;
    const current=new Date(Date.now()+32400000).toISOString().slice(0,10);
    const time=[...new Set([current,fixedDate])].flatMap(day=>Array.from({length:24},(_,i)=>day+'T'+String(i).padStart(2,'0')+':00'));
    return res.writeHead(200,{'Content-Type':'application/json','Cache-Control':'no-store'}).end(JSON.stringify({
      timezone:'Asia/Seoul',hourly:{time,weather_code:time.map(()=>code),cloud_cover:time.map(()=>cover),
        visibility:time.map(()=>visibility),precipitation:time.map(()=>precipitation)},
    }));
   }
   const f=resolve(root,'.'+(u.pathname==='/'?'/index.html':u.pathname));
   if(!f.startsWith(root+sep))return res.writeHead(404).end();
   const data=await readFile(f);res.writeHead(200,{'Content-Type':media[extname(f)]??'application/octet-stream'}).end(data);
  }catch{res.writeHead(404).end();}
 });
 await new Promise<void>(r=>srv.listen(0,'127.0.0.1',r));
 let browser;
 try {
  browser=await chromium.launch({executablePath:process.env.CHROMIUM,headless:true,
    args:['--no-sandbox','--disable-dev-shm-usage','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
  const width=Number(process.env.WIDTH)||900,baseline=process.env.NIGHT_BASELINE==='1';
  const proof:Record<string,(string|undefined)[]>={};
  for(const label of Object.keys(cases)){
   const page=await browser.newPage({viewport:{width,height:650},reducedMotion:'reduce',deviceScaleFactor:1});
   try{
    const errors:string[]=[];
    page.on('pageerror',err=>errors.push(String(err)));
    page.on('console',msg=>{if(msg.type()==='error'&&/Shader Error|WebGLProgram|INVALID_OPERATION/.test(msg.text()))errors.push(msg.text());});
    // Only the real regional and school geometry are needed by this fixed-lens proof.
    await page.route(/\.glb(?:\?|$)/,route=>/\/(gyeongju|bulguk-kindergarten-exterior)\.glb(?:\?|$)/.test(route.request().url())?route.continue():route.abort());
    const received=page.waitForResponse(r=>r.url().endsWith('/api/weather')&&r.ok());
    await page.goto('http://127.0.0.1:'+tcpPort(srv)+'/?place=bulguk-kindergarten&date='+fixedDate+'&light=night&fixture='+label,{waitUntil:'domcontentloaded'});
    await received;
    await page.waitForFunction(()=>document.querySelector<HTMLElement>('#map')?.dataset.detail==='bulguk-kindergarten-exterior.glb');
    await page.waitForFunction(()=>document.querySelector<HTMLCanvasElement>('#scene')?.dataset.light==='night');
    if(!baseline)await page.waitForFunction(name=>{
      const d=document.querySelector<HTMLCanvasElement>('#scene')!.dataset;
      const m=Number(d.nightStarTransmission);
      return name==='clear'?m===1:(m>=0&&m<.95);
    },label);
    await page.evaluate(()=>{window.savedWeatherCanvas=document.querySelector<HTMLCanvasElement>('#scene');});
    const values=await page.locator('#scene').evaluate(canvas=>[canvas.dataset.skyPreset,canvas.dataset.nightStarTransmission,canvas.dataset.weatherFogDensity]);
    assert.ok(values[0]?.startsWith('night'),values[0]);
    await page.locator('#street-look-up').evaluate(button=>(button as HTMLElement).click());
    await page.waitForTimeout(550);
    assert.equal(await page.evaluate(()=>window.savedWeatherCanvas===document.querySelector<HTMLCanvasElement>('#scene')),true);
    await page.locator('#scene').screenshot({path:join(out,`${width}-${label}.png`),timeout:45000});
    assert.deepEqual(errors,[]);
    proof[label]=values;
   }finally{await page.close();}
  }
  assert.equal(new Set(Object.values(proof).map(row=>row[0])).size,1,'same nightly Blender preset');
  if(!baseline){
   assert.ok(Number(proof.fog[1])<.10&&Number(proof.fog[2])>Number(proof.rain[2]));
   assert.ok(Number(proof.rain[1])<Number(proof.snow[1]));
  }
  console.log(JSON.stringify(proof));
 }finally{await browser?.close();await new Promise(r=>srv.close(r));}
}
run().catch(e=>{console.error(e);process.exitCode=1;});

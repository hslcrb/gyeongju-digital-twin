declare global {interface Window{lastLcp:{time:number;element:string|null}|null}}
import {tcpPort} from '../tests/browser-support.ts';
import {loadPlaywright} from '../tests/browser-support.ts';
/** Paired real Chromium cache test of two Vite build modes; no deployed service is contacted. */
import {createServer} from "node:http";
import {createHash} from "node:crypto";
import {gzipSync} from "node:zlib";
import {readFile} from "node:fs/promises";
import {appendFileSync} from "node:fs";
import {resolve,extname,sep} from "node:path";
import assert from "node:assert/strict";
const {chromium}=loadPlaywright(process.env.PLAYWRIGHT_REQUIRE);
const [unsplit,split,assets='assets']=process.argv.slice(2);
if(!unsplit||!split)throw Error('Provide the two parent folders containing baseline and copy-only builds');
const shapes: Readonly<Record<string,string>> = {
  '.html':'text/html','.css':'text/css','.js':'text/javascript','.jpg':'image/jpeg',
  '.glb':'model/gltf-binary','.bin':'application/octet-stream','.wasm':'application/wasm'
};
const allowed=new Set(['gyeongju.glb','bulguk-kindergarten-exterior.glb','gampo.glb',
  'gampo-nature-coast.glb','munmu-daewangam.glb']);
const routes={
  city:{query:'place=bulguk-kindergarten&light=day',last:'bulguk-kindergarten-exterior.glb'},
  coast:{query:'place=munmu&light=day',last:'munmu-daewangam.glb'},
};
const bandwidth={latency:35,downloadThroughput:1600000,uploadThroughput:500000};
const fixedDate='2026-11-26';
const current=new Date(Date.now()+32400000).toISOString().slice(0,10);
const time=[...new Set([current,fixedDate])].flatMap(day=>Array.from({length:24},(_,i)=>day+'T'+String(i).padStart(2,'0')+':00'));
const sampleWeather=Buffer.from(JSON.stringify({timezone:'Asia/Seoul',hourly:{
  time,weather_code:time.map(()=>0),cloud_cover:time.map(()=>5),visibility:time.map(()=>23000),precipitation:time.map(()=>0)
}}));
let source=resolve(unsplit,'baseline');
const cache=new Map<string,{body:Buffer;tag:string;compress:boolean}>();
const server=createServer(async(request,res)=>{
 try{
   const u=new URL(request.url??'/','http://localhost');
   if(u.pathname==='/api/weather')return res.writeHead(200,{'Content-Type':'application/json','Cache-Control':'no-store'}).end(sampleWeather);
   const code=u.pathname==='/'||u.pathname.startsWith('/assets/');
   if(!code&&!u.pathname.startsWith('/sky/')&&!allowed.has(u.pathname.slice(1)))return res.writeHead(404).end();
   const root=code?source:resolve(assets);
   const file=resolve(root,'.'+(u.pathname==='/'?'/index.html':u.pathname));
   if(!file.startsWith(root+sep))return res.writeHead(404).end();
   const ext=extname(file);
   if(!cache.has(file)){
     const raw=await readFile(file);
     const compress=['.js','.css','.html'].includes(ext);
     const body=compress?gzipSync(raw):raw;
     const tag='"'+createHash('sha256').update(body).digest('hex')+'"';
     cache.set(file,{body,tag,compress});
   }
   const {body,tag,compress}=cache.get(file)!;
   const control=u.pathname.startsWith('/assets/')?'public, max-age=31536000, immutable':'private, no-cache';
   const headers:import('node:http').OutgoingHttpHeaders={'Content-Type':shapes[ext]??'application/octet-stream','Cache-Control':control,ETag:tag};
   if(request.headers['if-none-match']===tag)return res.writeHead(304,headers).end();
   if(compress)headers['Content-Encoding']='gzip';
   headers['Content-Length']=body.length;
   return res.writeHead(200,headers).end(body);
 }catch{return res.writeHead(404).end();}
});
const results=[];
const warmup=parseInt(process.env.REPLICATES??'3',10);
const failures=[];
const checkpoint=(record:object)=>{if(process.env.ROWS_FILE)appendFileSync(process.env.ROWS_FILE,JSON.stringify(record)+'\n');};
const browsers=[
  [390,844],[1280,850],
];
async function get(browser:import('playwright-core').Browser,key:keyof typeof routes,width:number,height:number,round:number,suite:string){
 const context=await browser.newContext({viewport:{width,height},deviceScaleFactor:1,reducedMotion:'reduce'});
 // Do not intercept routes: Playwright routing disables the native HTTP cache.
 const records=[];
 await context.addInitScript(()=>{
   window.lastLcp=null;
   new PerformanceObserver(records=>{
     const entry=records.getEntries().at(-1);
     if(entry)window.lastLcp={time:entry.startTime,element:(entry as PerformanceEntry & {element?:Element}).element?.tagName??null};
   }).observe({type:'largest-contentful-paint',buffered:true});
 });
 try {
   const page=await context.newPage();
   const cdp=await context.newCDPSession(page);
   await cdp.send('Network.enable');
   await cdp.send('Network.emulateNetworkConditions',{offline:false,...bandwidth});
   const {query,last}=routes[key];
   const address='http://127.0.0.1:'+tcpPort(server)+'/?date='+fixedDate+'&'+query;
   for(const [phase,variant] of [['baseline','cold'],['copy-only','next-release']]){
     source=resolve(suite==='split'?split:unsplit,phase);
     await page.goto(address+'&visit='+variant,{waitUntil:'domcontentloaded',timeout:70000});
     await page.waitForFunction(asset=>document.querySelector<HTMLElement>('#map')?.dataset.detail===asset&&
          document.querySelector<HTMLElement>('#map')?.dataset.worldStream==='settled',last,{timeout:70000});
     const streamSettled=await page.evaluate(()=>performance.now());
     await page.waitForTimeout(300);
     const perf=await page.evaluate(()=>{
       const nav=performance.getEntriesByType('navigation')[0] as PerformanceNavigationTiming;
       const resources=(performance.getEntriesByType('resource') as PerformanceResourceTiming[]).filter(x=>!x.name.startsWith('blob:')).map(e=>({
         pathname:new URL(e.name).pathname,transferSize:e.transferSize,encodedBodySize:e.encodedBodySize,
         decodedBodySize:e.decodedBodySize,status:e.responseStatus,duration:e.duration,
       }));
       return {ttfb:nav.responseStart-nav.startTime,loaded:nav.loadEventEnd,
         documentTransfer:nav.transferSize,lcp:window.lastLcp,resources};
     });
     assert.ok(perf.lcp&&perf.lcp.time>0);
     assert.ok(perf.loaded>0,'document load event is missing');
     assert.ok(perf.resources.some(e=>e.pathname==='/'+last&&e.decodedBodySize>0));
     const startJs=perf.resources.filter(e=>/^\/assets\/(index|viewer-three-core)-.*\.js$/.test(e.pathname));
     assert.equal(startJs.length,suite==='split'?2:1);
     records.push({route:key,width,round,suite,variant,streamSettled,...perf,
       jsTransfer:startJs.reduce((n:number,e)=>n+e.transferSize,0),
       goodAssetTransfer:perf.documentTransfer+perf.resources.filter(e=>e.status>=200&&e.status<400).reduce((n:number,e)=>n+e.transferSize,0),
       cachedCore:startJs.some(e=>e.pathname.includes('viewer-three-core')&&e.transferSize===0)});
   }
   return records;
 }finally{await context.close();}
}
(async()=>{
 await new Promise<void>(r =>server.listen(0,'127.0.0.1',r));
 let browser;
 try {
  browser=await chromium.launch({executablePath:process.env.CHROMIUM,headless:true,
      args:['--no-sandbox','--disable-dev-shm-usage','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
  for(const [width,height] of browsers)for(const key of (Object.keys(routes) as (keyof typeof routes)[]))for(let round=1;round<=warmup;round++){
    for(const suite of round%2?['unsplit','split']:['split','unsplit']){
      try{
        const pair=await get(browser,key,width,height,round,suite);
        results.push(...pair);
        for(const row of pair)checkpoint(row);
        console.error('measured',width,key,round,suite);
      }catch(error){
        const bad={route:key,width,round,suite,error:String(error).split('\n')[0]};
        failures.push(bad);checkpoint(bad);console.error(JSON.stringify(bad));
      }
    }
  }
  console.log(JSON.stringify({browser:browser.version(),bandwidth,fixedDate,failures,results},null,2));
 }finally{await browser?.close();await new Promise(r=>server.close(r));}
})().catch(e=>{console.error(e);process.exitCode=1;});

const {createServer}:typeof import('node:http')=require('node:http');
const {readFile}=require('node:fs/promises');
const {resolve,basename}=require('node:path');
const {chromium}:typeof import('playwright-core')=require(process.env.PLAYWRIGHT_REQUIRE||'playwright-core');
const assert:typeof import('node:assert/strict')=require('node:assert/strict');
const [baseline,candidate,assets='assets']=process.argv.slice(2);
if(!baseline||!candidate)throw Error('Usage: node scripts/bench-world-stream.cts BASE_DIST CANDIDATE_DIST [ASSETS]');
const builds={baseline:resolve(baseline),candidate:resolve(candidate)};
const archive=resolve(assets);
const target=new Set(['gyeongju.glb','gyeongju-dong-toll.glb','gyeongju-expressways.glb','gampo-corridor.glb','dong-toll-approach.glb','road-detail.glb',...['northwest','northeast','southwest','southeast','central'].map(x=>'road-network-'+x+'.glb')]);
const software=process.env.CHROMIUM||'chromium';
const types:Record<string,string>={html:'text/html',js:'text/javascript',css:'text/css',glb:'model/gltf-binary',bin:'application/octet-stream',jpg:'image/jpeg',wasm:'application/wasm'};
type RequestEntry={name:string;bytes:number;local:boolean;rank:number};
let phase:keyof typeof builds='baseline',calls=new Map<string,RequestEntry>();
const server=createServer(async(req,res)=>{
 try{
  const path=new URL(req.url??'/','http://127.0.0.1').pathname,name=basename(path);
  const code=path==='/'||path.startsWith('/assets/');
  if(path==='/api/weather'){res.writeHead(404);return res.end()}
  let buf;
  if(!code&&!name.endsWith('.glb')&&!path.startsWith('/sky/')){res.writeHead(404);return res.end()}
  const base=code?builds[phase]:archive;
  const file=resolve(base,'.'+(path==='/'?'/index.html':path));
  if(!file.startsWith(base+require('node:path').sep)){res.writeHead(404);return res.end()}
  buf=await readFile(file);
  if(name.endsWith('.glb')){
   if(!calls.has(name))calls.set(name,{name,bytes:buf.length,local:target.has(name),rank:calls.size+1});
   if(!target.has(name)){ // Exact byte count, but keep software render bounded.
     await new Promise(r=>setTimeout(r,14));
     res.writeHead(404);return res.end();
   }
  }
  res.writeHead(200,{'Content-Type':types[file.split('.').at(-1)??'']||'application/octet-stream','Content-Length':buf.length,'Cache-Control':'no-store'});
  res.end(buf);
 }catch(e){res.writeHead(404);res.end()}
});
(async()=>{await new Promise<void>(r=>server.listen(0,'127.0.0.1',r));
const browser=await chromium.launch({executablePath:software,args:['--no-sandbox','--disable-dev-shm-usage','--use-angle=swiftshader','--enable-unsafe-swiftshader']});try{
 for(const [phaseValue,width] of [['baseline',390],['candidate',390],['candidate',1280],['baseline',1280]] as const){
  phase=phaseValue;calls=new Map();
  const p=await browser.newPage({viewport:{width,height:810},reducedMotion:'reduce'});
  const cdp=await p.context().newCDPSession(p);await cdp.send('Network.enable');
  await cdp.send('Network.emulateNetworkConditions',{offline:false,latency:28,downloadThroughput:800000,uploadThroughput:200000});
  const errors:string[]=[];p.on('pageerror',e=>errors.push(e.message));p.on('console',m=>{if(m.type()==='error'&&/shader|compile|link_status/.test(m.text()))errors.push(m.text())});
  const address=server.address();
  if(!address||typeof address==='string')throw Error('Missing benchmark TCP port');
  await p.goto('http://127.0.0.1:'+address.port+'/?place=dong-toll&light=day',{waitUntil:'domcontentloaded'});
  await p.waitForFunction(()=>document.querySelector<HTMLElement>('#map')?.dataset.dongTollApproach==='verified',{timeout:65000});
  const elapsed=Math.round(await p.evaluate(()=>performance.now()));
  const raster=[...calls.values()],readyRank=Math.max(...raster.filter(x=>x.local).map(x=>x.rank));
  const before=raster.filter(x=>x.rank<=readyRank&&!x.local);
  assert.deepEqual(errors,[]);
  console.log(JSON.stringify({phase,width,elapsed,readyRank,nonLocalBefore:before.length,nonLocalManifestBytes:before.reduce((s,x)=>s+x.bytes,0),required:[...calls.values()].filter(x=>x.local).map(x=>x.name)}));
  await p.close();
 }
}finally{await browser.close();server.close()}})().catch(e=>{console.error(e);server.close();process.exitCode=1});

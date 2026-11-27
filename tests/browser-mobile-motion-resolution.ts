import {tcpPort} from './browser-support.ts';
import {loadPlaywright} from './browser-support.ts';
/* Actual viewer production bundles, genuine Chromium touch input. */
const {chromium}=loadPlaywright(process.env.PLAYWRIGHT_REQUIRE);
import {createServer} from "node:http";
import {readFile,mkdir} from "node:fs/promises";
import {resolve,extname,sep} from "node:path";import assert from "node:assert/strict";
const kinds:Record<string,string>={'.html':'text/html','.js':'text/javascript','.css':'text/css','.glb':'model/gltf-binary','.wasm':'application/wasm','.json':'application/json'};
assert(process.env.BEFORE_DIST&&process.env.AFTER_DIST,'set BEFORE_DIST and AFTER_DIST');
const before=resolve(process.env.BEFORE_DIST),after=resolve(process.env.AFTER_DIST);
const allowed=new Set(['/gyeongju.glb','/city-detail.glb','/hwangridan-streetfronts.glb']);
function serve(dir:string){
 return createServer(async(req,res)=>{
  try{
   const {pathname}=new URL(req.url??'/','http://local');
   if(pathname.endsWith('.glb')&&!allowed.has(pathname))return res.writeHead(404).end();
   const f=resolve(dir,'.'+(pathname==='/'?'/index.html':pathname));
   if(!f.startsWith(dir+sep))return res.writeHead(404).end();
   const body=await readFile(f);res.writeHead(200,{'Content-Type':kinds[extname(f)]||'application/octet-stream'});
   res.end(body);
  }catch{return res.writeHead(404).end();}
 });
}
(async()=>{
const servers=[serve(before),serve(after)];for(const s of servers)await new Promise<void>(r=>s.listen(0,'127.0.0.1',r));
if(process.env.SHOT_DIR)await mkdir(process.env.SHOT_DIR,{recursive:true});
const b=await chromium.launch({executablePath:process.env.CHROMIUM,headless:true,args:['--no-sandbox','--disable-dev-shm-usage','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
try{
 for(const aa of (process.env.AA_PROOF_MODE?[process.env.AA_PROOF_MODE]:['native','edge'])){
  const result=[];
  for(const [idx,s] of servers.entries()){
   const u='http://127.0.0.1:'+tcpPort(s)+'/?place=central-blocks'+(aa==='edge'?'&aa=edge':'');
   const page=await b.newPage({viewport:{width:390,height:844},deviceScaleFactor:3,isMobile:true,hasTouch:true,reducedMotion:'reduce'});
   const errors:string[]=[];page.on('pageerror',e=>errors.push(e.message));page.on('console',e=>{if(e.type()==='error'&&/shader|validate|GL_INVALID/i.test(e.text()))errors.push(e.text());});
   await page.goto(u,{waitUntil:'domcontentloaded'});
   await page.waitForFunction(mode=>document.querySelector<HTMLElement>('#map')?.dataset.antialias===mode,aa);
   await page.waitForFunction(()=>document.querySelector<HTMLElement>('#map')?.dataset.detail==='city-detail.glb',{},{timeout:9000});
   if(idx===1)await page.waitForFunction(()=>document.querySelector<HTMLElement>('#map')?.dataset.renderPixels==='idle-quality');
   const state=()=>page.evaluate(()=>{
    const c=document.querySelector<HTMLCanvasElement>('#scene')!,map=document.querySelector<HTMLElement>('#map')!;const r=c.getBoundingClientRect();const gl=c.getContext('webgl2')!;
    return {mode:map.dataset.renderPixels,aa:map.dataset.antialias,coarse:matchMedia('(pointer:coarse)').matches,
      width:c.width,height:c.height,cssWidth:r.width,cssHeight:r.height,samples:gl.getParameter(gl.SAMPLES),detail:map.dataset.detail};
   });
   const start=await state();assert.equal(start.coarse,true);assert.ok(start.samples>=2);
   const loc=await page.locator('#scene').boundingBox();assert(loc&&loc.width>100);
   const x=loc.x+loc.width*.56,y=loc.y+loc.height*.51;
   if(process.env.SHOT_DIR&&aa==='edge'&&idx===1)await page.screenshot({path:resolve(process.env.SHOT_DIR,'mobile-motion-idle-before-input.png')});
   const cdp=await page.context().newCDPSession(page);
   const touch=(type:'touchStart'|'touchMove'|'touchEnd',X:number,Y:number)=>cdp.send('Input.dispatchTouchEvent',{type,touchPoints:type==='touchEnd'?[]:[{x:X,y:Y}]});
   await touch('touchStart',x,y);
   for(let i=1;i<=8;i++){await touch('touchMove',x+i*7,y+i*2);await page.waitForTimeout(25);}
   if(idx===1)await page.waitForFunction(()=>document.querySelector<HTMLElement>('#map')?.dataset.renderPixels==='mobile-motion');
   const moving=await state();
   assert.equal(moving.aa,aa);assert.equal(moving.samples,start.samples);assert.equal(moving.cssWidth,start.cssWidth);assert.equal(moving.cssHeight,start.cssHeight);
   await touch('touchEnd',x+56,y+16);
   if(idx===1)await page.waitForFunction(()=>document.querySelector<HTMLElement>('#map')?.dataset.renderPixels==='idle-quality');
   const settled=await state();assert.equal(settled.width,start.width);assert.equal(settled.height,start.height);assert.equal(settled.aa,aa);
   if(process.env.SHOT_DIR&&aa==='edge'&&idx===1)await page.screenshot({path:resolve(process.env.SHOT_DIR,'mobile-motion-idle-restored.png')});
   assert.deepEqual(errors,[]);
   result.push({start,moving,settled});await page.close();
  }
  const [A,B]=result,Apx=A.moving.width*A.moving.height,Bpx=B.moving.width*B.moving.height;
  assert.equal(A.moving.width,A.start.width);assert.equal(A.moving.height,A.start.height);
  assert.ok(Bpx<Apx*.56);
  console.log(JSON.stringify({aa,baseline:A,patched:B,movingPixelReduction:1-Bpx/Apx}));
 }
}finally{await b.close();for(const s of servers)s.close();}
})().catch(e=>{console.error(e);process.exit(1)});

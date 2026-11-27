import {tcpPort} from './browser-support.ts';
import {loadPlaywright} from './browser-support.ts';
const {chromium}=loadPlaywright(process.env.PLAYWRIGHT_REQUIRE);
import http from "node:http";
import {readFileSync,writeFileSync,mkdirSync} from "node:fs";
import {resolve,extname,sep} from "node:path";
import assert from "node:assert/strict";
const [baseline,candidate,shot]=process.argv.slice(2);
const noAsset=process.env.BASELINE_WITHOUT_ASSET==='1';
const mime: Readonly<Record<string,string>> = {'.glb':'model/gltf-binary','.js':'text/javascript','.css':'text/css','.json':'application/json','.html':'text/html','.woff2':'font/woff2','.wasm':'application/wasm'};
assert(baseline&&candidate&&shot,'set baseline, candidate, and shot destination');
function serve(root:string,port:number){
 root=resolve(root);
 const s=http.createServer((req,res)=>{
  try{
   const pathname=new URL(req.url??'/','http://localhost').pathname, path=resolve(root,'.'+(pathname==='/'?'/index.html':pathname));
   if(!path.startsWith(root+sep))throw Error('unsafe path');
   res.writeHead(200,{'content-type':mime[extname(path)]||'application/octet-stream'});res.end(readFileSync(path));
  }catch{if(!res.headersSent)res.writeHead(404);res.end();}
 });
 return new Promise<http.Server>(r=>s.listen(port,'127.0.0.1',()=>r(s)));
}
(async()=>{
 const sources=await Promise.all([serve(baseline,0),serve(candidate,0)]);
 mkdirSync(shot,{recursive:true});let browser;
 try{
  browser=await chromium.launch({executablePath:process.env.CHROMIUM,headless:true,args:['--no-sandbox','--disable-dev-shm-usage','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
  for(const [index,server] of sources.entries()){
   if(process.env.SHOT_VERSION&&Number(process.env.SHOT_VERSION)!==index)continue;
   for(const width of (process.env.SHOT_WIDTH?[Number(process.env.SHOT_WIDTH)]:[390,1280])){
    const page=await browser.newPage({viewport:{width,height:width===390?844:820},reducedMotion:'reduce'});
    const errors:string[]=[],loads:number[]=[];
    page.on('pageerror',e=>errors.push(String(e)));
    page.on('console',m=>{if(m.type()==='error'&&/shader|INVALID_OPERATION|VALIDATE_STATUS/i.test(m.text()))errors.push(m.text())});
    page.on('response',r=>{if(new URL(r.url()).pathname==='/daldongnae-exterior.glb')loads.push(r.status());});
    await page.goto('http://127.0.0.1:'+tcpPort(server)+'/?date=2026-11-27&light=day&place=daldongnae-exterior',{waitUntil:'domcontentloaded'});
    if(index){
     await page.waitForFunction(()=>document.querySelector<HTMLElement>('#map')?.dataset.detail==='daldongnae-exterior.glb',{},{timeout:45000});
     assert.deepEqual(loads,[200]);
     const layers=await page.locator('#map').getAttribute('data-world-layers');
     assert.match(layers??'',/daldongnae-exterior\.glb/);
    }else{
     if(noAsset)await page.waitForFunction(()=>document.querySelector<HTMLElement>('#map')?.dataset.detail==='regional',{},{timeout:45000});
     assert.equal(loads.length,0);
    }
    await page.waitForTimeout(1300);
    const cd=await page.context().newCDPSession(page);
    let frame,last;
    for(let n=0;n<4&&!frame;n++){
     try{frame=await cd.send('Page.captureScreenshot',{format:'jpeg',quality:88,captureBeyondViewport:false,fromSurface:n===0||n===2});}
     catch(error){last=error;await new Promise(r=>setTimeout(r,900));}
    }
    if(!frame)throw last;
    const {data}=frame;
    writeFileSync(resolve(shot,'daldongnae-'+(index?'candidate':'base')+'-'+width+'.jpg'),Buffer.from(data,'base64'));
    console.log(index?'candidate':'baseline',width,loads);
    assert.deepEqual(errors,[]);
    await page.close();
   }
  }
 }finally{await browser?.close();for(const s of sources)s.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});

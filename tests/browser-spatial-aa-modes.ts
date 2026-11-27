import {tcpPort} from './browser-support.ts';
import {loadPlaywright} from './browser-support.ts';
/* Smoke-test the real built viewer. No backend mutation; serve only local files. */
const {chromium}=loadPlaywright(process.env.PLAYWRIGHT_REQUIRE);
import {createServer} from "node:http";
import {readFile} from "node:fs/promises";
import {resolve,extname,sep} from "node:path";
import assert from "node:assert/strict";
const root=resolve(process.env.DEPLOY_DIST||'dist');
const types: Readonly<Record<string,string>> = {'.js':'text/javascript','.css':'text/css','.html':'text/html','.glb':'model/gltf-binary','.json':'application/json','.wasm':'application/wasm'};
const server=createServer(async(req,res)=>{
 try {
  const {pathname}=new URL(req.url??'/','http://local');
  // The ordinary regional frame is sufficient for the presentation check.
  if(pathname.endsWith('.glb')&&pathname!=='/gyeongju.glb')return res.writeHead(404).end();
  const fn=resolve(root,'.'+(pathname==='/'?'/index.html':pathname));
  if(!fn.startsWith(root+sep))return res.writeHead(404).end();
  res.writeHead(200,{'Content-Type':types[extname(fn)]||'application/octet-stream'});res.end(await readFile(fn));
 }catch{return res.end();}
});
(async()=>{
 await new Promise<void>(r =>server.listen(0,'127.0.0.1',r));
 const b=await chromium.launch({executablePath:process.env.CHROMIUM,headless:true,args:['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
 try {
  for(const trial of [
    {viewport:{width:900,height:620},dpr:1,url:'',want:'native'},
    {viewport:{width:900,height:620},dpr:1,url:'?aa=edge',want:'edge'},
    {viewport:{width:1920,height:1080},dpr:2,url:'?aa=edge',want:'native-budget',shrink:true},
  ]){
   const p=await b.newPage({viewport:trial.viewport,deviceScaleFactor:trial.dpr});const errors:string[]=[];
   p.on('pageerror',e=>errors.push(e.message));p.on('console',m=>{if(m.type()==='error'&&/shader|compile|GL_INVALID/i.test(m.text()))errors.push(m.text());});
   await p.goto('http://127.0.0.1:'+tcpPort(server)+'/'+trial.url,{waitUntil:'domcontentloaded'});
   await p.waitForFunction(mode=>document.querySelector<HTMLElement>('#map')?.dataset.antialias===mode,trial.want,{timeout:30000});
   const actual=await p.evaluate(()=>{const c=document.querySelector<HTMLCanvasElement>('canvas')!;return {mode:document.querySelector<HTMLElement>('#map')!.dataset.antialias,width:c.width,height:c.height};});
   assert.equal(actual.mode,trial.want);console.log(actual);
   if(trial.shrink){await p.setViewportSize({width:600,height:570});await p.waitForFunction(()=>document.querySelector<HTMLElement>('#map')!.dataset.antialias==='edge');}
   assert.deepEqual(errors,[]);await p.close();
  }
 }finally{await b.close();server.close();}
})().catch(e=>{console.error(e);server.close();process.exitCode=1});

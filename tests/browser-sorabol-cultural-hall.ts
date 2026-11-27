type SorabolQA={ok:boolean;drop:number;meshes:number;drawCalls:number;width:number;height:number}|{error:string};
declare global {interface Window{__sorabolQA?:SorabolQA}}
import assert from 'node:assert/strict';
import {mkdir} from 'node:fs/promises';
import {loadPlaywright,tcpPort} from './browser-support.ts';
import {createServer} from 'vite';
import {deriveSorabolCurrentProxy} from '../scripts/derive-sorabol-current-proxy.ts';
const name=process.env.PLAYWRIGHT_MODULE;
const {chromium}=loadPlaywright(name);
const browser=await chromium.launch({executablePath:process.env.CHROMIUM_BIN??'/usr/bin/chromium',headless:true,
 args:['--no-sandbox','--disable-dev-shm-usage','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
const local=process.env.SORABOL_QA_URL?null:await createServer({configFile:false,publicDir:false,server:{host:'127.0.0.1',port:0}});
await local?.listen();
const base=process.env.SORABOL_QA_URL??'http://127.0.0.1:'+tcpPort(local?.httpServer??null);
const out=process.env.SORABOL_QA_OUT??'out/browser';
try{
await mkdir(out,{recursive:true});
const response=await fetch(base+'/assets/city-detail.glb');assert.ok(response.ok);
const mask=await deriveSorabolCurrentProxy(Buffer.from(await response.arrayBuffer()));assert.ok(mask);
 for(const [w,h] of [[1280,768],[390,844]]){
  const p=await browser.newPage({viewport:{width:w,height:h}});
  const errors:string[]=[];p.on('pageerror',e=>errors.push(String(e)));
  await p.route('**/data/sorabol-proxy-triangles.json',route=>route.fulfill({json:mask}));
  await p.goto(base+'/tests/fixtures/sorabol-browser.html',{waitUntil:'networkidle'});
  await p.waitForFunction(()=>window.__sorabolQA);
  const r=await p.evaluate(()=>window.__sorabolQA);
  assert(r&&'ok' in r,'Sorabol fixture result');assert.equal(r.ok,true);assert.equal(r.drop,22);assert.equal(r.meshes,10);assert.ok(r.drawCalls>15);
  assert.equal(r.width,w);assert.equal(r.height,h);assert.deepEqual(errors,[]);
  await p.screenshot({path:out+'/'+w+'.jpg',type:'jpeg',quality:90});
  console.log(r);
  await p.close();
 }
}finally{await browser.close();await local?.close();}

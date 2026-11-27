/** Run after npm run build. Set CHROMIUM to an installed executable. This is a scheduling probe, not a throughput benchmark. */
import assert from 'node:assert/strict';
import {createReadStream,statSync} from 'node:fs';
import {createServer} from 'node:http';
import {resolve} from 'node:path';
import {chromium} from 'playwright-core';

const root=process.cwd(),dist=resolve(root,process.env.VITE_DIST??'dist');
const keep=new Set(['gyeongju.glb','city-detail.glb','gampo.glb','gampo-nature-coast.glb',
 'poseok-main-sidewalk.glb','poseok1068-paving.glb','road-detail.glb',
 ...['central','northeast','northwest','southeast','southwest'].map(x=>'road-network-'+x+'.glb')]);
const types:Record<string,string>={html:'text/html',js:'text/javascript',css:'text/css',glb:'model/gltf-binary',json:'application/json',wasm:'application/wasm'};
const server=createServer((req,res)=>{
 const path=new URL(req.url??'/','http://localhost').pathname;
 if(path!=='/'&&!/^\/assets\/[a-zA-Z0-9_.-]+$/.test(path)&&!keep.has(path.slice(1))){res.writeHead(404).end();return;}
 const file=path==='/'?dist+'/index.html':(path.startsWith('/assets/')?dist:root+'/assets')+path;
 try{
  const st=statSync(file);if(!st.isFile())throw Error('Not a file');
  res.writeHead(200,{'content-type':types[file.split('.').at(-1)??'']||'application/octet-stream','content-length':st.size});
  createReadStream(file).on('error',()=>res.destroy()).pipe(res);
 }catch{res.writeHead(404).end();}
});
await new Promise<void>(done=>server.listen(0,'127.0.0.1',done));
try{
 const address=server.address();assert.ok(address&&typeof address!=='string');
 const href='http://127.0.0.1:'+address.port;
 const b=await chromium.launch({executablePath:process.env.CHROMIUM,args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-gpu-shader-disk-cache']});
 try{
  async function run(query:string,expected:'local'|'full',location?:'poseokMainSidewalk'){
   const ctx=await b.newContext({viewport:{width:480,height:670},isMobile:true,hasTouch:true,deviceScaleFactor:2});
   try{
    await ctx.addInitScript(()=>Object.defineProperty(Navigator.prototype,'deviceMemory',{configurable:true,value:2}));
    const page=await ctx.newPage(),attempted=new Set<string>(),errors:string[]=[];
    page.on('request',r=>{const n=new URL(r.url()).pathname.match(/^\/([\w-]+\.glb)$/)?.[1];if(n&&n!=='forest-leaf-lod.glb')attempted.add(n);});
    page.on('pageerror',e=>errors.push(String(e)));
    await page.goto(href+'/?date=2026-11-27&light=day'+query,{waitUntil:'domcontentloaded',timeout:25000});
    await page.waitForFunction(()=>document.querySelector<HTMLElement>('#map')?.dataset.worldStream==='settled',undefined,{timeout:60000});
    if(location){
     await page.waitForFunction(key=>document.querySelector<HTMLElement>('#map')?.dataset[key]==='verified',location,{timeout:30000});
     assert.ok(attempted.has('city-detail.glb')&&attempted.has('road-network-southeast.glb')&&!attempted.has('gampo.glb'));
     if(process.env.PROOF_JPEG)await page.screenshot({path:process.env.PROOF_JPEG,type:'jpeg',quality:88});
    }
    const mode=await page.locator('#map').getAttribute('data-stream-mode');
    assert.equal(mode,expected);assert.deepEqual(errors,[]);
    const assetBytesOnDisk=[...attempted].reduce((n,file)=>{try{return n+statSync(root+'/assets/'+file).size;}catch{return n;}},0);
    return {mode,uniqueWorldGlbAttempts:attempted.size,assetBytesOnDisk};
   }finally{await ctx.close();}
  }
  const low=await run('','local'),full=await run('&stream=full','full');
  const poseok=await run('&place=poseok-main-sidewalk','local','poseokMainSidewalk');
  assert.equal(low.uniqueWorldGlbAttempts,1);
  assert.ok(full.uniqueWorldGlbAttempts>90);
  assert.ok(poseok.uniqueWorldGlbAttempts>8&&poseok.uniqueWorldGlbAttempts<full.uniqueWorldGlbAttempts*.55);
  console.log(JSON.stringify({low,full,poseok},null,2));
 }finally{await b.close();}
}finally{server.closeAllConnections();server.close();}

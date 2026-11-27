/** Browser measurement on exact GLBs. timings are fixture-local, not a hardware FPS claim. */
import assert from 'node:assert/strict';
import {createServer} from 'vite';
import {mkdir} from 'node:fs/promises';
import {resolve,join} from 'node:path';
import {createRequire} from 'node:module';
import type {DistanceRow} from './browser-fixtures/paired-distance-types.ts';

const require=createRequire(import.meta.url);
const {chromium}=require(process.env.PLAYWRIGHT_REQUIRE??'playwright-core') as typeof import('playwright-core');
const extra=process.env.STATIC_BATCH_FS;
const server=await createServer({configFile:false,publicDir:false,server:{host:'127.0.0.1',port:0,fs:{allow:[resolve('.'),...(extra?[extra]:[])]}}});
await server.listen();
const bind=server.httpServer?.address();
assert.ok(bind&&typeof bind!=='string');
const browser=await chromium.launch({executablePath:process.env.CHROMIUM??'chromium',headless:true,args:['--no-sandbox','--disable-dev-shm-usage','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
try{
 const page=await browser.newPage();
 const errors:string[]=[];
 page.on('pageerror',e=>errors.push(e.message));
 page.on('console',m=>{if(m.type()==='error')errors.push(m.text());});
 await page.goto('http://127.0.0.1:'+bind.port+'/tests/browser-fixtures/paired-distance.html');
 await page.waitForFunction(()=>typeof window.comparePairedDistance==='function');
 const results:Record<string,DistanceRow[]> = {};
 for(const asset of await page.evaluate(()=>window.assets)){
  const rows=await page.evaluate(a=>window.comparePairedDistance(a),asset);
  for(const row of rows){
   for(const [old,current,d] of [[row.turnBefore,row.turnAfter,row.turnDelta],[row.translationBefore,row.translationAfter,row.translationDelta]] as const){
    assert.equal(old.faces,current.faces,asset);
    assert.equal(old.calls,current.calls,asset);
    assert.equal(d.changed,0,asset);
   }
   assert.equal(row.turnAfter.nPairDistance,0);
   assert.equal(row.translationBefore.nPairDistance,row.translationAfter.nPairDistance);
   assert.ok(row.translationAfter.nSqrt<=row.translationBefore.nSqrt);
  }
  const first=rows[0];
  console.error(asset,first.turnBefore.nPairDistance+'→'+first.turnAfter.nPairDistance,
    first.translationBefore.nSqrt+'→'+first.translationAfter.nSqrt);
  results[asset]=rows;
 }
 const output=process.env.PROOF_IMAGE_DIR;
 if(output){
  await mkdir(output,{recursive:true});
  for(const [w,h] of [[390,300],[900,520]])for(const mode of [0,1]){
   await page.setViewportSize({width:w,height:h});
   await page.evaluate(({mode,w,h})=>window.capturePairedDistance('bomun-woodland.glb',mode,w,h),{mode,w,h});
   await page.screenshot({type:'jpeg',quality:87,path:join(output,`paired-distance-bomun-${w}-${mode?'after':'before'}.jpg`)});
  }
 }
 assert.deepEqual(errors,[]);
 console.log(JSON.stringify(results,null,2));
}finally{await browser.close();await server.close();}

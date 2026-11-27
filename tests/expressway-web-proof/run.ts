import {loadPlaywright} from '../browser-support.ts';
const {chromium}=loadPlaywright(process.env.PLAYWRIGHT_REQUIRE);
import assert from 'node:assert/strict';
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROMIUM,headless:true,args:['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
 try{
  for(const route of ['1','20','65'])for(const after of [false,true]){
   const page=await browser.newPage({viewport:{width:1020,height:680}});const errors:string[]=[];
   page.on('pageerror',e=>errors.push(e.message));page.on('console',m=>{if(m.type()==='error')errors.push(m.text())});
   await page.goto((process.env.PROOF_URL||'http://127.0.0.1:5173/tests/expressway-web-proof/')+'?route='+route+(after?'&after':''));
   await page.waitForFunction(()=>window.expresswayProof,{},{timeout:25000});
   const m=await page.evaluate(()=>window.expresswayProof);
   assert.deepEqual(errors,[]);assert(m);assert.equal(m.hostMarkVisible,!after);assert.equal(m.delta,after);
   if(after)assert.equal(m.nativePaintParents,6);
   console.log(m);await page.screenshot({path:'docs/renders/expressway-'+route+'-web-'+(after?'after':'before')+'.jpg',quality:85});
   await page.close();
  }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});

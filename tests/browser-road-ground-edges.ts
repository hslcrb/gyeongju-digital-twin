import assert from 'node:assert/strict';
import {chromium,type Page} from 'playwright-core';

const url=process.env.GJ_EDGE_URL??'http://127.0.0.1:5211/';
const browser=await chromium.launch({
 headless:true,executablePath:process.env.CHROMIUM??'/usr/bin/chromium',
 args:['--no-sandbox','--enable-unsafe-swiftshader','--use-angle=swiftshader'],
});
const needed=/\/(road-(?:ground-edges|detail|network-(?:central|northeast|northwest|southwest|southeast))|gyeongju)\.glb$/;
const restrict=(page:Page)=>page.route('**/*.glb*',route=>
 needed.test(new URL(route.request().url()).pathname)?route.continue():route.abort());
try{
 const good=await browser.newPage({viewport:{width:960,height:620}});
 await restrict(good);
 const errors:string[]=[],requests:string[]=[];
 good.on('pageerror',e=>errors.push(String(e)));
 good.on('request',r=>{
   if(new URL(r.url()).pathname.endsWith('/road-ground-edges.glb'))requests.push(r.url());
 });
 await good.goto(url,{waitUntil:'domcontentloaded'});
 await good.waitForFunction(()=>document.getElementById('map')?.dataset.roadGroundEdges==='verified',undefined,{timeout:150000});
 assert.equal(requests.length,1);
 assert.deepEqual(errors,[]);
 assert.equal(await good.locator('#map canvas').count(),1);
 await good.close();

 const missing=await browser.newPage({viewport:{width:390,height:730},isMobile:true,hasTouch:true});
 await restrict(missing);
 await missing.route('**/road-network-southeast.glb*',route=>route.abort());
 await missing.goto(url,{waitUntil:'domcontentloaded'});
 await missing.waitForFunction(()=>document.getElementById('map')?.dataset.roadGroundEdges==='waiting',undefined,{timeout:150000});
 assert.equal(await missing.locator('#map canvas').count(),1);
 console.log('Exact model shown once; southeast omission leaves canvas alive with road-edge fallback.');
}finally{
 await browser.close();
}

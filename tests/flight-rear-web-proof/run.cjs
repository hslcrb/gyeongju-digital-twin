const assert=require('node:assert/strict'),{resolve}=require('node:path'),{mkdirSync}=require('node:fs');
const {chromium}=require(process.env.PLAYWRIGHT_REQUIRE||'playwright-core');
(async()=>{
const browser=await chromium.launch({executablePath:process.env.CHROMIUM,headless:true,args:['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
try{
 const page=await browser.newPage({viewport:{width:1050,height:690}}), errors=[];
 page.on('pageerror',e=>errors.push(e.message));
 page.on('console',e=>{if(e.type()==='error')errors.push(e.text());});
 await page.goto(process.env.PROOF_URL||'http://127.0.0.1:5205/');
 await page.waitForFunction(()=>document.querySelector('#map')?.dataset.ready==='true');
 await page.keyboard.press('f');
 if(process.env.SHOT_DIR)await page.screenshot({path:resolve(process.env.SHOT_DIR,'flight-geunhwa-rear-approach.jpg'),quality:87});
 await page.keyboard.down('w');
 try{
  await page.waitForFunction(()=>document.querySelector('#map')?.dataset.flightObstacleMesh==='02_Enclosure_CreamShadow',{},{timeout:9000});
  const hit= await page.locator('#map').evaluate(e=>({...e.dataset}));
  await page.waitForTimeout(650);
  const held=await page.locator('#map').evaluate(e=>({...e.dataset}));
  assert.equal(held.flightPosition,hit.flightPosition);
  assert.ok(Number(hit.flightPosition.split(',')[2])<-4394);
  if(process.env.SHOT_DIR)await page.screenshot({path:resolve(process.env.SHOT_DIR,'flight-geunhwa-rear-block.jpg'),quality:87});
  console.log('rear stop stable',held);
 }finally{await page.keyboard.up('w');}
 await page.keyboard.down('s');
 try{await page.waitForFunction(()=>Number(document.querySelector('#map')?.dataset.flightPosition?.split(',')[2])<-4399);}finally{await page.keyboard.up('s');}
 await page.keyboard.down('e');
 try{await page.waitForFunction(()=>Number(document.querySelector('#map')?.dataset.flightPosition?.split(',')[1])>121);}finally{await page.keyboard.up('e');}
 await page.keyboard.down('w');
 try{
  await page.waitForFunction(()=>Number(document.querySelector('#map')?.dataset.flightPosition?.split(',')[2])>-4391);
 }
 finally{await page.keyboard.up('w');}
 if(process.env.SHOT_DIR){
  await page.mouse.move(835,590);await page.mouse.down();await page.mouse.move(835,295,{steps:12});await page.mouse.up();
  await page.screenshot({path:resolve(process.env.SHOT_DIR,'flight-geunhwa-rear-overflight.jpg'),quality:87});
 }
 await page.keyboard.down('w');
 try{await page.waitForFunction(()=>Number(document.querySelector('#map')?.dataset.flightPosition?.split(',')[2])>-4382);}
 finally{await page.keyboard.up('w');}
 const over=await page.locator('#map').evaluate(e=>({...e.dataset}));
 assert.equal(over.flightObstacle,undefined);
 console.log('real roof overflight',over);assert.deepEqual(errors,[]);
}finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});

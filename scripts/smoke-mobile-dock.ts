import {loadPlaywright} from '../tests/browser-support.ts';
/* Serve the production bundle locally, then run an actual coarse-pointer layout smoke. */
import assert from "node:assert/strict";
import path from "node:path";
import fs from "node:fs/promises";
const { chromium } = loadPlaywright(process.env.PLAYWRIGHT_MODULE);
const host = process.env.GJ_DOCK_URL || 'http://127.0.0.1:5202/';
const out = process.env.GJ_DOCK_SCREENSHOTS || 'out/mobile-dock';
const chromiumPath = process.env.CHROMIUM || undefined;

async function swipe(cdp:import('playwright-core').CDPSession, x1:number, x2:number, y:number) {
  const point = (x:number) => [{ x, y, radiusX: 5, radiusY: 5, id: 0 }];
  await cdp.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: point(x1) });
  for(let j=1;j<=14;j++){
    await cdp.send('Input.dispatchTouchEvent', { type: 'touchMove', touchPoints: point(x1+(x2-x1)*j/14) });
    await new Promise(r=>setTimeout(r,22));
  }
  await cdp.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] });
}

type Box={x:number;y:number;width:number;height:number};
const intersects = (a:Box,b:Box) => a.x < b.x+b.width-.75 && a.x+a.width > b.x+.75 &&
  a.y < b.y+b.height-.75 && a.y+a.height > b.y+.75;
async function verifyControlSeparation(p:import('playwright-core').Page, activePad:boolean) {
  const map=await p.locator('#map').boundingBox();
  const dock=await p.locator('#panel').boundingBox();assert(map&&dock,'map and menu visible');
  assert(map.y+map.height<=dock.y+.5,JSON.stringify({map,dock}));
  const boxes=await Promise.all(['#quiet-view','#flight-toggle','#walk-toggle'].map(x=>p.locator(x).boundingBox()));
  const top=boxes.map(b=>{assert(b,'top control visible');return b;});
  for(let i=0;i<top.length;i++)for(let j=i+1;j<top.length;j++)assert(!intersects(top[i],top[j]),JSON.stringify(top));
  for(const b of top)assert(b.height>=44&&!intersects(b,dock));
  if(activePad){
    const pad=await p.locator('#motion-pad').boundingBox();
    assert(pad&&pad.y>=map.y&&pad.y+pad.height<=dock.y);
    assert(top.every(b=>!intersects(b,pad)));
    const tool=await p.locator('#panel-tools').boundingBox();
    if(tool)assert(!intersects(pad,tool),JSON.stringify({pad,tool}));
  }
}

async function run(browser:import('playwright-core').Browser,name:string,width:number,height:number){
  const context=await browser.newContext({viewport:{width,height},hasTouch:true,isMobile:true,deviceScaleFactor:1,reducedMotion:'reduce'});
  const p=await context.newPage();const cdp=await context.newCDPSession(p);
  const errors:string[]=[];
  p.on('pageerror',err=>errors.push(String(err)));
  p.on('console', msg=>{if(msg.type()==='error'&&/shader|WebGL.*GL_INVALID|GLTFLoader/i.test(msg.text()))errors.push(msg.text());});
  // Bound unrelated vegetation and landmark fetches on software WebGL. Actual regional, city,
  // and Draken assets still decode/render. No production request is redirected or altered.
  const models=new Set(['gyeongju.glb','city-detail.glb','gyeongju-world-park.glb']);
  await p.route('**/*',r=>{
    const file=new URL(r.request().url()).pathname.split('/').at(-1)??'';
    if((file.endsWith('.glb')&&!models.has(file))||file==='gyeongju-forest.bin')return r.fulfill({status:404,body:''});
    return r.continue();
  });
  await p.goto(host,{waitUntil:'domcontentloaded'});
  await p.locator('#flight-toggle:enabled').waitFor({timeout:60000});
  assert.equal(await p.evaluate(()=>matchMedia('(pointer:coarse)').matches),true);
  assert.equal(await p.locator('meta[name=viewport]').getAttribute('content').then(s=>s?.includes('viewport-fit=cover')),true);
  await verifyControlSeparation(p,false);
  const size=await p.locator('#places').evaluate(n=>({width:n.clientWidth,height:n.clientHeight,scrollWidth:n.scrollWidth,scrollTop:n.scrollTop}));
  assert(size.scrollWidth>size.width*2&&size.height<=60&&size.scrollTop===0,JSON.stringify(size));
  const nav=await p.locator('#places').boundingBox();assert(nav,'places visible');
  await swipe(cdp,nav.x+nav.width-15,nav.x+25,nav.y+nav.height*.52);
  await p.waitForFunction(()=>document.querySelector<HTMLElement>('#places')!.scrollLeft>35);
  assert.equal(await p.locator('#places').evaluate(n=>n.scrollTop),0);
  await p.locator('#places .place-set button').nth(7).tap();
  assert.equal(await p.locator('#places .place-set button').nth(7).getAttribute('aria-current'),'true');
  await p.getByRole('button',{name:'황리단길',exact:true}).tap();
  await p.locator('#map[data-detail="city-detail.glb"]').waitFor();
  await p.locator('#flight-toggle').tap();
  await p.locator('#map[data-flight=active] #motion-pad').waitFor();
  await verifyControlSeparation(p,true);
  const prev=await p.locator('#map').getAttribute('data-flight-position');
  const plus=await p.locator('#motion-pad [data-key=KeyE]').boundingBox();assert(plus,'ascent pad visible');
  await cdp.send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{x:plus.x+plus.width/2,y:plus.y+plus.height/2}]});
  await p.waitForTimeout(250);
  await cdp.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});
  await p.waitForFunction(v=>document.querySelector<HTMLElement>('#map')!.dataset.flightPosition!==v,prev??undefined);
  await p.screenshot({path:path.join(out,'mobile-dock-'+name+'.jpg'),quality:86,timeout:45000});
  await p.locator('#mobile-tools-toggle').tap();
  assert.equal(await p.locator('#mobile-tools-toggle').getAttribute('aria-expanded'),'true');
  assert(await p.locator('#reset').isVisible());
  await verifyControlSeparation(p,true);
  await p.keyboard.press('Escape');
  assert(await p.locator('#map[data-flight=active]').count());
  assert.equal(await p.locator('#mobile-tools-toggle').getAttribute('aria-expanded'),'false');
  await p.locator('#walk-toggle').tap();
  const walk=(await p.locator('#map').getAttribute('data-walk'))??'';assert(['active','unavailable'].includes(walk),walk);
  if(walk==='active')await verifyControlSeparation(p,true);
  await p.locator('#quiet-view').tap();
  assert(await p.locator('#panel').isHidden());
  assert((await p.locator('#map').boundingBox())!.height>=height-1);
  await p.locator('#quiet-view').tap();
  assert(await p.locator('#panel').isVisible());
  // Chrome supports the native env override in most recent builds; use a
  // custom-value test fallback when running an older Chromium protocol.
  let safe='native';
  const insets={left:19,right:23,top:11,bottom:17,leftMax:19,rightMax:23,topMax:11,bottomMax:17};
  try{
    await cdp.send('Emulation.setSafeAreaInsetsOverride',{insets});
    await p.waitForFunction(()=>getComputedStyle(document.querySelector<HTMLElement>('#layout')!).getPropertyValue('--dock-safe-right').trim()==='23px',undefined,{timeout:1200});
  }catch{
    safe='injected CSS values (protocol unavailable)';
    await p.addStyleTag({content:':root{--dock-safe-left:19px;--dock-safe-right:23px;--dock-safe-top:11px;--dock-safe-bottom:17px}'});
  }
  const box=async (id:string)=>{const r=await p.locator(id).boundingBox();assert(r,id+' visible');return r;};
  assert((await box('#mobile-tools-toggle')).x>=23);
  assert((await box('#walk-toggle')).x+(await box('#walk-toggle')).width<=width-23);
  assert((await box('#quiet-view')).y>=15);
  assert((await box('#panel')).y+(await box('#panel')).height-(await box('#mobile-tools-toggle')).y-(await box('#mobile-tools-toggle')).height>=20);
  if(walk==='active'){
    await p.locator('#quiet-view').tap();
    const hint=await box('#hint');
    assert(hint&&hint.y+hint.height<=height-17);
    await p.locator('#quiet-view').tap();
  }
  assert.deepEqual(errors,[]);
  console.log(JSON.stringify({name,width,height,coarse:true,placeSwipe:true,tap:true,flightTouch:true,walk,safe,errors}));
  await context.close();
}
(async()=>{
  await fs.mkdir(out,{recursive:true});
  const launch=()=>chromium.launch({executablePath:chromiumPath,headless:true,
    args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
  if(process.env.GJ_DOCK_DESKTOP_ONLY!=='1'){
    const browser=await launch();
    try{
      await run(browser,'portrait',390,844);
      await run(browser,'landscape',844,390);
    }finally{await browser.close();}
  }
  const browser=await launch();
  try{
    const desktop=await browser.newPage({viewport:{width:1280,height:800}});
    // Desktop check covers unchanged sidebar layout and tab order only.
    await desktop.route('**/*',r=>/\.(?:glb|bin)(\?|$)/.test(r.request().url())?r.fulfill({status:404,body:''}):r.continue());
    await desktop.goto(host,{waitUntil:'domcontentloaded'});
    await desktop.waitForFunction(()=>document.querySelector<HTMLElement>('#panel > #sources'));
    const panel=await desktop.locator('#panel').boundingBox();
    const map=await desktop.locator('#map').boundingBox();assert(panel&&map);
    assert(panel.width>=230&&map.x>=panel.x+panel.width&&map.height>=799);
    assert(await desktop.locator('#mobile-tools-toggle').isHidden());
    console.log(JSON.stringify({name:'desktop',sidebar:true}));
    await desktop.close();
  }finally{await browser.close();}

})().catch(e=>{console.error(e);process.exitCode=1;});

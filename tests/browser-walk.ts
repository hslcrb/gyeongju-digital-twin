import {loadPlaywright} from './browser-support.ts';
const { chromium }=loadPlaywright(process.env.PLAYWRIGHT_REQUIRE);
import assert from "node:assert/strict";
async function main(){
 const b=await chromium.launch({executablePath:process.env.CHROMIUM||'chromium',args:['--no-sandbox','--disable-dev-shm-usage','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
 try {
  const family=new Set(['gyeongju.glb','city-detail.glb','road-detail.glb','gyeongju-sipwonppang-frontage.glb','hwangridan-streetfronts.glb','bomun-water.glb','gyeongju-cityhall-exterior.glb',...['central','northwest','northeast','southwest','southeast'].map(k=>'road-network-'+k+'.glb')]);
  for(const mobile of [false,true]){
   const p=await b.newPage({viewport:{width:mobile?390:1280,height:780},isMobile:mobile,hasTouch:mobile,reducedMotion:'reduce'});
   const bad:string[]=[];p.on('pageerror',e=>bad.push(e.message));p.on('console',m=>{if(m.type()==='error'&&/shader|compile|link_status/.test(m.text()))bad.push(m.text())});
   await p.route('**/*',r=>{const u=new URL(r.request().url()),f=u.pathname.split('/').at(-1)??'';if(u.hostname!=='127.0.0.1')return r.abort();if(f.endsWith('.glb')&&!family.has(f)&&!f.startsWith('forest-'))return r.fulfill({status:404,body:''});return r.continue();});
   await p.goto((process.env.WALK_BASE??'http://127.0.0.1:5290')+'/?place=gyeongju-sipwonppang&light=day',{waitUntil:'domcontentloaded'});
   await p.waitForFunction(()=>document.querySelector<HTMLElement>('#map')?.dataset.detail==='gyeongju-sipwonppang-frontage.glb',{timeout:50000});
   const c=p.locator('#map'),pos=async (name:string)=>(await c.getAttribute('data-'+name+'-position'))?.split(',').map(Number);
   const button=p.locator('#walk-toggle');
   await button.click();
   await p.waitForFunction(()=>document.querySelector<HTMLElement>('#map')?.dataset.walk==='active',{timeout:18000});
   const from=await pos('walk');
   assert(from&&from.every(Number.isFinite));
   const floor=Number(await c.getAttribute('data-walk-floor'));
   assert.ok(Math.abs(from[1]-floor-1.62)<.02);
   if(mobile){
    const target=p.locator('#motion-pad button[data-key="KeyS"]');
    assert.ok(await target.isVisible());
    const rect=await target.boundingBox();assert(rect);const x=Math.round(rect.x+rect.width/2), y=Math.round(rect.y+rect.height/2);
    const cdp=await p.context().newCDPSession(p);await cdp.send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{x,y}]});await p.waitForTimeout(1150);await cdp.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});
   }else{
    await p.keyboard.down('KeyS');await p.waitForTimeout(1100);await p.keyboard.up('KeyS');
   }
   const to=await pos('walk');assert(to);
   const moved=Math.hypot(to[0]-from[0],to[2]-from[2]);
   assert.ok(moved>.14,JSON.stringify({from,to,reason:await c.getAttribute('data-walk-obstacle')}));
   if(!mobile&&process.env.CAPTURE==='1')await p.screenshot({path:process.env.WALK_SHOT||'docs/renders/world-walk-sipwon.jpg',quality:85,timeout:80000});
   if(mobile)await p.locator('#flight-toggle').click();else await p.keyboard.press('KeyF');
   await p.waitForFunction(()=>document.querySelector<HTMLElement>('#map')?.dataset.flight==='active',{timeout:18000});
   assert.equal(await c.getAttribute('data-walk'),'off');
   if(!mobile){await p.keyboard.down('KeyE');await p.waitForTimeout(850);await p.keyboard.up('KeyE');await p.keyboard.press('Escape');assert.equal(await c.getAttribute('data-flight'),'off');}
   assert.deepEqual(bad,[]);
   console.log(JSON.stringify({mobile,from,floor,to,moved,errors:bad,initialGroundOffset:from[1]-floor}));
   await p.close();
  }
 }finally{await b.close();}
}
main().catch(e=>{console.error(e);process.exitCode=1;});

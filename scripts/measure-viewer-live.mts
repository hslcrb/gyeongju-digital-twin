/** Cold navigation and real canvas draw cadence. Run with Node 22.18+ and CHROMIUM set. */
import {chromium} from 'playwright-core';
import {performance as nodeClock} from 'node:perf_hooks';

const [base, reps='3', scene=''] = process.argv.slice(2);
if(!base)throw Error('Usage: node scripts/measure-viewer-live.mts https://viewer.example/ [trials] [place-id]');
const target=new URL(base);
if(!['http:','https:'].includes(target.protocol))throw Error('Expected HTTP(S) viewer URL');
target.searchParams.set('date','2026-11-27');
target.searchParams.set('light','day');
if(scene)target.searchParams.set('place',scene);
const runs=Number(reps);
if(!Number.isInteger(runs)||runs<1||runs>10)throw Error('Trials must be in [1,10]');
const software=process.env.SOFTWARE_GL==='1';
const chosen=process.env.VIEWER_PROFILE;
if(chosen&&chosen!=='desktop'&&chosen!=='mobile')throw Error('VIEWER_PROFILE must be desktop or mobile');
const browser=await chromium.launch({executablePath:process.env.CHROMIUM,
  proxy:process.env.BROWSER_PROXY?{server:process.env.BROWSER_PROXY}:undefined,
  args:[...(software?['--use-angle=swiftshader','--enable-unsafe-swiftshader']:[])]});
type Timings={lcp:{time:number;element:string|null}|null;draws:number[];watch:boolean};
declare global {interface Window{viewerMetrics?:Timings}}
let failed=false;
try{
 for(const [profile,width,height] of [['desktop',1280,800],['mobile',390,844]] as const){
  if(chosen&&chosen!==profile)continue;
  const mobile=profile==='mobile';
  for(let trial=1;trial<=runs;trial++){
   const context=await browser.newContext({viewport:{width,height},deviceScaleFactor:1,hasTouch:mobile,isMobile:mobile,
     ignoreHTTPSErrors:process.env.BROWSER_TEST_IGNORE_TLS==='1',serviceWorkers:'block'});
   await context.addInitScript(()=>{
    const metrics:Timings={lcp:null,draws:[],watch:false};
    window.viewerMetrics=metrics;
    new PerformanceObserver(e=>{
     const entry=e.getEntries().at(-1) as (PerformanceEntry & {element?:Element})|undefined;
     if(entry)metrics.lcp={time:entry.startTime,element:entry.element?.id||entry.element?.tagName||null};
    }).observe({type:'largest-contentful-paint',buffered:true});
    let stamp:number|undefined;
    const raf=window.requestAnimationFrame.bind(window);
    window.requestAnimationFrame=callback=>raf(t=>{
     stamp=t;
     try{callback(t);}finally{stamp=undefined;}
    });
    const proto=WebGL2RenderingContext.prototype;
    const instrument=<Args extends unknown[]>(original:(this:WebGL2RenderingContext,...args:Args)=>void)=>
      function(this:WebGL2RenderingContext,...args:Args){
       if(metrics.watch&&stamp!==undefined&&metrics.draws.at(-1)!==stamp&&this.canvas instanceof HTMLCanvasElement&&this.canvas.id==='scene')
        metrics.draws.push(stamp);
       original.apply(this,args);
      };
    proto.drawArrays=instrument(proto.drawArrays);proto.drawElements=instrument(proto.drawElements);
    proto.drawArraysInstanced=instrument(proto.drawArraysInstanced);proto.drawElementsInstanced=instrument(proto.drawElementsInstanced);
   });
   const page=await context.newPage();
   const errors:string[]=[];
   page.on('pageerror',e=>errors.push(e.message));
   try{
    const response=await page.goto(target.href,{waitUntil:'domcontentloaded',timeout:55_000});
    await page.waitForFunction(()=>document.querySelector<HTMLElement>('#map')?.dataset.worldLayers?.includes('gyeongju.glb'),
     undefined,{timeout:80_000});
    if(scene)await page.waitForFunction(()=>/\.glb$/.test(document.querySelector<HTMLElement>('#map')?.dataset.detail??''),
     undefined,{timeout:80_000});
    const first=await page.evaluate(()=>new Promise<number>(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(performance.now())))));
    const loading=await page.evaluate(()=>{
     const nav=performance.getEntriesByType('navigation')[0] as PerformanceNavigationTiming;
     const regional=performance.getEntriesByType('resource').filter(e=>new URL(e.name).pathname.endsWith('/gyeongju.glb')) as PerformanceResourceTiming[];
     return {lcp:window.viewerMetrics!.lcp,ttfb:nav.responseStart,
      asset:regional.map(e=>({start:e.startTime,bytes:e.transferSize,source:e.initiatorType}))};
    });
    const box=await page.locator('#scene').boundingBox();
    if(!box)throw Error('No 3D canvas');
    const x=Math.round(box.x+box.width*.5),y=Math.round(box.y+box.height*.45);
    const cdp=mobile?await context.newCDPSession(page):undefined;
    if(cdp)await cdp.send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{x,y}]});
    else{await page.mouse.move(x,y);await page.mouse.down();}
    await page.evaluate(()=>{window.viewerMetrics!.watch=true;});
    const start=nodeClock.now();
    for(let k=0;k<18;k++){
     const nx=Math.round(x+Math.sin(k*.31)*Math.min(82,box.width*.21));
     if(cdp)await cdp.send('Input.dispatchTouchEvent',{type:'touchMove',touchPoints:[{x:nx,y}]});
     else await page.mouse.move(nx,y);
    }
    if(cdp)await cdp.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});else await page.mouse.up();
    const interval=nodeClock.now()-start;
    const sample=await page.evaluate(()=>{
     const m=window.viewerMetrics!;m.watch=false;
     const data=document.querySelector<HTMLElement>('#map')?.dataset;
     return {draws:m.draws,detail:data?.detail,stream:data?.worldStream,forest:data?.forest};
    });
    const {draws,...state}=sample;
    const gaps=draws.slice(1).map((t,i)=>t-draws[i]).sort((a,b)=>a-b);
    if(!response?.ok()||!loading.lcp||gaps.length<2||errors.length)failed=true;
    console.log(JSON.stringify({target:target.href,chromium:browser.version(),software,profile,trial,
      status:response?.status(),...loading,firstCanvasOpportunityMs:first,
      motion:{renderedFrames:draws.length,windowMs:interval,fps:draws.length*1000/interval,
        p95GapMs:gaps[Math.ceil(gaps.length*.95)-1]??null,...state},errors}));
   }catch(e){failed=true;console.log(JSON.stringify({profile,trial,error:String(e),errors}));}
   finally{await context.close();}
  }
 }
}finally{await browser.close();}
if(failed)process.exitCode=1;

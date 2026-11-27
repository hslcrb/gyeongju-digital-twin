interface ForestProbe{updates:number[];draws:number[];triangles:number[];calls:number[]}
declare const probe:(kind:string)=>Promise<ForestProbe>;
import {loadPlaywright} from '../browser-support.ts';
const {chromium}=loadPlaywright(process.env.PLAYWRIGHT_REQUIRE);
import {writeFileSync} from "node:fs";
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROMIUM??'chromium',headless:true,
  args:['--no-sandbox','--disable-dev-shm-usage','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
 const out=[];
 outer: for(const [width,height] of (process.env.ONLY_WIDE?[[1000,720]]:[[390,700],[1000,720]]))for(const variant of ['base','candidate']){
   const page=await browser.newPage({viewport:{width,height}});
   const errors:string[]=[];
   page.on('pageerror',e=>errors.push(String(e)));page.on('console',m=>{if(m.type()==='error'&&/shader|compile|validat/i.test(m.text()))errors.push(m.text().slice(0,1000));});
   try{
    await page.goto('http://127.0.0.1:5194/tests/forest-render-proof/view.html?variant='+variant,{waitUntil:'domcontentloaded'});
    await page.waitForFunction(()=>document.body.dataset.tier==='detailed'&&typeof probe==='function',{},{timeout:30000});
    const samples:Record<string,ForestProbe>={};for(const kind of ['aerial','move','turn'])samples[kind]=await page.evaluate(k=>probe(k),kind);
    if(width===390)await page.screenshot({path:'tests/forest-render-proof/'+width+'-'+variant+'.jpg',quality:84});
    out.push({width,variant,samples,errors});
    writeFileSync('tests/forest-render-proof/measurements'+(process.env.ONLY_WIDE?'-wide':'')+'.json',JSON.stringify(out,null,2));
    console.log(width,variant,Object.fromEntries(Object.entries(samples).map(([k,v])=>[k,[v.updates.toSorted((a:number,b:number)=>a-b)[6],v.draws.toSorted((a:number,b:number)=>a-b)[6],v.triangles.toSorted((a:number,b:number)=>a-b)[6],v.calls.toSorted((a:number,b:number)=>a-b)[6]]])),errors);
   }catch(e){console.error(width,variant,String(e),errors);break outer;}finally{await page.close();}
 }
 await browser.close();
})().catch(e=>{console.error(e);process.exitCode=1});

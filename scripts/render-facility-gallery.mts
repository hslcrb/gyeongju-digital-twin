/** Render repository meshes only; no browser sign-in, network source or live service. */
import assert from 'node:assert/strict';
import {createServer} from 'node:http';
import {createRequire,stripTypeScriptTypes} from 'node:module';
import {statSync,readFileSync,writeFileSync,mkdirSync,createReadStream} from 'node:fs';
import {resolve,dirname,extname,join,sep,basename} from 'node:path';
import {fileURLToPath} from 'node:url';
import {createHash} from 'node:crypto';
import type {Browser,Page,ConsoleMessage} from 'playwright-core';
import type {} from './facility-gallery-renderer.ts';
const require=createRequire(import.meta.url);
const {chromium}=require(process.env.PLAYWRIGHT_REQUIRE||'playwright-core') as typeof import('playwright-core');
const directory=dirname(fileURLToPath(import.meta.url));
type Spec=Parameters<Window['loadFacility']>[0] & {id:string;asset:string;title?:string;family?:string};
type Mode='day'|'night';
type Captured=ReturnType<Window['captureFacility']>;
type View=Captured & {file:string;sha256:string;bytes:number};
type RenderRecord={id:string;asset:string;title?:string;family:string;sha256?:string;geometry?:Awaited<ReturnType<Window['loadFacility']>>;views?:Partial<Record<Mode,View>>;status?:'rendered'|'not-rendered';error?:string};
const browserSource=stripTypeScriptTypes(readFileSync(join(directory,'facility-gallery-renderer.ts'),'utf8'),{mode:'strip'});
const args=process.argv.slice(2);
const repo=resolve(args[0]||join(directory,'..'));
const source=join(repo,'assets'), out=resolve(args[1]||join(repo,'docs/renders/facility-gallery'));
const manifest=resolve(args[2]||join(directory,'../data/facility-gallery.json'));
const three=resolve(process.env.THREE_ROOT||join(repo,'node_modules/three'));
const candidates=JSON.parse(readFileSync(manifest,'utf8')) as Spec[];
const picked=process.env.SHOT_FILTER?new RegExp(process.env.SHOT_FILTER):null;
const plan=candidates.filter(x=>!picked||picked.test(x.id));
const pathOverrides:Record<string,string>=process.env.ASSET_OVERRIDES?JSON.parse(readFileSync(process.env.ASSET_OVERRIDES,'utf8')):{};
const safe=/^[a-z0-9-]+$/;
if(!plan.length||!plan.every(x=>safe.test(x.id)&&safe.test(basename(x.asset,'.glb'))&&x.asset.endsWith('.glb')&&x.asset===basename(x.asset)))throw Error('Unsafe or empty gallery manifest');
const names=new Set(plan.map(x=>x.asset));
const TYPE:Record<string,string>={'.html':'text/html','.mjs':'text/javascript','.js':'text/javascript','.glb':'model/gltf-binary','.wasm':'application/wasm','.ktx2':'image/ktx2'};
const server=createServer((req,res)=>{
 try{
  assert(req.url);
  const u=new URL(req.url,'http://127.0.0.1');
  const p=decodeURIComponent(u.pathname);let file;
  if(p==='/')file=join(directory,'facility-gallery.html');
  else if(p==='/facility-gallery-renderer.ts'){
    res.writeHead(200,{'Content-Type':'text/javascript; charset=utf-8','Content-Length':Buffer.byteLength(browserSource)});
    return res.end(browserSource);
  }
  else if(p.startsWith('/asset/')&&names.has(p.slice(7)))file=pathOverrides[p.slice(7)]??join(source,p.slice(7));
  else if(p.startsWith('/three/')){
   file=resolve(three,p.slice(7));
   if(!file.startsWith(three+sep))throw Error();
  }else if(/^\/basis\/basis_transcoder\.(wasm|js)$/.test(p))file=join(source,'forest-basis',basename(p));
  if(!file)throw Error();
  const st=statSync(file);if(!st.isFile())throw Error();
  res.writeHead(200,{'Content-Type':TYPE[extname(file)]??'application/octet-stream','Content-Length':st.size});
  createReadStream(file).pipe(res);
 }catch{res.writeHead(404).end();}
});
function address(){
 const binding=server.address();assert(binding&&typeof binding!=='string');return 'http://127.0.0.1:'+binding.port+'/';
}
async function start(browser:Browser){
 const page=await browser.newPage({viewport:{width:896,height:540},deviceScaleFactor:1});
 await page.route('**/*',route=>route.request().url().startsWith(address())
   ||route.request().url().startsWith('blob:')?route.continue():route.abort());
 await page.goto(address(),{waitUntil:'domcontentloaded'});
 await page.waitForFunction(()=>typeof window.loadFacility==='function',{},{timeout:20000});
 return page;
}
(async()=>{
 mkdirSync(out,{recursive:true});
 await new Promise<void>((yes,no)=>server.listen(0,'127.0.0.1',yes).once('error',no));
 let browser:Browser|undefined,page:Page;
 const rows:RenderRecord[]=[];
 const sha=(x:Buffer)=>createHash('sha256').update(x).digest('hex');
 const report=()=>writeFileSync(join(out,'gallery-render-report.json'),JSON.stringify({browser:browser!.version(),rows},null,2)+'\n');
 try{
  browser=await chromium.launch({executablePath:process.env.CHROMIUM,headless:true,
   args:['--no-sandbox','--disable-dev-shm-usage','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
  page=await start(browser);
  for(const [i,spec] of plan.entries()){
   let record:RenderRecord={id:spec.id,asset:spec.asset,title:spec.title,family:spec.family??'facility'};
   const failures:string[]=[];
   const err=(e:Error)=>failures.push(String(e));const log=(m:ConsoleMessage)=>{if(m.type()==='error'&&/shader|validation|compile/i.test(m.text()))failures.push(m.text().slice(0,750));};
   page.on('pageerror',err);page.on('console',log);
   try{
    const binary=readFileSync(pathOverrides[spec.asset]??join(source,spec.asset));record.sha256=sha(binary);
    record.geometry=await page.evaluate(x=>window.loadFacility(x),spec);
    record.views={};
    for(const mode of ['day','night'] as const){
     const {jpg,measured}=await page.evaluate(mode=>{
      const measured=window.captureFacility(mode);
      return {measured,jpg:document.querySelector('canvas')!.toDataURL('image/jpeg',.86).split(',')[1]};
     },mode);
     if(measured.calls<3||record.geometry.triangles<20||failures.length)throw Error(failures.join('; ')||'No WebGL draw');
     const image=Buffer.from(jpg,'base64');
     if(image.length<3500)throw Error('Blank frame');
     record.views[mode]={file:spec.id+'-'+mode+'.jpg',sha256:sha(image),...measured,bytes:image.length};
     writeFileSync(join(out,record.views[mode].file),image);
    }
    if(record.views.day!.sha256===record.views.night!.sha256)throw Error('Day and night produced same bytes');
    record.status='rendered';
   }catch(error){record={...record,status:'not-rendered',error:String(error).slice(0,850)};}
   finally{page.off('pageerror',err);page.off('console',log);}
   rows.push(record);report();console.log(i+1,plan.length,spec.id,record.status,record.error??'');
   if((i+1)%16===0&&i+1<plan.length){await page.close();page=await start(browser);}
  }
 }finally{await browser?.close();await new Promise<void>(r=>server.close(()=>r()));}
})().catch(e=>{console.error(e);process.exitCode=1;});

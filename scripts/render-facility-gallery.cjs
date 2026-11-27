/** Render repository meshes only; no browser sign-in, network source or live service. */
const {createServer}=require('node:http');
const {stripTypeScriptTypes}=require('node:module');
const {statSync,readFileSync,writeFileSync,mkdirSync,createReadStream}=require('node:fs');
const {resolve,dirname,extname,join,sep,basename}=require('node:path');
const {createHash}=require('node:crypto');
const {chromium}=require(process.env.PLAYWRIGHT_REQUIRE||'playwright');
const directory=dirname(__filename);
const browserSource=stripTypeScriptTypes(readFileSync(join(directory,'facility-gallery-renderer.ts'),'utf8'),{mode:'strip'});
const args=process.argv.slice(2);
const repo=resolve(args[0]||join(directory,'..'));
const source=join(repo,'assets'), out=resolve(args[1]||join(repo,'docs/renders/facility-gallery'));
const manifest=resolve(args[2]||join(directory,'../data/facility-gallery.json'));
const three=resolve(process.env.THREE_ROOT||join(repo,'node_modules/three'));
const candidates=JSON.parse(readFileSync(manifest,'utf8'));
const picked=process.env.SHOT_FILTER?new RegExp(process.env.SHOT_FILTER):null;
const plan=candidates.filter(x=>!picked||picked.test(x.id));
const pathOverrides=process.env.ASSET_OVERRIDES?JSON.parse(readFileSync(process.env.ASSET_OVERRIDES,'utf8')):{};
const safe=/^[a-z0-9-]+$/;
if(!plan.length||!plan.every(x=>safe.test(x.id)&&safe.test(basename(x.asset,'.glb'))&&x.asset.endsWith('.glb')&&x.asset===basename(x.asset)))throw Error('Unsafe or empty gallery manifest');
const names=new Set(plan.map(x=>x.asset));
const TYPE={'.html':'text/html','.mjs':'text/javascript','.js':'text/javascript','.glb':'model/gltf-binary','.wasm':'application/wasm','.ktx2':'image/ktx2'};
const server=createServer((req,res)=>{
 try{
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
async function start(browser){
 const page=await browser.newPage({viewport:{width:896,height:540},deviceScaleFactor:1});
 await page.route('**/*',route=>route.request().url().startsWith('http://127.0.0.1:'+server.address().port+'/')
   ||route.request().url().startsWith('blob:')?route.continue():route.abort());
 await page.goto('http://127.0.0.1:'+server.address().port+'/',{waitUntil:'domcontentloaded'});
 await page.waitForFunction(()=>typeof loadFacility==='function',{},{timeout:20000});
 return page;
}
(async()=>{
 mkdirSync(out,{recursive:true});
 await new Promise((yes,no)=>server.listen(0,'127.0.0.1',yes).once('error',no));
 let browser,page;
 const rows=[];
 const sha=x=>createHash('sha256').update(x).digest('hex');
 const report=()=>writeFileSync(join(out,'gallery-render-report.json'),JSON.stringify({browser:browser.version(),rows},null,2)+'\n');
 try{
  browser=await chromium.launch({executablePath:process.env.CHROMIUM,headless:true,
   args:['--no-sandbox','--disable-dev-shm-usage','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
  page=await start(browser);
  for(const [i,spec] of plan.entries()){
   let record={id:spec.id,asset:spec.asset,title:spec.title,family:spec.family??'facility'};
   const failures=[];
   const err=e=>failures.push(String(e));const log=m=>{if(m.type()==='error'&&/shader|validation|compile/i.test(m.text()))failures.push(m.text().slice(0,750));};
   page.on('pageerror',err);page.on('console',log);
   try{
    const binary=readFileSync(pathOverrides[spec.asset]??join(source,spec.asset));record.sha256=sha(binary);
    record.geometry=await page.evaluate(x=>loadFacility(x),spec);
    record.views={};
    for(const mode of ['day','night']){
     const {jpg,measured}=await page.evaluate(mode=>{
      const measured=captureFacility(mode);
      return {measured,jpg:document.querySelector('canvas').toDataURL('image/jpeg',.86).split(',')[1]};
     },mode);
     if(measured.calls<3||record.geometry.triangles<20||failures.length)throw Error(failures.join('; ')||'No WebGL draw');
     const image=Buffer.from(jpg,'base64');
     if(image.length<3500)throw Error('Blank frame');
     record.views[mode]={file:spec.id+'-'+mode+'.jpg',sha256:sha(image),...measured,bytes:image.length};
     writeFileSync(join(out,record.views[mode].file),image);
    }
    if(record.views.day.sha256===record.views.night.sha256)throw Error('Day and night produced same bytes');
    record.status='rendered';
   }catch(error){record={...record,status:'not-rendered',error:String(error).slice(0,850)};}
   finally{page.off('pageerror',err);page.off('console',log);}
   rows.push(record);report();console.log(i+1,plan.length,spec.id,record.status,record.error??'');
   if((i+1)%16===0&&i+1<plan.length){await page.close();page=await start(browser);}
  }
 }finally{await browser?.close();await new Promise(r=>server.close(r));}
})().catch(e=>{console.error(e);process.exitCode=1;});

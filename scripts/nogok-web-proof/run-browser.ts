import {loadPlaywright} from '../../tests/browser-support.ts';
const {chromium}=loadPlaywright(process.env.PLAYWRIGHT_REQUIRE);
(async()=>{
 const b=await chromium.launch({executablePath:process.env.CHROMIUM_BIN,headless:true,args:['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
 for(const [w,h,track] of ([[980,660,false],[980,660,true],[390,640,false]] as const))for(const after of [false,true]){
  const p=await b.newPage({viewport:{width:w,height:h}});const errors:string[]=[];
  p.on('pageerror',e=>errors.push(e.message));p.on('console',m=>{if(m.type()==='error')errors.push(m.text())});
  await p.goto((process.env.PROOF_URL || "http://127.0.0.1:5173/scripts/nogok-web-proof/")+'?'+[after?'after':'',track?'track':''].filter(Boolean).join('&'));await p.waitForFunction(()=>!!window.nogokProof,{},{timeout:20000});
  const s=await p.evaluate(()=>window.nogokProof);
  await p.screenshot({path:'docs/renders/nogok-rail-bridge-web-'+w+'-'+(track?'track-':'road-')+(after?'after':'before')+'.jpg',quality:91});
  if(errors.length||!s||s.after!==after||!s.success||!s.roadVisible||s.railIndexCount!==46350-(after?114:0)||s.bridgeVisible!==after)throw Error(JSON.stringify({errors,s}));
  console.log(w,h,s,errors);await p.close();
 }
 await b.close();
})().catch(e=>{console.error(e);process.exit(1)});

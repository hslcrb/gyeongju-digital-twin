import type {} from './scene.ts';
import {loadPlaywright} from '../../tests/browser-support.ts';
const {chromium}=loadPlaywright(process.env.PLAYWRIGHT_REQUIRE);
(async()=>{
 const b=await chromium.launch({executablePath:process.env.CHROMIUM_BIN,headless:true,args:['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
 for(const [w,h] of [[980,660],[390,844]])for(const after of [false,true]){
  const p=await b.newPage({viewport:{width:w,height:h}});const errors:string[]=[];
  p.on('pageerror',e=>errors.push(e.message));p.on('console',m=>{if(m.type()==='error')errors.push(m.text())});
  await p.goto((process.env.PROOF_URL || "http://127.0.0.1:5173/scripts/hwarang-web-proof/")+(after?'?after':''));await p.waitForFunction(()=>!!window.hwarangGradeProof,{},{timeout:20000});
  const s=await p.evaluate(()=>window.hwarangGradeProof);
  await p.screenshot({path:'docs/renders/hwarang-grade-web-'+w+'-'+(after?'after':'before')+'.jpg',quality:91});
  if(errors.length||!s||s.after!==after||!s.verifiedRoadVisible||s.approximateLocalRoadVisible===after)throw Error(JSON.stringify({errors,s}));
  console.log(w,h,s,errors);await p.close();
 }
 await b.close();
})().catch(e=>{console.error(e);process.exit(1)});

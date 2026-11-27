
interface ProofSample{mode:string;aaMode:string;samples:number;triangles:number;pixels:number}
interface MotionProof{enabled:boolean;samples:{fixed:ProofSample;motion:ProofSample};captures:Record<string,string>}
declare global {interface Window {runMotionResolutionProof(): Promise<MotionProof[]>}}
import {loadPlaywright} from './browser-support.ts';
const {chromium}=loadPlaywright(process.env.PLAYWRIGHT_REQUIRE);
import {writeFile} from "node:fs/promises";import {resolve} from "node:path";import assert from "node:assert/strict";
(async()=>{
 const b=await chromium.launch({executablePath:process.env.CHROMIUM,headless:true,args:['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
 try{
  const p=await b.newPage({viewport:{width:390,height:800},deviceScaleFactor:3,isMobile:true,hasTouch:true});
  const errors:string[]=[];p.on('pageerror',e=>errors.push(e.message));p.on('console',m=>{if(m.type()==='error')errors.push(m.text());});
  await p.goto(process.env.PROOF_URL+'/tests/mobile-motion-web-proof/');
  await p.waitForFunction(()=>typeof window.runMotionResolutionProof==='function');
  const results=await p.evaluate(()=>window.runMotionResolutionProof());
  for(const {enabled,samples,captures} of results){
   const {fixed,motion}=samples;
   assert.equal(fixed.mode,'idle-quality');assert.equal(motion.mode,'mobile-motion');
   assert.equal(fixed.aaMode,enabled?'edge':'native');assert.equal(motion.aaMode,fixed.aaMode);
   assert.equal(fixed.samples,motion.samples);assert.ok(fixed.triangles>3000);assert.equal(fixed.triangles,motion.triangles);assert.ok(motion.samples>=2);
   assert.ok((motion.pixels/fixed.pixels)<.55);
   for(const [k,bytes] of Object.entries(captures))if(process.env.SHOT_DIR)
    await writeFile(resolve(process.env.SHOT_DIR,'mobile-motion-city-'+k+'.png'),Buffer.from(bytes,'base64'));
   console.log(JSON.stringify({enabled,samples,pixelReduction:1-motion.pixels/fixed.pixels}));
  }
  assert.deepEqual(errors,[]);
 }finally{await b.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});

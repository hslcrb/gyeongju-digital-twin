import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync,rmSync,writeFileSync} from 'node:fs';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {Raycaster,Vector3,Mesh,BufferGeometry,Float32BufferAttribute,MeshBasicMaterial} from 'three';
import ts from 'typescript';
const file=p=>new URL('../'+p,import.meta.url),raw=p=>readFileSync(file(p));
const code=ts.transpileModule(raw('src/flight-terrain.ts').toString(),{compilerOptions:{module:ts.ModuleKind.ESNext,target:ts.ScriptTarget.ES2022}}).outputText;
const scratch=file('.flight-authored-coast-'+process.pid+'.mjs');writeFileSync(scratch,code);
let solver;try{solver=await import(scratch.href);}finally{rmSync(scratch,{force:true});}
const {createFlightTerrain,sweepFlight,flightClearance}=solver;
const loader=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
const open=async name=>(await loader.parseAsync(Uint8Array.from(raw('assets/'+name+'.glb')).buffer,'')).scene;
const ray=(x,z)=>new Raycaster(new Vector3(x,2,z),new Vector3(0,-1,0));
test('flight descent stops above the actual optimized Wonseong grass dome but not unrelated green geometry',async()=>{
 const [regional,tomb]=await Promise.all([open('gyeongju'),open('wonseong-tomb')]);
 const [e,n]=JSON.parse(raw('data/wonseong-tomb.json')).projectedCenter,x=e/1000,z=-n/1000;
 const floor=createFlightTerrain();
 floor.add(regional);
 const plain=floor.height(x,z);assert.ok(plain>.23);
 assert.equal(floor.add(tomb,{asset:'wonseong-tomb.glb'}),true);
 const dome=floor.height(x,z);assert.ok(dome-plain>.00599&&dome-plain<.00601);
 const eye={x,y:dome+.040,z};sweepFlight(eye,0,-1,0,floor.height);
 assert.ok(Math.abs(eye.y-dome-flightClearance)<1e-9);
 const mat=new MeshBasicMaterial();mat.name='grass';
 const geometry=new BufferGeometry();
 geometry.setAttribute('position',new Float32BufferAttribute([x-.1,.9,z-.1,x+.1,.9,z-.1,x,.9,z+.1],3));
 assert.equal(floor.add(new Mesh(geometry,mat),{asset:'unrelated-public-roof.glb'}),false);
 assert.equal(floor.height(x,z),dome);
});
test('the actual Cheoksa rocks raise the flight floor only while original Gampo is mounted',async()=>{
 const [gampo,rocks]=await Promise.all([open('gampo'),open('cheoksa-north-rock')]);
 const floor=createFlightTerrain();
 floor.add(gampo);
 let visible=false;
 assert.ok(floor.add(rocks,{asset:'cheoksa-north-rock.glb',active:()=>visible}));
 const nodes=[];rocks.traverse(n=>{if(n.isMesh&&/^CheoksaNorth_Exposed_Rock_/.test(n.name))nodes.push(n);});
 assert.equal(nodes.length,3);
 for(const {ring:{outer}} of JSON.parse(raw('data/cheoksa-north-rock.odbl.json')).rocks){
  let pairs=0;
  const xs=outer.map(p=>p[0]),zs=outer.map(p=>-p[1]);
  for(let e=Math.min(...xs)+.4;e<Math.max(...xs);e+=.49)
   for(let n=Math.min(...zs)+.41;n<Math.max(...zs);n+=.49){
    const x=e/1000,z=n/1000,top=ray(x,z).intersectObjects(nodes,false)[0]?.point.y;
    if(!Number.isFinite(top))continue;
    visible=false;const original=floor.height(x,z);
    visible=true;const raised=floor.height(x,z);
    if(top-original<.00003)continue;
    assert.ok(Math.abs(top-raised)<.000001);
    const eye={x,y:.08,z};sweepFlight(eye,0,-1,0,floor.height);
    assert.ok(eye.y>=raised+flightClearance-1e-9);
    pairs++;
   }
  assert.ok(pairs>30);
 }
});

test('retained Jeonchon rock faces are solid without treating the dry mineral apron as elevated ground',async()=>{
 const [regional,rocks]=await Promise.all([open('gyeongju'),open('jeonchon-outer-rock-exposure')]);
 const floor=createFlightTerrain();floor.add(regional);
 rocks.updateWorldMatrix(true,true);
 const surfaces=[];rocks.traverse(o=>{if(o.isMesh&&/^Jeonchon_Outer_Exposed_Rock_/.test(o.name))surfaces.push(o);});
 assert.equal(surfaces.length,3);
 let actual=0;
 for(const rock of surfaces){
  const p=rock.geometry.getAttribute('position');
  for(let i=0;i<p.count;i+=Math.max(1,Math.floor(p.count/30))){
   const w=new Vector3().fromBufferAttribute(p,i).applyMatrix4(rock.matrixWorld);
   const x=w.x,z=w.z,top=ray(x,z).intersectObjects(surfaces,false)[0]?.point.y;
   if(!Number.isFinite(top))continue;
   const base=floor.height(x,z);
   assert.ok(base>=0);
   floor.add(rocks,{asset:'jeonchon-outer-rock-exposure.glb'});
   assert.ok(Math.abs(floor.height(x,z)-top)<.000002);
   actual++;break;
  }
 }
 assert.equal(actual,3);
});

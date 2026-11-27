import {test} from 'node:test';
import assert from 'node:assert/strict';
import {Vector3,BoxGeometry,Mesh,MeshStandardMaterial} from 'three';
import {sweepFlight,flightClearance} from '../src/flight-terrain.ts';
import {createFlightSolids,flightBodyRadius,flightCameraNear} from '../src/flight-solids.ts';
const ridge=(x:number)=>x>=.00055&&x<=.00075?.02:0;
const peak=(x0:number,_z0:number,x1:number)=>Math.min(x0,x1)<=.00075&&Math.max(x0,x1)>=.00055?.02:0;
test('actual swept path rises before crossing the leading edge of a sub-step ridge',()=>{
 const eye=new Vector3(0,.004,0),legs:[Vector3,Vector3][]=[];
 sweepFlight(eye,.004,0,0,ridge,{peak,stop:(p,d)=>{legs.push([p.clone(),d.clone()]);return 1;}});
 assert.equal(eye.x,.004);
 assert.ok(legs.length>0);
 for(const [start,move] of legs)for(let i=0;i<=100;i++){
  const y=start.y+i*move.y/100,x=start.x+i*move.x/100;
  assert.ok(y>=ridge(x)+flightClearance-1e-9,'clearance violated at '+JSON.stringify({x,y}));
 }
});
test('early ridge beneath a low canopy blocks the camera instead of lifting through it',()=>{
 const solids=createFlightSolids();
 const roof=new Mesh(new BoxGeometry(.012,.00014,.010),new MeshStandardMaterial());
 roof.name='Fabricated test canopy';roof.position.set(.000,.009,0);
 solids.add(roof);
 const eye=new Vector3(0,.004,0);
 let blocked=false;
 sweepFlight(eye,.004,0,0,ridge,{peak,stop:solids.stop,collision:b=>blocked=b});
 assert.equal(blocked,true);
 assert.equal(eye.x,0,'no forward movement through the ridge after overhead collision');
 assert.ok(eye.y<=.009-flightBodyRadius+.00001,'eye did not pass through the canopy');
 assert.equal(solids.trace.obstacle,roof.name);
});
test('clear retreat and placement on horizontal terrain are unaffected',()=>{
 const eye=new Vector3(0,.006,0);
 sweepFlight(eye,-.004,-.003,0,()=>0);
 assert.equal(eye.x,-.004);
 assert.equal(eye.y,flightClearance);
});
test('the perspective near plane fits inside the swept collision body including ultrawide corners',()=>{
 const n=flightCameraNear(70,3.6);
 const vertical=Math.tan(70*Math.PI/360),horizontal=vertical*3.6;
 assert.ok(n<.00035);
 assert.ok(n*Math.hypot(1,vertical,horizontal)<flightBodyRadius);
 assert.equal(flightCameraNear(42,16/9),.00035);
});

test('the exact Geunhwa rear shell blocks a short real GLB flight segment before its roof or front details',async ()=>{
 const {readFile}=await import('node:fs/promises');
 const {GLTFLoader}=await import('three/addons/loaders/GLTFLoader.js');
 const {MeshoptDecoder}=await import('three/addons/libs/meshopt_decoder.module.js');
 const b=await readFile(new URL('../assets/geunhwa-middle-exterior.glb',import.meta.url));
 const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(Uint8Array.from(b).buffer,'');
 const index=createFlightSolids();index.add(scene);
 const shell=scene.getObjectByName('02_Enclosure_CreamShadow');
 const start=new Vector3(1.430,.101,-4.417),forward=new Vector3(0,0,.025);
 const hit=index.stop(start,forward);
 assert.match(index.trace.obstacle,/^02_Enclosure_/);
 assert.ok(.70<hit&&hit<.97,String(hit));assert.ok(shell);
 shell.visible=false;
 assert.equal(index.stop(start,forward),1,'without its exact face no invented school-wide volume blocks the same path');
 shell.visible=true;
 assert.equal(index.stop(start.clone().setY(.122),forward),1,'roof overflight still possible');
});

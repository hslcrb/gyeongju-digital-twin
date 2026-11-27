import {InstancedMesh} from 'three';
import {parseFixture} from './fixture-json.mts';
import {Group, Mesh, type Object3DEventMap} from 'three';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {test} from 'node:test';
import {Raycaster,Vector3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import { type PathLike } from 'fs';
import { type FileHandle } from 'fs/promises';
const local = await load(process.env.SEOCHEON_GLB ?? 'assets/seocheon-left-bank.glb');
const region = await load(process.env.SEOCHEON_REGIONAL_GLB ?? new URL('../assets/gyeongju.glb',import.meta.url));
const data=parseFixture<typeof import('../data/seocheon-corridor.odbl.json')>((await readFile('data/seocheon-corridor.odbl.json')).toString('utf8'));
const find=(scene: Group<Object3DEventMap>,pat: RegExp)=>{const items:Mesh[]=[];scene.traverse((o)=>{if((o instanceof Mesh)&&pat.test(o.name))items.push(o)});return items};
const bank=find(local,/^Seocheon_Local_Bank_Paired_DSM$/);
const water=find(local,/^Seocheon_Local_Water_Visible_Only(?:_SouthJoin)?$/);
const sand=find(local,/^Seocheon_Local_ExposedSand_Airphoto_Only$/);
const dsm=find(region,/Copernicus_DSM/);
const ray=(meshes:Mesh[],x: number,y: number)=>{const hits=new Raycaster(new Vector3(x/1000,2,-y/1000),new Vector3(0,-1,0),0,3).intersectObjects(meshes,false);return hits.length?hits[0].point.y*1000:undefined};
test('actual regional seams have no sampled gap or outside overlap; dry within 1.1 cm, caps within 6 cm',()=>{
 assert.ok(bank.length&&dsm.length);
 const [x0,y0,x1,y1]=data.rectM;const n=100;let dry=0,max=0,capCount=0,capMax=0;
 for(const [a,b,d] of [[[x0,y0],[x1,y0],[0,1]],[[x0,y1],[x1,y1],[0,-1]],[[x0,y0],[x0,y1],[1,0]],[[x1,y0],[x1,y1],[-1,0]]]){
   for(let k=1;k<n;k++){
     const x=a[0]+(b[0]-a[0])*k/n,y=a[1]+(b[1]-a[1])*k/n;
     const e=.025,xi=x+d[0]*e,yi=y+d[1]*e,xo=x-d[0]*e,yo=y-d[1]*e;
     const newZ=ray(bank,xi,yi),oldIn=ray(dsm,xi,yi),oldOut=ray(dsm,xo,yo);
     assert.ok(Number.isFinite(oldOut));
     assert.equal(ray([...bank,...water,...sand],xo,yo),undefined);
     if(!Number.isFinite(newZ)){
       const inland=ray([...water,...sand],xi,yi);
       assert.ok(Number.isFinite(inland),`terrain gap at ${xi},${yi}`);
       assert.ok(inland!==undefined&&oldIn!==undefined);capMax=Math.max(capMax,Math.abs(inland-oldIn));capCount++;continue;
     }
     assert.ok(newZ!==undefined&&oldIn!==undefined);max=Math.max(max,Math.abs(newZ-oldIn));dry++;
   }
 }
 assert.ok(dry>140);assert.ok(max<.011,`${max}m max seam difference`);
 assert.ok(capCount>80);assert.ok(capMax<.060,`${capMax}m maximum water/sand exterior cap mismatch`);
 console.log(`cap pairs=${capCount} max seam height diff=${capMax.toFixed(6)} m`);
 console.log(`regional dry pairs=${dry}, outside rays=${4*(n-1)}, max-height-difference=${max.toFixed(6)} m`);
});
test('separate optical water and exposed sand have no projected interior overlap',()=>{
 assert.equal(water.length,2);assert.equal(sand.length,1);
 const [x0,y0,x1,y1]=data.rectM;let count=0,max=0,bar=0;
 for(let x=x0+2;x<x1;x+=5)for(let y=y0+2;y<y1;y+=5){
   const w=ray(water,x,y);const s=ray(sand,x,y); const land=ray(bank,x,y);
   if(Number.isFinite(s))bar++;
   if(!Number.isFinite(w))continue;
   assert.equal(s,undefined);assert.equal(land,undefined);
   if(y>y0+34&&y<y1-34){assert.ok(w!==undefined);max=Math.max(max,Math.abs(w-56.48));count++;}
 }
 assert.ok(count>660);assert.ok(bar>150);assert.ok(max<.019);
 console.log(`optical samples=${count}, exposed sand samples=${bar}, visual ripple max=${max.toFixed(6)}m`);
});
test('north and south optical sections touch with an identical plane and no overlap',()=>{
 const [n]=water.filter(m=>!m.name.endsWith('SouthJoin')), [s]=water.filter(m=>m.name.endsWith('SouthJoin'));
 assert.ok(n&&s);
 const y=data.extensionSeamNorthM,d=.01;let min=Infinity,max=0,joints=0;
 for(let x=-1165;x<-1020;x+=.4){
   const n0=ray([n],x,y+d),s0=ray([s],x,y-d);
   assert.ok(Number.isFinite(n0)&&Number.isFinite(s0));
   assert.equal(ray([n],x,y-d),undefined);assert.equal(ray([s],x,y+d),undefined);
   assert.ok(n0!==undefined&&s0!==undefined);max=Math.max(max,Math.abs(n0-s0));min=Math.min(min,n0,s0);joints++;
 }
 assert.ok(max<.005,`junction mismatch ${max}m`);assert.ok(min>56.46&&min<56.50);
 assert.ok(data.extensionAreaM2>22000);
 assert.ok(Object.values(data.existingMappedTrailDistanceM).every(x=>x>6.3));
 console.log(`internal shared-boundary pairs=${joints} across ${(joints*.4).toFixed(1)}m, maximum height difference=${max.toFixed(6)}m`);
});
test('all near/far plant prototypes use equal matrices and exact shared roots',()=>{
 const near=find(local,/^SeocheonPlantNear_/),far=find(local,/^SeocheonPlantFar_/);
 assert.equal(near.length,far.length);assert.equal(near.length,63);let plant=0;
 for(const a of near){
   const b=far.find(x=>x.name===a.name.replace('Near_','Far_'));assert.ok(b,a.name);
   assert.deepEqual(a.matrixWorld.elements,b.matrixWorld.elements,a.name);
   if(a instanceof InstancedMesh){assert.ok(b instanceof InstancedMesh);assert.deepEqual(a.instanceMatrix.array,b.instanceMatrix.array);plant+=a.count}
   else {assert.ok(!(b instanceof InstancedMesh));plant++}
 }
 assert.equal(plant,1917);
});
async function load(path: PathLike|FileHandle){const b=await readFile(path); const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength),'');scene.updateMatrixWorld(true);return scene;}

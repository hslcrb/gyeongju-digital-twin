import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync as read} from 'node:fs';
import {Box3,Vector3,Raycaster,Matrix4} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const r=new URL('../',import.meta.url),get=f=>new URL(f,r);
const D=JSON.parse(read(get('data/oreung-exterior.odbl.json'))),M=JSON.parse(read(get('src/oreung-places.json')));
const src=read(get('assets/oreung-exterior.glb'));const info=JSON.parse(src.subarray(20,20+src.readUInt32LE(12)).toString());
const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(src.buffer.slice(src.byteOffset,src.byteOffset+src.byteLength),'');
scene.updateMatrixWorld(true);
const a=[],near=[],far=[];scene.traverse(o=>{if(o.isMesh)a.push(o);if(o.name.startsWith('OreungPineNear_'))near.push(o);if(o.name.startsWith('OreungPineFar_'))far.push(o);});
const ray=(p,ob,dn=true)=>new Raycaster(new Vector3(p[0]/1000,dn ? .5 : 0,-p[1]/1000),new Vector3(0,dn?-1:1,0),0,1).intersectObject(ob,true)[0]?.point.y*1000;
function within([x,y],ring){
 let d=false;
 for(let i=0;i<ring.length;i++){
  const [x1,y1]=ring[i],[x2,y2]=ring[(i+1)%ring.length];
  if((y1>y)!==(y2>y)&&x<(x2-x1)*(y-y1)/(y2-y1)+x1)d=!d;
 }
 return d;
}
test('all five mapped exterior footprints stay in place and the double crest is one closed body',()=>{
 assert.equal(D.parkWay,477256796);
 assert.deepEqual(M.map(q=>q.xy),[D.moundView,D.publicPathView]);
 let count=0,crests=0;
 for(const m of D.mounds){
  const ob=scene.getObjectByName('Oreung_Mound_'+m.id);assert.ok(ob?.isMesh);count++;crests+=m.peaks.length;
  const b=new Box3().setFromObject(ob);
  assert.ok(Math.abs(b.min.x*1000-Math.min(...m.outline.map(p=>p[0])))<.02);
  assert.ok(Math.abs(-b.max.z*1000-Math.min(...m.outline.map(p=>p[1])))<.02);
  for(const p of m.peaks){
   assert.ok(within(p,m.outline));
   assert.ok(Number.isFinite(ray(p,ob,true)));assert.ok(Number.isFinite(ray(p,ob,false)),'solid sealed base');
  }
  if(m.peaks.length===2){
    const [p,q]=m.peaks, sm=[(p[0]+q[0])/2,(p[1]+q[1])/2];
    const base=ray(sm,ob,false), saddle=ray(sm,ob,true);
    assert.ok(saddle>base+1.0,'two lobes connect above base');
    assert.ok(saddle<Math.min(ray(p,ob,true),ray(q,ob,true))-0.5,'visible crown saddle');
  }
 }
 assert.equal(count,5);assert.equal(crests,6);
 const waterSheet=[...a].find(a=>/검수용|DSM|수역|숭덕전/.test(a.name));assert.equal(waterSheet,undefined);
 assert.equal(info.images?.length||0,0);
 assert.ok(scene.getObjectByName('Oreung_Public_Walk_Actual_OSM'));
 assert.ok(scene.getObjectByName('Oreung_Same_Forest_Footprint_Color'));
});
test('all 336 representative pine trees stay in scoped woodland and both LODs use identical transforms',()=>{
 const key=n=>n.name.replace(/^OreungPine(?:Near|Far)_/,'');
 const look=new Map(near.map(o=>[key(o),o]));
 const num=o=>o.isInstancedMesh?o.count:1;
 let total=0;
 assert.equal(near.length,80);assert.equal(far.length,80);
 for(const f of far){
  const n=look.get(key(f));assert.ok(n);assert.equal(num(n),num(f));total+=num(n);
  assert.deepEqual(n.matrixWorld.elements,f.matrixWorld.elements);
  if(n.isInstancedMesh)assert.deepEqual(n.instanceMatrix.array,f.instanceMatrix.array);
  assert.ok(n.geometry.index.count>f.geometry.index.count*7,'distinct needle mesh vs cheap silhouette');
  const mat=new Matrix4();
  for(let i=0;i<num(n);i++){
    if(n.isInstancedMesh)n.getMatrixAt(i,mat);else mat.identity();
    const o=new Vector3().setFromMatrixPosition(mat).applyMatrix4(n.matrixWorld);
    const p=[o.x*1000,-o.z*1000];
    assert.ok(Object.values(D.woodland).some(q=>within(p,q.outer)&&q.holes.every(h=>!within(p,h))));
    assert.ok(!within(p,D.lawn));
  }
 }
 assert.equal(total,336);
});
test('the exact apply-if-mounted world fallback mask preserves holes, only includes scoped OSM wood and lawn',()=>{
 const mask=JSON.parse(read(get('src/oreung-forest-footprints.json')));assert.equal(mask.length,4);
 for(const [i,q] of mask.entries()){
  if(i<3)assert.deepEqual(q,Object.values(D.woodland)[i]);
  else assert.deepEqual(q,{outer:D.lawn,holes:[]});
  assert.deepEqual(q.outer[0],q.outer.at(-1));
 }
 assert.ok(within(D.target,mask.at(-1).outer));
 assert.ok(mask.every(p=>!within([0,0],p.outer)));
});

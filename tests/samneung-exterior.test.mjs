import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync as read} from 'node:fs';
import {Box3,Vector3,Raycaster,Matrix4} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const r=new URL('../',import.meta.url),get=f=>new URL(f,r);
const D=JSON.parse(read(get('data/samneung-exterior.odbl.json'))),M=JSON.parse(read(get('src/samneung-places.json')));
const src=read(get('assets/samneung-exterior.glb'));const info=JSON.parse(src.subarray(20,20+src.readUInt32LE(12)).toString());
const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(src.buffer.slice(src.byteOffset,src.byteOffset+src.byteLength),'');
scene.updateMatrixWorld(true);
const rr=read(process.env.SAMNEUNG_REGIONAL_GLB??new URL('../assets/gyeongju.glb',import.meta.url));
const {scene:region}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(rr.buffer.slice(rr.byteOffset,rr.byteOffset+rr.byteLength),'');
region.updateMatrixWorld(true);let dsm;region.traverse(o=>{if(o.isMesh&&o.name.includes('Copernicus_DSM'))dsm=o});
assert.ok(dsm);
const a=[],near=[],far=[];scene.traverse(o=>{if(o.isMesh)a.push(o);if(o.name.startsWith('SamneungPineNear_'))near.push(o);if(o.name.startsWith('SamneungPineFar_'))far.push(o);});
const ray=(p,ob,dn=true)=>new Raycaster(new Vector3(p[0]/1000,dn ? .5 : 0,-p[1]/1000),new Vector3(0,dn?-1:1,0),0,1).intersectObject(ob,true)[0]?.point.y*1000;
function within([x,y],ring){
 let d=false;
 for(let i=0;i<ring.length;i++){
  const [x1,y1]=ring[i],[x2,y2]=ring[(i+1)%ring.length];
  if((y1>y)!==(y2>y)&&x<(x2-x1)*(y-y1)/(y2-y1)+x1)d=!d;
 }
 return d;
}
test('three exterior mounds have sealed bases, published reference relief and raycast terrain contact',()=>{
 assert.equal(D.osmSite,793392343);
 assert.equal(D.excludedNeighbor,793392344);
 assert.deepEqual(M.map(q=>q.xy),[D.moundView,D.publicPathView]);
 let count=0,crests=0;
 for(const m of D.mounds){
  const ob=scene.getObjectByName('Samneung_Mound_'+m.id);assert.ok(ob?.isMesh);count++;crests+=m.peaks.length;
  const b=new Box3().setFromObject(ob);
  assert.ok(Math.abs(b.min.x*1000-Math.min(...m.outline.map(p=>p[0])))<.02);
  assert.ok(Math.abs(-b.max.z*1000-Math.min(...m.outline.map(p=>p[1])))<.02);
  for(const p of m.peaks){
   assert.ok(within(p,m.outline));
   assert.ok(Number.isFinite(ray(p,ob,true)));assert.ok(Number.isFinite(ray(p,ob,false)),'solid sealed base');
  }
  const c=m.peaks[0],max=ray(c,ob,true),bases=m.outline.slice(0,-1).map(q=>ray(q,dsm)).sort((a,b)=>a-b);
  assert.ok(Math.abs(max-bases[bases.length>>1]-(m.referenceReliefM+.115))<.035);
  for(const q of m.outline.slice(0,-1)){
   const x=c[0]+(q[0]-c[0])*.994,y=c[1]+(q[1]-c[1])*.994;
   const ground=ray([x,y],dsm),roof=ray([x,y],ob),bottom=ray([x,y],ob,false);
   assert.ok(roof>ground+.02&&roof-ground<.32,'ground seam');assert.ok(bottom<ground-.48&&bottom>ground-.95);
  }
 }
 assert.equal(count,3);assert.equal(crests,3);
 const waterSheet=[...a].find(a=>/검수용|DSM|수역|숭덕전/.test(a.name));assert.equal(waterSheet,undefined);
 assert.equal(info.images?.length||0,0);
 assert.equal(a.filter(x=>x.name.startsWith('Samneung_Public_West_Granite_Table')).length,3);
 assert.equal(a.some(x=>/trail|footpath|walkway/i.test(x.name)),false);
});
test('all 54 representative pine trees stay in scoped woodland and both LODs use identical transforms',()=>{
 const key=n=>n.name.replace(/^SamneungPine(?:Near|Far)_/,'');
 const look=new Map(near.map(o=>[key(o),o]));
 const num=o=>o.isInstancedMesh?o.count:1;
 let total=0;
 assert.equal(near.length,33);assert.equal(far.length,33);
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
    assert.ok(Math.abs(o.y*1000-ray(p,dsm)+.12)<.003,'grounded physical root');
  }
 }
 assert.equal(total,54);
});
test('the exact apply-if-mounted world fallback mask preserves holes, only includes scoped OSM wood and lawn',()=>{
 const mask=JSON.parse(read(get('src/samneung-forest-footprints.json')));assert.equal(mask.length,Object.keys(D.woodland).length+1);
 for(const [i,q] of mask.entries()){
  if(i<mask.length-1)assert.deepEqual(q,Object.values(D.woodland)[i]);
  else assert.deepEqual(q,{outer:D.lawn,holes:[]});
  assert.deepEqual(q.outer[0],q.outer.at(-1));
 }
 assert.ok(within(D.target,mask.at(-1).outer));
 assert.ok(mask.every(p=>!within([0,0],p.outer)));
});

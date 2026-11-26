import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {Vector3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const raw=p=>readFileSync(new URL('../'+p,import.meta.url)),get=p=>JSON.parse(raw(p));
const D=get('data/cheongun-pagodas.json'),Q=get('data/cheongun-context.json'),[P]=get('src/cheongun-pagodas-place.json');
const T=D.orientationDegrees*Math.PI/180,C=Math.cos(T),S=Math.sin(T);
const world=(t,[u,v])=>[t.projectedCenter[0]+C*u-S*v,t.projectedCenter[1]+S*u+C*v];
function h(x,y){
 for(const [a,b,c] of Q.regionalGround){
  const p=b[0]-a[0],q=b[1]-a[1],r=c[0]-a[0],s=c[1]-a[1],d=p*s-q*r;
  if(Math.abs(d)<1e-9)continue;
  const u=((x-a[0])*s-(y-a[1])*r)/d,v=(p*(y-a[1])-q*(x-a[0]))/d;
  if(Math.min(u,v,1-u-v)>-1e-6)return a[2]+u*(b[2]-a[2])+v*(c[2]-a[2]);
 }
 throw Error('Point not covered by actual regional terrain');
}
const base=t=>Math.max(...t.ring.map(p=>h(...world(t,p))))+.022;
test('two separate aerial plinth locations, exact active DSM and existing structures unchanged',()=>{
 assert.equal(D.osmContextNode,5450638273);
 assert.deepEqual(D.towers.map(t=>t.id),['west','east']);
 assert.equal(D.storeys,3);assert.equal(D.stepsPerRoof,5);
 const dist=Math.hypot(...D.towers[1].projectedCenter.map((q,i)=>q-D.towers[0].projectedCenter[i]));
 assert.ok(Math.abs(dist-25.628)<.015);
 for(const t of D.towers){
  const [x,y]=t.centerPixel,N=2**D.z*256,[i,j]=D.tile;
  const lon=360*(i*256+x)/N-180,lat=Math.atan(Math.sinh(Math.PI*(1-2*(j*256+y)/N)))*180/Math.PI;
  assert.ok(Math.abs(lat-t.latitudeLongitude[0])<1e-10&&Math.abs(lon-t.latitudeLongitude[1])<1e-10);
 }
 assert.deepEqual(Q.footprints,{west:{},east:{}});
 assert.deepEqual(Q.exactComparison.candidates,[]);
 assert.equal(Q.exactComparison.regionalDeploymentGitBlob,'936fec0a7e2bb40502693912f4f647e30812f7dd');
 assert.ok(Q.exactComparison.parkBoundsDistance>238&&Q.exactComparison.courseNearest>591);
 assert.ok(Q.nearest['gyeongju-tower-city']>675&&Q.nearest['solgeo-museum-exterior']>687);
 assert.deepEqual(P.xy,D.projectedCenter);assert.ok(Math.abs(P.elevation*2-3.39-(base(D.towers[0])+base(D.towers[1]))/2)<.001);
});
test('world-space Meshopt: both independent DSM soles, 3 actual eaves per tower, only the west crown',async()=>{
 const bytes=raw('assets/cheongun-pagodas.glb');
 assert.equal(bytes.readUInt32LE(0),0x46546c67);assert.ok(bytes.length<180_000);
 const doc=JSON.parse(bytes.toString('utf8',20,20+bytes.readUInt32LE(12)));
 assert.ok(doc.extensionsRequired.includes('EXT_meshopt_compression'));
 assert.equal(doc.meshes.length,1);assert.ok(doc.meshes[0].primitives.length<=9);
 assert.ok(!doc.images?.length&&!doc.cameras?.length);
 assert.ok(doc.materials.find(m=>m.name==='granite').pbrMetallicRoughness.baseColorFactor[0]<.5);
 const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.byteLength),'');
 scene.updateMatrixWorld(true);
 const samples=[];
 scene.traverse(o=>{if(o.isMesh)for(let i=0;i<o.geometry.attributes.position.count;i++){
  const a=new Vector3().fromBufferAttribute(o.geometry.attributes.position,i).applyMatrix4(o.matrixWorld).multiplyScalar(1000);
  samples.push([a.x,-a.z,a.y,o.material.name]);
 }});
 for(const t of D.towers){
  const [x,y]=t.projectedCenter,b=base(t);
  const localSamples=samples.filter(p=>Math.hypot(p[0]-x,p[1]-y)<5);
  assert.ok(Math.abs(Math.max(...localSamples.map(p=>p[2]))-b-t.visibleTop)<.008);
  for(const [X,Y] of t.ring.map(p=>world(t,p))){
   const q=h(X,Y)-.06;
   assert.ok(localSamples.some(p=>Math.hypot(p[0]-X,p[1]-Y)<.008&&Math.abs(p[2]-q)<.009));
  }
  for(const [radius,z] of [[2.03,4.62],[1.68,5.64],[1.39,6.46]]){
   const edge=localSamples.filter(p=>Math.abs(Math.max(Math.abs(C*(p[0]-x)+S*(p[1]-y)),Math.abs(-S*(p[0]-x)+C*(p[1]-y)))-radius)<.085&&Math.abs(p[2]-b-z)<.15);
   assert.ok(edge.length>40,`${t.id} eave radius ${radius} survives packing`);
  }
  assert.equal(localSamples.some(p=>p[2]>b+6.8),t.id==='west');
 }
});

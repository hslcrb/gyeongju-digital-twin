import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {Box3,Vector3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const read=(p)=>readFileSync(new URL('../'+p,import.meta.url));
const d=JSON.parse(read('data/gyeongju-hico-exterior.json'));
const c=JSON.parse(read('data/gyeongju-hico-context.json'));
const [place]=JSON.parse(read('src/gyeongju-hico-exterior-place.json'));
const Xfac=111320*Math.cos(35.832*Math.PI/180);
const T=d.rotationDegrees*Math.PI/180;const CX=Math.cos(T),SX=Math.sin(T);
const origin=d.projectedCenter;
const xy=([x,y])=>[origin[0]+CX*x-SX*y,origin[1]+SX*x+CX*y];
function z(x,y){
 for(const [a,b,c0] of c.ground){
  const ux=b[0]-a[0],uy=b[1]-a[1],vx=c0[0]-a[0],vy=c0[1]-a[1],D=ux*vy-uy*vx;
  if(Math.abs(D)<1e-9)continue;
  const u=((x-a[0])*vy-(y-a[1])*vx)/D,v=(ux*(y-a[1])-uy*(x-a[0]))/D;
  if(Math.min(u,v,1-u-v)>=-1e-6)return a[2]+(b[2]-a[2])*u+(c0[2]-a[2])*v;
 }
 throw new Error('Point is outside sampled local regional terrain');
}
test('mapped present HICO extent and each of two mapped roof rings preserved',()=>{
 assert.equal(d.address,'경주시 보문로 507');
 assert.deepEqual([d.shell.way,d.shell.version,d.shell.ring.length],[639680027,5,16]);
 assert.deepEqual(d.roofWays.map(k=>[k.way,k.ring.length]),[[1394158960,3],[1394158961,5]]);
 assert.equal(place.id,'hico');
 assert.equal(d.groundReferenceSha256,c.source['gyeongju.glb']);
 assert.ok(Math.abs(z(...origin)-d.displayDatumMetres)<1e-5);
 for(const m of [d.shell,...d.roofWays])for(let i=0;i<m.ring.length;i++){
  const [x,y]=xy(m.ring[i]),[lon,lat]=m.wgs84[i];
  assert.ok(Math.abs((lon-129.211)*Xfac-x)<.00001&&Math.abs((lat-35.832)*111132-y)<.00001);
 }
 assert.deepEqual(c.regionalPossible,[]);
 assert.ok(c.boxes['gyeongju-tower-city.glb'].separationMetres>670);
 assert.ok(c.boxes['gyeongju-world-park-layout.json'].separationMetres>150);
 assert.ok(c.boxes['bomun-pavilion-exterior.glb'].separationMetres>160);
});
test('GLB uses the exact world frame with draped public apron and no private or context models',async()=>{
 const bytes=read('assets/gyeongju-hico-exterior.glb');
 assert.equal(bytes.readUInt32LE(0),0x46546c67);assert.equal(bytes.readUInt32LE(8),bytes.length);
 assert.ok(bytes.length<1_300_000);
 const m=(await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.byteLength),'')).scene;
 m.updateMatrixWorld(true);
 for(const n of ['01_OSM639680027_EnvelopeBaseEdge','05_Curved_Mirrored_Curtain_Panels','07_Sculptural_Wave_Fins','12_OSM1394158961_BentUpperCladding','15_Alternating_Publicly_Visible_Roof_Bands','16_OSM1394158960_SmallRoof_PublicSilhouette','18_Original_Korean_Place_Identification'])assert.ok(m.getObjectByName(n),n);
 const bound=new Box3().setFromObject(m,true),size=bound.getSize(new Vector3()).multiplyScalar(1e3);
 assert.ok(size.x>140&&size.x<166&&size.z>132&&size.z<162);
 m.traverse(o=>assert.ok(!/interior|event.?route|security|stairs|entrance.?route|preview|tower|park.?ride/i.test(o.name),o.name));
 function triangles(o,f){
  o.traverse(m=>{
   if(!m.isMesh)return;
   const pos=m.geometry.attributes.position,ind=m.geometry.index;
   for(let i=0;i<(ind?.count??pos.count);i+=3){
    const t=[0,1,2].map(j=>new Vector3().fromBufferAttribute(pos,ind?.getX(i+j)??i+j).applyMatrix4(m.matrixWorld).multiplyScalar(1000));
    f(t);
   }
  });
 }
 const verts=[];
 triangles(m.getObjectByName('01_OSM639680027_EnvelopeBaseEdge'),t=>verts.push(...t));
 for(const o of d.shell.ring){
  const [x,y]=xy(o);const H=z(x,y)-.43;
  assert.ok(verts.some(v=>Math.hypot(v.x-x,v.z+y)<.009&&Math.abs(v.y-H)<.009));
 }
 let n=0;
 triangles(m.getObjectByName('17_PhotoVisible_Public_Apron_ExactDrape'),t=>{
  n++;
  const q=t[0].clone().add(t[1]).add(t[2]).multiplyScalar(1/3);
  for(const v of [...t,q])assert.ok(Math.abs(v.y-z(v.x,-v.z)-.065)<.014,'public paving stays above the actual terrain plane');
 });
 assert.ok(n>90);
});

import {parseFixture} from './fixture-json.mts';
import {Matrix4, Mesh, type Object3DEventMap, Object3D} from 'three';
import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {Box3,Vector3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const read=(p: string)=>readFileSync(new URL('../'+p,import.meta.url));
const d=parseFixture<typeof import('../data/gyeongju-post-office-exterior.json')>((read('data/gyeongju-post-office-exterior.json')).toString('utf8'));
const c=parseFixture<typeof import('../data/gyeongju-post-office-context.json')>((read('data/gyeongju-post-office-context.json')).toString('utf8'));
const [place]=parseFixture<typeof import('../src/gyeongju-post-office-exterior-place.json')>((read('src/gyeongju-post-office-exterior-place.json')).toString('utf8'));
const Xfac=111320*Math.cos(35.832*Math.PI/180);
const T=d.rotationDegrees*Math.PI/180;const CX=Math.cos(T),SX=Math.sin(T);
const origin=d.projectedCenter;
const xy=([x,y]:number[])=>[origin[0]+CX*x-SX*y,origin[1]+SX*x+CX*y];
function z(x:number,y:number,k:'ground'|'regionalGround'='regionalGround'){
 for(const [a,b,c0] of c[k]){
  const ux=b[0]-a[0],uy=b[1]-a[1],vx=c0[0]-a[0],vy=c0[1]-a[1],D=ux*vy-uy*vx;
  if(Math.abs(D)<1e-9)continue;
  const u=((x-a[0])*vy-(y-a[1])*vx)/D,v=(ux*(y-a[1])-uy*(x-a[0]))/D;
  if(Math.min(u,v,1-u-v)>=-1e-6)return a[2]+(b[2]-a[2])*u+(c0[2]-a[2])*v;
 }
 throw new Error('Point is outside sampled local regional terrain');
}
test('identified public map point, approximate aerial outline and no target owner in local city buildings',()=>{
 assert.equal(d.address,'경주시 화랑로 136');
 assert.deepEqual([d.osmPostOfficeNode,d.osmVersion,d.ring.length,d.upperRing.length],[1780100950,3,24,16]);
 assert.equal(place.id,'gyeongju-post-office');
 assert.equal(c.exactComparison.regionalDeploymentGitBlob,'936fec0a7e2bb40502693912f4f647e30812f7dd');
 assert.ok(Math.abs(z(origin[0],origin[1],'ground')-z(origin[0],origin[1]))<.01);
 assert.ok(Math.abs(z(origin[0],origin[1])+6.1-2*place.elevation)<.001);
 for(let i=0;i<d.ring.length;i++){
  const [x,y]=xy(d.ring[i]),[lat,lon]=d.approximateAerialRingLatitudeLongitude[i];
  assert.ok(Math.abs((lon-129.211)*Xfac-x)<.00001&&Math.abs((lat-35.832)*111132-y)<.00001);
 }
 assert.deepEqual(c.exactComparison.candidates,[]);
 assert.deepEqual(c.footprints,{shell:{},apron:{}});
});
test('GLB uses the exact world frame with draped public apron and no private or context models',async()=>{
 const bytes=read('assets/gyeongju-post-office-exterior.glb');
 assert.equal(bytes.readUInt32LE(0),0x46546c67);assert.equal(bytes.readUInt32LE(8),bytes.length);
 assert.ok(bytes.length<720_000);
 const m=(await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.byteLength),'')).scene;
 m.updateMatrixWorld(true);
 for(const n of ['01_AerialBaseRetainsTrace','07_BatchedPublicBrickCourses','09_RedUpperSignBand','11_GraniteInfillPanels','18_PhotoDarkCanopyAndFascia','21_PhotographedInsetPaving','22_Original_Plain_Korean_Plaque','23_LowerWingBrickBond','24_LowGraniteFacing'])assert.ok(m.getObjectByName(n),n);
 const bound=new Box3().setFromObject(m,true),size=bound.getSize(new Vector3()).multiplyScalar(1e3);
 assert.ok(size.x>33&&size.x<36&&size.z>34&&size.z<38);
 m.traverse(o=>assert.ok(!/interior|security|route|preview|dispatch|delivery|loading|mechanical/i.test(o.name)&&!m.getObjectByName('Preview only localized terrain'),o.name));
 function triangles(o:Object3D|undefined,f:(t:Vector3[])=>void){
  assert.ok(o);
  o.traverse((m)=>{
   if(!(m instanceof Mesh))return;
   const pos=m.geometry.attributes.position,ind=m.geometry.index;
   for(let i=0;i<(ind?.count??pos.count);i+=3){
    const t=[0,1,2].map(j=>new Vector3().fromBufferAttribute(pos,ind?.getX(i+j)??i+j).applyMatrix4(m.matrixWorld).multiplyScalar(1000));
    f(t);
   }
  });
 }
 const verts:Vector3[]=[];
 triangles(m.getObjectByName('01_AerialBaseRetainsTrace'),(t)=>verts.push(...t));
 for(const o of d.ring){
  const [x,y]=xy(o);const H=z(x,y)-.22;
  assert.ok(verts.some(v=>Math.hypot(v.x-x,v.z+y)<.009&&Math.abs(v.y-H)<.009));
 }
 let n=0;
 triangles(m.getObjectByName('21_PhotographedInsetPaving'),(t)=>{
  n++;
  const q=t[0].clone().add(t[1]).add(t[2]).multiplyScalar(1/3);
  for(const v of [...t,q])assert.ok(Math.abs(v.y-z(v.x,-v.z)-.054)<.009,'public paving stays above the actual terrain plane');
 });
 assert.ok(n>70);
 assert.ok(m.getObjectByName('20_ThresholdAndVisibleSteps'),'only visible frontage stone stair');
});

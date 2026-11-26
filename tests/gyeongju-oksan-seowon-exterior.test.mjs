import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {Box3,Vector3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const raw=p=>readFileSync(new URL('../'+p,import.meta.url));
const file=p=>JSON.parse(raw(p));
const D=file('data/gyeongju-oksan-seowon-exterior.json'),Q=file('data/gyeongju-oksan-seowon-context.json');
const ps=file('src/gyeongju-oksan-seowon-exterior-places.json');
const [X,Y]=D.projectedCenter,T=D.rotationDegrees*Math.PI/180,C=Math.cos(T),S=Math.sin(T);
const world=([x,y])=>[X+C*x-S*y,Y+S*x+C*y],local=(x,y)=>[C*(x-X)+S*(y-Y),-S*(x-X)+C*(y-Y)];
function h(x,y){
 for(const [a,b,c] of Q.regionalGround){
  const p=b[0]-a[0],q=b[1]-a[1],r=c[0]-a[0],s=c[1]-a[1],d=p*s-q*r;
  if(Math.abs(d)<1e-9)continue;
  const u=((x-a[0])*s-(y-a[1])*r)/d,v=(p*(y-a[1])-q*(x-a[0]))/d;
  if(Math.min(u,v,1-u-v)>-1e-6)return a[2]+u*(b[2]-a[2])+v*(c[2]-a[2]);
 }
 throw Error('Point is out of source ground bounds');
}
test('distinct published footprints, site and geographic views',()=>{
 assert.equal(D.address,'경주시 안강읍 옥산서원길 216-27');
 assert.deepEqual(ps.map(p=>p.id),['oksan-gate','oksan-mubyeonru']);
 const M=D.buildings.pavilion,G=D.buildings.gate;
 assert.deepEqual([G.way,G.version,G.ring.length,M.way,M.version,M.ring.length],[791068676,1,6,791068675,1,4]);
 assert.deepEqual([G.bays,M.baysMain,M.leanToSides],[3,5,2]);
 const xf=111320*Math.cos(35.832*Math.PI/180);
 for(const b of [G,M]){
  for(const [[x,y],[lat,lon]] of b.ring.map(world).map((w,i)=>[w,b.wgs84[i]])){
   assert.ok(Math.abs((lon-129.211)*xf-x)<.00001&&Math.abs((lat-35.832)*111132-y)<.00001);
  }
 }
 assert.deepEqual(Q.footprints,{gate:{},pavilion:{},gateRoof:{},pavilionRoof:{}});
 assert.deepEqual(Q.exactComparison.candidates,[]);
 assert.equal(Q.exactComparison.regionalDeploymentGitBlob,'936fec0a7e2bb40502693912f4f647e30812f7dd');
 assert.ok(Math.abs(h(...ps[0].xy)+2.42-2*ps[0].elevation)<.00001);
 assert.ok(Math.abs(h(...ps[1].xy)+3.82-2*ps[1].elevation)<.00001);
 assert.ok(Math.abs(h(...ps[1].xy)-h(...ps[0].xy)-2.521015)<.00001);
});
test('compact GPU asset holds both grade-fit footprints with three insignia and side roof extensions',async()=>{
 const bytes=raw('assets/gyeongju-oksan-seowon-exterior.glb');
 assert.equal(bytes.readUInt32LE(0),0x46546c67);
 assert.equal(bytes.readUInt32LE(8),bytes.length);
 assert.ok(bytes.length<730_000);
 const doc=JSON.parse(bytes.toString('utf8',20,20+bytes.readUInt32LE(12)));
 assert.equal(doc.meshes.length,1);assert.ok(doc.meshes[0].primitives.length<=33);
 assert.ok(doc.extensionsRequired.includes('EXT_meshopt_compression'));assert.ok(!doc.images?.length&&!doc.cameras?.length);
 const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.byteLength),'');
 scene.updateMatrixWorld(true);
 const span=new Box3().setFromObject(scene,true).getSize(new Vector3()).multiplyScalar(1000);
 assert.ok(span.x>19&&span.x<23&&span.z>18&&span.z<26&&span.y>9&&span.y<14,JSON.stringify(span.toArray()));
 const footing=[],roof=[],emblems=[0,0,0],arches=[0,0];
 const [gx,gy]=D.buildings.gate.center,[px,py]=D.buildings.pavilion.center;
 scene.traverse(o=>{
  if(!o.isMesh)return;
  const p=o.geometry.attributes.position;
  for(let i=0;i<p.count;i++){
   const v=new Vector3().fromBufferAttribute(p,i).applyMatrix4(o.matrixWorld).multiplyScalar(1000);
   const [x,y]=local(v.x,-v.z);
   if(o.material.name==='stone-joint')footing.push(v);
   if(o.material.name==='taegeuk-cream'){
    assert.ok(y<gy&&y>gy-2);
    emblems[x<gx-1.17?0:x>gx+1.17?2:1]++;
   }
   if(o.material.name==='tile-base'&&Math.abs(x-px)>8.5&&Math.abs(y-py)<3.65){
    arches[+(x>px)]++;
   }
  }
 });
 for(const b of Object.values(D.buildings))for(const [x,y] of b.ring.map(world)){
  const Z=h(x,y)-.18;
  assert.ok(footing.some(v=>Math.hypot(v.x-x,v.z+y)<.008&&Math.abs(v.y-Z)<.008));
 }
 assert.ok(arches.every(n=>n>40),'two distinct externally documented lean-to roof structures');
 assert.ok(emblems.every(n=>n>20),'visible three separate door insignia');
});

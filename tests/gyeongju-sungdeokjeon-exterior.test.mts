import {parseFixture} from './fixture-json.mts';
import {glbFixture} from './glb-fixture.mts';
import {Mesh} from 'three';
import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {Box3,Vector3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const raw=(p:string)=>readFileSync(new URL('../'+p,import.meta.url));
const file=<T,>(p:string)=>parseFixture<T>(raw(p).toString('utf8'));
const D=file<typeof import('../data/gyeongju-sungdeokjeon-exterior.json')>('data/gyeongju-sungdeokjeon-exterior.json'), Q=file<typeof import('../data/gyeongju-sungdeokjeon-context.json')>('data/gyeongju-sungdeokjeon-context.json');
const [place]=file<typeof import('../src/gyeongju-sungdeokjeon-exterior-place.json')>('src/gyeongju-sungdeokjeon-exterior-place.json');
const [X,Y]=D.projectedCenter,T=D.rotationDegrees*Math.PI/180,C=Math.cos(T),S=Math.sin(T);
const world=([x,y]:number[])=>[X+C*x-S*y,Y+S*x+C*y];
const local=(x: number,y: number)=>[C*(x-X)+S*(y-Y),-S*(x-X)+C*(y-Y)];
function grade(x: number,y: number){
 for(const [a,b,c] of Q.regionalGround){
  const p=b[0]-a[0],q=b[1]-a[1],r=c[0]-a[0],s=c[1]-a[1],d=p*s-q*r;
  if(Math.abs(d)<1e-9)continue;
  const u=((x-a[0])*s-(y-a[1])*r)/d,v=(p*(y-a[1])-q*(x-a[0]))/d;
  if(Math.min(u,v,1-u-v)>-1e-6)return a[2]+u*(b[2]-a[2])+v*(c[2]-a[2]);
 }
 throw Error('Point lies outside the sampled terrain');
}
test('named complex pin not confused with main timber hall or adjacent built heritage',()=>{
 assert.equal(D.address,'경주시 탑동 77');
 assert.deepEqual([D.osmWay,D.osmWayVersion,D.nearbyGateWayExcluded,D.complexNameOSMNode],[1430297522,1,1430297524,4393043890]);
 assert.equal(D.pinIsNotHallFootprint,true);assert.equal(place.id,'sungdeokjeon');
 assert.deepEqual([D.frontBays,D.sideBays],[3,2]);
 for(const [[x,y],[lat,lon]] of D.ring.map(world).map((w,i)=>[w,D.wgs84Footprint[i]])){
  const xf=111320*Math.cos(35.832*Math.PI/180);
  assert.ok(Math.abs((lon-129.211)*xf-x)<.00001&&Math.abs((lat-35.832)*111132-y)<.00001);
 }
 assert.equal(Q.exactComparison.regionalDeploymentGitBlob,'936fec0a7e2bb40502693912f4f647e30812f7dd');
 assert.equal(Q.regionalGround.length,2);
 assert.deepEqual(Q.footprints,{shell:{},envelope:{}});
 assert.ok(Q.nearest['oreung-exterior instanced']>37.7);
 assert.deepEqual(Q.exactComparison.candidates,[]);
 assert.ok(Math.abs(grade(X,Y)+3.1-2*place.elevation)<1e-6);
});
test('compact world mesh sits on the OSM footprint and retains three closed doors and both upright roof slopes',async()=>{
 const bytes=raw('assets/gyeongju-sungdeokjeon-exterior.glb');
 assert.equal(bytes.readUInt32LE(0),0x46546c67);
 assert.equal(bytes.readUInt32LE(8),bytes.length);
 assert.ok(bytes.length<790_000);
 const doc=glbFixture(bytes);
 assert.equal(doc.meshes.length,1);assert.ok(doc.meshes[0].primitives.length<=27);
 assert.ok(doc.extensionsRequired?.includes('EXT_meshopt_compression'));assert.ok(!doc.images?.length&&!doc.cameras?.length);
 const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.byteLength),'');
 scene.updateMatrixWorld(true);
 const z=grade(X,Y),span=new Box3().setFromObject(scene,true).getSize(new Vector3()).multiplyScalar(1000);
 assert.ok(span.x>8&&span.x<11&&span.z>12.1&&span.z<15&&span.y>7.0&&span.y<7.8,JSON.stringify(span.toArray()));
 const base: Vector3[]=[],roofSides=[0,0],doors=[0,0,0];
 scene.traverse(o=>{
  if(!(o instanceof Mesh))return;
  const p=o.geometry.attributes.position, n=o.geometry.attributes.normal;
  for(let i=0;i<p.count;i++){
   const v=new Vector3().fromBufferAttribute(p,i).applyMatrix4(o.matrixWorld).multiplyScalar(1000);
   const [x,y]=local(v.x,-v.z);
   if(o.material.name==='granite-grey')base.push(v);
   if(o.material.name==='green-door'&&y<-2.86){
    doors[x<-1.45?0:x>1.45?2:1]++;
   }
   if(o.material.name==='tile-base'&&Math.abs(y)>1.0&&Math.abs(y)<3.7&&v.y-z>4){
    const u=new Vector3().fromBufferAttribute(n,i).transformDirection(o.matrixWorld);
    assert.ok(u.y>.5,'roof winding needs visible upward normals');
    roofSides[+(y>0)]++;
   }
  }
 });
 for(const [x,y] of D.ring.map(world)){
  assert.ok(base.some(v=>Math.hypot(v.x-x,v.z+y)<.005&&Math.abs(v.y-grade(x,y)+.19)<.005));
 }
 assert.ok(roofSides.every(n=>n>80));assert.ok(doors.every(n=>n>8));
});

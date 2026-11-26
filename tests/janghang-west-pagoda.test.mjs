import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {Box3,Vector3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const raw=p=>readFileSync(new URL('../'+p,import.meta.url));
const file=p=>JSON.parse(raw(p));
const D=file('data/janghang-west-pagoda.json'),Q=file('data/janghang-west-context.json');
const [place]=file('src/janghang-west-pagoda-place.json');
const [X,Y]=D.projectedCenter,T=D.orientationDegrees*Math.PI/180,C=Math.cos(T),S=Math.sin(T);
const world=([x,y])=>[X+C*x-S*y,Y+S*x+C*y],local=(x,y)=>[C*(x-X)+S*(y-Y),-S*(x-X)+C*(y-Y)];
function h(x,y){
 for(const [a,b,c] of Q.regionalGround){
  const p=b[0]-a[0],q=b[1]-a[1],r=c[0]-a[0],s=c[1]-a[1],d=p*s-q*r;
  if(Math.abs(d)<1e-9)continue;
  const u=((x-a[0])*s-(y-a[1])*r)/d,v=(p*(y-a[1])-q*(x-a[0]))/d;
  if(Math.min(u,v,1-u-v)>-1e-6)return a[2]+u*(b[2]-a[2])+v*(c[2]-a[2]);
 }
 throw Error('Point outside identified regional world triangle');
}
test('actual southwest plinth position rather than the nearby approximate map label',()=>{
 assert.equal(D.address,'경주시 문무대왕면 장항리 1083');
 assert.deepEqual([D.osmContextNode,D.osmVersion,D.storeys,D.underRoofStepsPerStorey],[10689844429,1,5,5]);
 assert.equal(place.id,'janghang-west-pagoda');
 const xf=111320*Math.cos(35.832*Math.PI/180);
 const [lat,lon]=D.latitudeLongitude,[a,b]=D.osmPointLatitudeLongitude;
 const N=2**D.coordinateEvidence.z*256,[tx,ty]=D.coordinateEvidence.tile,[px,py]=D.coordinateEvidence.visiblePlinthCenterPixel;
 const imageLon=360*(tx*256+px)/N-180,imageLat=Math.atan(Math.sinh(Math.PI*(1-2*(ty*256+py)/N)))*180/Math.PI;
 assert.ok(Math.abs(lat-imageLat)<1e-10&&Math.abs(lon-imageLon)<1e-10);
 assert.ok(Math.abs((lon-129.211)*xf-X)<.00001&&Math.abs((lat-35.832)*111132-Y)<.00001);
 assert.ok(Math.abs(Math.hypot((b-lon)*xf,(a-lat)*111132)-D.coordinateEvidence.offsetFromNamedOSMPointMetres)<.00001);
 assert.ok(D.coordinateEvidence.offsetFromNamedOSMPointMetres>25&&D.coordinateEvidence.offsetFromNamedOSMPointMetres<30);
 assert.deepEqual(Q.footprints,{plinth:{}});
 assert.deepEqual(Q.exactComparison.candidates,[]);
 assert.equal(Q.exactComparison.regionalDeploymentGitBlob,'936fec0a7e2bb40502693912f4f647e30812f7dd');
 assert.ok(Math.abs(h(...place.xy)+4.81-2*place.elevation)<.00001);
});
test('world-scale Meshopt monument with proper ground contact, 5 roof profiles and only an extant finial base',async()=>{
 const bytes=raw('assets/janghang-west-pagoda.glb');
 assert.equal(bytes.readUInt32LE(0),0x46546c67);
 assert.equal(bytes.readUInt32LE(8),bytes.length);
 assert.ok(bytes.length<750_000);
 const doc=JSON.parse(bytes.toString('utf8',20,20+bytes.readUInt32LE(12)));
 assert.equal(doc.meshes.length,1);assert.ok(doc.meshes[0].primitives.length<=12);
 assert.ok(doc.extensionsRequired.includes('EXT_meshopt_compression'));assert.ok(!doc.images?.length&&!doc.cameras?.length);
 const stone=doc.materials.find(m=>m.name==='granite');
 assert.ok(stone.pbrMetallicRoughness.baseColorFactor[0]>.40&&stone.pbrMetallicRoughness.baseColorFactor[0]<.49,'stone palette must survive glTF export instead of becoming plain white');
 const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.byteLength),'');
 scene.updateMatrixWorld(true);
 const box=new Box3().setFromObject(scene,true);
 const top=Math.max(...D.ring.map(p=>h(...world(p))))+.039+D.targetVisibleHeightMetres;
 assert.ok(Math.abs(1000*box.max.y-top)<.006);
 const footing=[],relief=[0,0,0,0],roof=[0,0,0,0,0],radii=[1.846,1.558,1.344,1.139,.985];
 const ends=[4.250,5.485,6.479,7.368,8.150],heightAt=Math.max(...D.ring.map(p=>h(...world(p))))+.039;
 scene.traverse(o=>{
  if(!o.isMesh)return;
  const p=o.geometry.attributes.position;
  for(let i=0;i<p.count;i++){
   const v=new Vector3().fromBufferAttribute(p,i).applyMatrix4(o.matrixWorld).multiplyScalar(1000);
   const [x,y]=local(v.x,-v.z);
   if(o.material.name==='granite-shadow')footing.push(v);
   if(o.material.name==='relief-highlight'){
    const a=Math.abs(y)>Math.abs(x)?(y>0?0:2):(x>0?3:1);relief[a]++;
   }
   if(o.material.name==='edge-mid'){
    for(let k=0;k<5;k++)if(Math.abs(v.y-heightAt-ends[k]-.35)<.22&&Math.abs(Math.max(Math.abs(x),Math.abs(y))-radii[k])<.085)roof[k]++;
   }
  }
 });
 for(const [x,y] of D.ring.map(world)){
  const Z=h(x,y)-.17;
  assert.ok(footing.some(v=>Math.hypot(v.x-x,v.z+y)<.008&&Math.abs(v.y-Z)<.008));
 }
 assert.ok(relief.every(n=>n>500),'four sides carry actual separate relief meshes');
 assert.ok(roof.every(n=>n>24),'each distinct eave outer radius survived packing');
});

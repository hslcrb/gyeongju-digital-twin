import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {Vector3,Raycaster} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const raw=p=>readFileSync(new URL('../'+p,import.meta.url)),get=p=>JSON.parse(raw(p));
const D=get('data/sannae-office.json'),Q=get('data/sannae-context.json'),[P]=get('src/sannae-office-place.json');
const [X,Y]=D.projectedCenter,T=D.orientationDegrees*Math.PI/180,C=Math.cos(T),S=Math.sin(T);
const world=([u,v])=>[X+C*u-S*v,Y+S*u+C*v];
const local=([x,y])=>[C*(x-X)+S*(y-Y),-S*(x-X)+C*(y-Y)];
function h(x,y){
 for(const [a,b,c] of Q.regionalGround){
  const p=b[0]-a[0],q=b[1]-a[1],r=c[0]-a[0],s=c[1]-a[1],d=p*s-q*r;
  if(Math.abs(d)<1e-9)continue;
  const u=((x-a[0])*s-(y-a[1])*r)/d,v=(p*(y-a[1])-q*(x-a[0]))/d;
  if(Math.min(u,v,1-u-v)>-1e-6)return a[2]+u*(b[2]-a[2])+v*(c[2]-a[2]);
 }
 throw Error('Point not covered by exact regional terrain');
}
const footprint=D.footprint.map(world),base=Math.max(...footprint.map(p=>h(...p)))+.070;
test('present location from City coordinates and imagery, not the old OSM way',()=>{
 assert.equal(D.address,'경주시 산내면 문복로 1822');assert.equal(D.parcel,'의곡리 182-5');
 assert.deepEqual(D.officialMapPin,[35.755787,129.044070]);assert.equal(D.supersededOsmWay.id,175377159);
 const [i,j]=D.imagery.tile,N=2**D.imagery.z*256;
 const q=D.imagery.roofOutlinePixels.map(([x,y])=>[Math.atan(Math.sinh(Math.PI*(1-2*(j*256+y)/N)))*180/Math.PI,360*(i*256+x)/N-180]);
 const coords=q[0].map((_,k)=>q.reduce((s,p)=>s+p[k],0)/q.length);
 for(let i=0;i<2;i++)assert.ok(Math.abs(coords[i]-D.latitudeLongitude[i])<1e-10);
 assert.deepEqual(Q.footprints,{office:{}});assert.deepEqual(Q.exactComparison.candidates,[]);
 assert.equal(Q.exactComparison.regionalDeploymentGitBlob,'936fec0a7e2bb40502693912f4f647e30812f7dd');
 assert.ok(Q.nearest['yongjang-pagoda']>16_000);
 assert.deepEqual(P.xy,D.projectedCenter);assert.ok(Math.abs(P.elevation*2-4.0-base)<.001);
});
test('one compressed two-level shell: four DSM seams, preserved repeated windows, opaque public facade',async()=>{
 const bytes=raw('assets/sannae-office.glb');
 assert.equal(bytes.readUInt32LE(0),0x46546c67);assert.ok(bytes.length<550000);
 const doc=JSON.parse(bytes.toString('utf8',20,20+bytes.readUInt32LE(12)));
 assert.ok(doc.extensionsRequired.includes('EXT_meshopt_compression'));
 assert.equal(doc.meshes.length,1);assert.ok(doc.meshes[0].primitives.length<=22);
 assert.ok(!doc.images?.length&&!doc.cameras?.length);
 const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.byteLength),'');
 scene.updateMatrixWorld(true);
 const samples=[];
 scene.traverse(o=>{if(o.isMesh)for(let i=0;i<o.geometry.attributes.position.count;i++){
  const a=new Vector3().fromBufferAttribute(o.geometry.attributes.position,i).applyMatrix4(o.matrixWorld).multiplyScalar(1000);
  samples.push([a.x,-a.z,a.y,o.material.name]);
 }});
 assert.ok(Math.max(...samples.map(p=>p[2]))-base>10.30&&Math.max(...samples.map(p=>p[2]))-base<10.50);
 for(const [X,Y] of footprint){
  assert.ok(samples.some(p=>p[3]==='base-dark'&&Math.hypot(p[0]-X,p[1]-Y)<.017&&Math.abs(p[2]-(h(X,Y)-.092))<.016));
 }
 assert.ok(samples.every(p=>Math.abs(local(p)[0])<D.roofHalfWidth+.25&&Math.abs(local(p)[1])<D.roofHalfDepth+.25));
 const yFront=D.footprint[0][1];
 for(const [u,z,m] of [[5.44,1.51,'glass'],[-14.03,5.2,'glass'],[10.04,5.4,'glass'],[5.2,6.19,'glass'],[-.24,3.21,'stone']]){
  const A=world([u,yFront-3]),B=world([u,0]),Y=(base+z)*.001;
  const a=new Vector3(A[0]*.001,Y,-A[1]*.001),b=new Vector3(B[0]*.001,Y,-B[1]*.001);
  const ray=new Raycaster(a,b.sub(a).normalize(),0,.004);
  const actual=ray.intersectObject(scene,true)[0]?.object.material;
  assert.ok(actual?.name.startsWith(m)||m==='glass'&&actual?.name.startsWith('blind'),`expected ${m} in opaque frontage, got ${actual?.name}`);
  assert.equal(actual.transparent,false);assert.equal(actual.opacity,1);
 }
});

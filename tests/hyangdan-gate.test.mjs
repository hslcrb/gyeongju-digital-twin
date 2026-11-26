import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {Vector3,Raycaster} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const raw=p=>readFileSync(new URL('../'+p,import.meta.url)),get=p=>JSON.parse(raw(p));
const D=get('data/hyangdan-gate.json'),Q=get('data/hyangdan-context.json'),[P]=get('src/hyangdan-gate-place.json');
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
const footprint=D.footprint.map(world),base=Math.max(...footprint.map(p=>h(...p)))+.125;
test('aerial-mapped raised bay only, wholly separate from actual Gwangajeong overlay',()=>{
 assert.deepEqual([D.osmReference,D.osmContextRelation],[787561507,10954658]);
 const [x,y]=D.referenceImage.approximateGateRoofCenterPixel,N=2**D.referenceImage.z*256,[i,j]=D.referenceImage.tile;
 const lon=360*(i*256+x)/N-180,lat=Math.atan(Math.sinh(Math.PI*(1-2*(j*256+y)/N)))*180/Math.PI;
 assert.ok(Math.abs(lat-D.latitudeLongitude[0])<1e-10&&Math.abs(lon-D.latitudeLongitude[1])<1e-10);
 assert.deepEqual(Q.footprints,{gate:{}});assert.deepEqual(Q.exactComparison.candidates,[]);
 assert.equal(Q.exactComparison.regionalDeploymentGitBlob,'936fec0a7e2bb40502693912f4f647e30812f7dd');
 assert.ok(Q.nearest['yangdong-gwangajeong']>44);
 assert.deepEqual(P.xy,D.projectedCenter);assert.ok(Math.abs(P.elevation*2-1.91-base)<.001);
});
test('downloaded binary world-space sealed exterior, small footing and an actual tiled roof',async()=>{
 const bytes=raw('assets/hyangdan-gate.glb');
 assert.equal(bytes.readUInt32LE(0),0x46546c67);assert.ok(bytes.length<240000);
 const doc=JSON.parse(bytes.toString('utf8',20,20+bytes.readUInt32LE(12)));
 assert.ok(doc.extensionsRequired.includes('EXT_meshopt_compression'));
 assert.equal(doc.meshes.length,1);assert.ok(doc.meshes[0].primitives.length<=18);
 assert.ok(!doc.images?.length&&!doc.cameras?.length);
 const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.byteLength),'');
 scene.updateMatrixWorld(true);
 const samples=[];
 scene.traverse(o=>{if(o.isMesh)for(let i=0;i<o.geometry.attributes.position.count;i++){
  const a=new Vector3().fromBufferAttribute(o.geometry.attributes.position,i).applyMatrix4(o.matrixWorld).multiplyScalar(1000);
  samples.push([a.x,-a.z,a.y,o.material.name]);
 }});
 assert.ok(Math.max(...samples.map(p=>p[2]))-base>4.15&&Math.max(...samples.map(p=>p[2]))-base<4.28);
 for(const [X,Y] of footprint){
  assert.ok(samples.some(p=>p[3]==='stone-joint'&&Math.hypot(p[0]-X,p[1]-Y)<.012&&Math.abs(p[2]-(h(X,Y)-.055))<.012));
 }
 assert.ok(Math.max(...samples.map(p=>Math.hypot(p[0]-X,p[1]-Y)))<3.0);
 const tilepoints=samples.filter(p=>p[3]==='tile-tip').map(([x,y])=>local([x,y]));
 assert.ok(tilepoints.filter(p=>p[1]<-1.9).length>225&&tilepoints.filter(p=>p[1]>1.9).length>225);
 for(const u of [-.6,0,.6]){
  const A=world([u,-4]),B=world([u,0]),z=(base+1.48)*.001;
  const a=new Vector3(A[0]*.001,z,-A[1]*.001),b=new Vector3(B[0]*.001,z,-B[1]*.001);
  const ray=new Raycaster(a,b.sub(a).normalize(),0,.004);
  const hit=ray.intersectObject(scene,true)[0];
  assert.ok(/^door-|^wood-/.test(hit?.object.material.name??''),'opaque leaf has no through-opening');
 }
});

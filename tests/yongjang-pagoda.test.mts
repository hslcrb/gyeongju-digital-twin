import {parseFixture} from './fixture-json.mts';
import {glbFixture} from './glb-fixture.mts';
import {Mesh} from 'three';
import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {Vector3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const raw=(p:string)=>readFileSync(new URL('../'+p,import.meta.url)),get=<T,>(p:string)=>parseFixture<T>(raw(p).toString('utf8'));
const D=get<typeof import('../data/yongjang-pagoda.json')>('data/yongjang-pagoda.json'),Q=get<typeof import('../data/yongjang-context.json')>('data/yongjang-context.json'),[P]=get<typeof import('../src/yongjang-pagoda-place.json')>('src/yongjang-pagoda-place.json');
const [X,Y]=D.projectedCenter,T=D.orientationDegrees*Math.PI/180,C=Math.cos(T),S=Math.sin(T);
const world=([u,v]:number[])=>[X+C*u-S*v,Y+S*u+C*v] as const;
const local=([x,y]:readonly number[])=>[C*(x-X)+S*(y-Y),-S*(x-X)+C*(y-Y)];
function h(x: number,y:number){
 for(const [a,b,c] of Q.regionalGround){
  const p=b[0]-a[0],q=b[1]-a[1],r=c[0]-a[0],s=c[1]-a[1],d=p*s-q*r;
  if(Math.abs(d)<1e-9)continue;
  const u=((x-a[0])*s-(y-a[1])*r)/d,v=(p*(y-a[1])-q*(x-a[0]))/d;
  if(Math.min(u,v,1-u-v)>-1e-6)return a[2]+u*(b[2]-a[2])+v*(c[2]-a[2]);
 }
 throw Error('Point not covered by actual regional terrain');
}
const r=D.basePanelWidth/2,base=Math.max(...[[-r,-r],[r,-r],[r,r],[-r,r]].map(p=>h(...world(p))))+.54;
test('named monument pin only, exact decoded DSM, existing Namsan attractions physically separate',()=>{
 assert.equal(D.osmNode,6478262287);
 assert.deepEqual([D.visibleHeight,D.baseShim,D.stepCount,D.storyCount],[4.42,.06,4,3]);
 const [x,y]=D.imagery.namedNodePixel,N=2**18*256,[i,j]=D.imagery.tile;
 const lon=360*(i*256+x)/N-180,lat=Math.atan(Math.sinh(Math.PI*(1-2*(j*256+y)/N)))*180/Math.PI;
 assert.ok(Math.abs(lat-D.latitudeLongitude[0])<1e-10&&Math.abs(lon-D.latitudeLongitude[1])<1e-10);
 assert.deepEqual(Q.footprints,{rock:{}});assert.deepEqual(Q.exactComparison.candidates,[]);
 assert.equal(Q.exactComparison.regionalDeploymentGitBlob,'936fec0a7e2bb40502693912f4f647e30812f7dd');
 assert.ok(Q.nearest['samneung-exterior']>2100&&Q.nearest['tongiljeon-exterior']>2300&&Q.nearest.bulguksa>9700);
 assert.deepEqual(P.xy,D.projectedCenter);assert.ok(Math.abs(P.elevation*2-2.21-base)<.001);
});
test('world-space Meshopt: compact irregular DSM contact, three fully present eaves, no extension above 4.42m',async()=>{
 const bytes=raw('assets/yongjang-pagoda.glb');
 assert.equal(bytes.readUInt32LE(0),0x46546c67);assert.ok(bytes.length<190000);
 const doc=glbFixture(bytes);
 assert.ok(doc.extensionsRequired?.includes('EXT_meshopt_compression'));
 assert.equal(doc.meshes.length,1);assert.ok(doc.meshes[0].primitives.length<=12);
 assert.ok(!doc.images?.length&&!doc.cameras?.length);
 const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.byteLength),'');
 scene.updateMatrixWorld(true);
 const samples:[number,number,number,string][]=[];
 scene.traverse(o=>{if((o instanceof Mesh))for(let i=0;i<o.geometry.attributes.position.count;i++){
  const a=new Vector3().fromBufferAttribute(o.geometry.attributes.position,i).applyMatrix4(o.matrixWorld).multiplyScalar(1000);
  samples.push([a.x,-a.z,a.y,o.material.name]);
 }});
 const largest=Math.max(...samples.map(p=>p[2]));
 assert.ok(Math.abs(largest-base-D.visibleHeight)<.007);
 for(const [X,Y] of D.rockRing.map(world)){
  const z=h(X,Y)-.06;
  assert.ok(samples.some(p=>p[3].startsWith('rock-')&&Math.hypot(p[0]-X,p[1]-Y)<.012&&Math.abs(p[2]-z)<.012));
 }
 assert.ok(Math.max(...samples.map(p=>Math.hypot(p[0]-X,p[1]-Y)))<4.8);
 const uu=samples.filter(p=>p[3]==='rock-quartz'&&Math.abs(p[2]-base-.06)<.004&&Math.max(...local([p[0],p[1]]).map(Math.abs))<1.36);
 assert.ok(uu.length>8,'actual 6 cm raised sole under tower');
 for(const [radius,z] of [[1.126,3.038],[.923,3.72],[.714,4.262]]){
  const edge=samples.filter(p=>p[3].startsWith('edge-')&&Math.abs(Math.max(...local([p[0],p[1]]).map(Math.abs))-radius)<.025&&Math.abs(p[2]-base-z)<.12);
  assert.ok(edge.length>30,`roof radius ${radius} survives packing`);
 }
});

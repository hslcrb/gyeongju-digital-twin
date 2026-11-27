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
const data=file<typeof import('../data/gyeongju-jungdo-tower-exterior.json')>('data/gyeongju-jungdo-tower-exterior.json');
const context=file<typeof import('../data/gyeongju-jungdo-tower-context.json')>('data/gyeongju-jungdo-tower-context.json');
const [place]=file<typeof import('../src/gyeongju-jungdo-tower-exterior-place.json')>('src/gyeongju-jungdo-tower-exterior-place.json');
const [X,Y]=data.projectedCenter, T=data.rotationDegrees*Math.PI/180, C=Math.cos(T), S=Math.sin(T);
const world=([x,y]:number[])=>[X+x*C-y*S,Y+x*S+y*C];
const local=(a:number,b:number)=>[C*(a-X)+S*(b-Y),-S*(a-X)+C*(b-Y)];
function height(x:number,y:number){
 for(const [a,b,c] of context.ground){
  const p=b[0]-a[0],q=b[1]-a[1],r=c[0]-a[0],s=c[1]-a[1],D=p*s-q*r;
  if(Math.abs(D)<1e-9)continue;
  const u=((x-a[0])*s-(y-a[1])*r)/D,v=(p*(y-a[1])-q*(x-a[0]))/D;
  if(Math.min(u,v,1-u-v)>-1e-6)return a[2]+u*(b[2]-a[2])+v*(c[2]-a[2]);
 }
 throw Error('Point lies outside the two exact sampled world triangles');
}
test('OSM named present tower, aligned quadrilateral and separately georeferenced neighbors',()=>{
 assert.equal(data.address,'경주시 엑스포로 40');
 assert.deepEqual([data.osmWay,data.osmWayVersion,data.namedNode,data.ring.length],[566064600,3,12905895387,4]);
 assert.deepEqual(data.otherSitesExcluded,[566064596,566064609]);
 assert.equal(place.id,'jungdo-tower');
 const Xfac=111320*Math.cos(35.832*Math.PI/180);
 for(let i=0;i<data.ring.length;i++){
  const [lat,lon]=data.wgs84Footprint[i],[x,y]=world(data.ring[i]);
  assert.ok(Math.abs(x-(lon-129.211)*Xfac)<1e-5);
  assert.ok(Math.abs(y-(lat-35.832)*111132)<1e-5);
 }
 assert.equal(context.ground.length,2);
 assert.equal(context.source['gyeongju.glb'],'b2e79981c04bf62e4ec4c8206dc733eb985987b83d953fd7ea3ad4bec4c8b880');
 assert.deepEqual(context.regionalPossible,[]);
 for(const [key,val] of [['gyeongju-tower-city.glb',458],['gyeongju-hico-exterior.glb',210],['gyeongju-world-park-layout.json',440],['hwangnyong-ruins-exterior.glb',5100]] as const)assert.ok(context.boxes[key].separationMetres>val,key);
 assert.ok(Math.abs(height(X,Y)+41.5-2*place.elevation)<1e-5);
});
test('one batched world-space Meshopt asset keeps nine eave profiles, stone contacts and separate materials',async()=>{
 const bytes=raw('assets/gyeongju-jungdo-tower-exterior.glb');
 assert.equal(bytes.readUInt32LE(0),0x46546c67);assert.equal(bytes.readUInt32LE(8),bytes.length);
 assert.ok(bytes.length<3_600_000);
 const info=glbFixture(bytes);
 assert.ok(info.extensionsRequired?.includes('EXT_meshopt_compression'));
 assert.equal(info.meshes.length,1);
 assert.ok(info.meshes[0].primitives.length<=26);
 assert.ok(!info.images?.length);
 assert.ok(!info.cameras?.length&&!info.animations?.length);
 const materials=info.materials.map(m=>m.name);
 for(const m of ['roof-slate','tile-edge','stone-dark','gold-metal','gold-mid','timber-deep'])assert.ok(materials.includes(m),m);
 const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.byteLength),'');
 scene.updateMatrixWorld(true);
 const box=new Box3().setFromObject(scene,true),extent=box.getSize(new Vector3()).multiplyScalar(1000),datum=height(X,Y);
 assert.ok(extent.x>39&&extent.x<47&&extent.z>39&&extent.z<47);
 assert.ok(Math.abs(box.max.y*1000-datum-85)<.009,'main finial altitude');
 const footing:Vector3[]=[],eaves=Array(9).fill(0),edges=[10.35,18.62,25.96,33.2,39.98,46.31,52.42,58.08,63.73],R=[15.30,13.78,12.82,12.08,11.41,10.84,10.36,9.91,9.35];
 scene.traverse(o=>{
  if(!(o instanceof Mesh))return;
  const p=o.geometry.attributes.position;
  for(let j=0;j<p.count;j++){
   const v=new Vector3().fromBufferAttribute(p,j).applyMatrix4(o.matrixWorld).multiplyScalar(1000);
   const n=o.material.name;
   if(n==='stone-dark')footing.push(v);
   if(n==='roof-slate'){
    const [a,b]=local(v.x,-v.z);
    for(let i=0;i<9;i++)if(Math.abs(v.y-datum-edges[i])<.07&&Math.abs(Math.max(Math.abs(a),Math.abs(b))-R[i])<.24)eaves[i]++;
   }
  }
 });
 for(const [x,y] of data.ring.map(world)){
  const z=height(x,y)-.25;
  assert.ok(footing.some(v=>Math.hypot(v.x-x,v.z+y)<.006&&Math.abs(v.y-z)<.006),'OSM stone contact');
 }
 assert.deepEqual(eaves.map(n=>n>20),Array(9).fill(true),'each story roof retained after exact material merge');
});

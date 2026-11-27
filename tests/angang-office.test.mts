import {parseFixture} from './fixture-json.mts';
import {glbFixture} from './glb-fixture.mts';
import {Mesh} from 'three';
import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {Vector3,Raycaster} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const raw=(p:string)=>readFileSync(new URL('../'+p,import.meta.url)),get=<T,>(p:string)=>parseFixture<T>(raw(p).toString('utf8'));
const D=get<typeof import('../data/angang-office.json')>('data/angang-office.json'),Q=get<typeof import('../data/angang-context.json')>('data/angang-context.json'),[P]=get<typeof import('../src/angang-office-place.json')>('src/angang-office-place.json');
const [X,Y]=D.projectedCenter,foot=D.footprint.map(([x,y])=>[X+x,Y+y]);
function h(x:number,y:number){
 for(const [a,b,c] of Q.regionalGround){
  const p=b[0]-a[0],q=b[1]-a[1],r=c[0]-a[0],s=c[1]-a[1],d=p*s-q*r;
  if(Math.abs(d)<1e-9)continue;
  const u=((x-a[0])*s-(y-a[1])*r)/d,v=(p*(y-a[1])-q*(x-a[0]))/d;
  if(Math.min(u,v,1-u-v)>-1e-6)return a[2]+u*(b[2]-a[2])+v*(c[2]-a[2]);
 }
 throw Error('Point not covered by exact regional terrain');
}
const base=Math.max(...foot.map(([x,y])=>h(x,y)))+.209;
test('exact OSM main-building outline and distinct Angang coordinates',()=>{
 assert.equal(D.address,'경주시 안강읍 비화원로 47');assert.equal(D.osmWay,1354179559);assert.equal(D.osmNodes.length,10);
 assert.deepEqual(D.officialMapPin,[35.990226,129.227088]);
 const f=111320*Math.cos(35.832*Math.PI/180);
 D.osmRingLatLon.forEach(([lat,lon],i)=>{
  assert.ok(Math.abs((lon-129.211)*f-foot[i][0])<1e-9);
  assert.ok(Math.abs((lat-35.832)*111132-foot[i][1])<1e-9);
 });
 assert.deepEqual(Q.footprints,{office:{}});assert.deepEqual(Q.exactComparison.candidates,[]);
 assert.equal(Q.exactComparison.regionalDeploymentGitBlob,'936fec0a7e2bb40502693912f4f647e30812f7dd');
 assert.ok(Q.nearest['yangdong-gwangajeong']>2387&&Q.nearest['gyeongju-oksan-seowon-exterior']>6203);
 assert.ok(Math.abs(P.elevation*2-6.8-base)<.001);
});
test('Meshopt roof matches ten corners, opaque concave shell and physical central reveal',async()=>{
 const bytes=raw('assets/angang-office.glb');
 assert.equal(bytes.readUInt32LE(0),0x46546c67);assert.ok(bytes.length<370000);
 const doc=glbFixture(bytes);
 assert.ok(doc.extensionsRequired?.includes('EXT_meshopt_compression'));
 assert.equal(doc.meshes.length,1);assert.ok(doc.meshes[0].primitives.length<=18);
 assert.ok(!doc.images?.length&&!doc.cameras?.length);
 const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.byteLength),'');
 scene.updateMatrixWorld(true);
 const samples:[number,number,number,string][]=[];
 scene.traverse(o=>{if((o instanceof Mesh))for(let i=0;i<o.geometry.attributes.position.count;i++){
  const a=new Vector3().fromBufferAttribute(o.geometry.attributes.position,i).applyMatrix4(o.matrixWorld).multiplyScalar(1000);
  samples.push([a.x,-a.z,a.y,o.material.name]);
 }});
 for(const [X,Y] of foot){
  assert.ok(samples.some(p=>p[3]==='roof-edge'&&Math.hypot(p[0]-X,p[1]-Y)<.013&&Math.abs(p[2]-(base+14.21))<.018));
 }
 // The concave bend is rounded inside its one documented corner. All other
 // wall foot corners bear into the active terrain, without a separate pad.
 for(const [i,[X,Y]] of foot.entries())if(i!==2){
  assert.ok(samples.some(p=>p[3]==='base-dark'&&Math.hypot(p[0]-X,p[1]-Y)<.016&&Math.abs(p[2]-(h(X,Y)-.10))<.015));
 }
 const [cx,cy]=P.xy,n=new Vector3(-.669631958,0,.742693126);
 const origin=new Vector3(cx,(base+8.63),-cy).addScaledVector(n,7).addScaledVector(new Vector3(.742693126,0,.669631958),.31).multiplyScalar(.001);
 const hit=new Raycaster(origin,n.clone().negate(),0,.012).intersectObject(scene,true)[0];
 assert.ok(hit?.object instanceof Mesh&&!Array.isArray(hit.object.material));const mat=hit.object.material;
 assert.ok(/^glass-/.test(mat.name),'rays meet the opaque recessed front pane');
 assert.equal(mat.opacity,1);assert.equal(mat.transparent,false);
 assert.ok(hit.distance>.00770&&hit.distance<.00850,'recess actually lies back from the traced exterior');
 const tones=samples.filter(p=>p[3]==='glass-light');
 assert.ok(tones.length>350&&tones.some(s=>s[2]-base>10)&&tones.some(s=>s[2]-base<7));
});

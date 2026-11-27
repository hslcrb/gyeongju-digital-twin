import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {Vector3,Raycaster,Box3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {verifiedHwarangGrade} from '../scripts/hwarang-grade-readiness.mjs';
const fixture=process.env.HWARANG_FIXTURE_ASSETS?new URL('file://'+process.env.HWARANG_FIXTURE_ASSETS+'/'):new URL('../assets/',import.meta.url);
const read=(base,n)=>readFile(new URL(n,base));
const hall=await read(new URL('../assets/',import.meta.url),'hwarang-village-hall-grade.glb');
const s=JSON.parse(await read(new URL('../data/',import.meta.url),'hwarang-grade-summary.json'));
const [reg,original,roads]=await Promise.all(['gyeongju.glb','hwarang-village-hall.glb','road-network-central.glb'].map(name=>read(fixture,name)));
const loader=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
async function load(b){const {scene}=await loader.parseAsync(Uint8Array.from(b).buffer,'');scene.updateMatrixWorld(true);return scene;}
const [regional,old,site,road]=await Promise.all([reg,original,hall,roads].map(load));
const dm=regional.children.find(o=>/DSM/i.test(o.name));
const asphalt=road.getObjectByName('Surface_Public_Asphalt_-1_0');
const local=x=>x.getObjectByName('Hwarang_DSM_PhysicalInset');
const fallback=x=>x.getObjectByName('Hwarang_Mapped_VisitorApproach_971088526');
const ray=new Raycaster();
const z=(x,y,o)=>{ray.set(new Vector3(x*.001,1,-y*.001),new Vector3(0,-1,0));return ray.intersectObject(o,true)[0]?.point.y*1000;};
const ground=(site,x,y)=>Math.max(...[local(site),site.getObjectByName('Hwarang_Visible_EntryApron')].map(o=>z(x,y,o)).filter(Number.isFinite));
test('the corrected terrain can only mount on the exact two published meshes',()=>{
 assert.equal(verifiedHwarangGrade(s,hall,reg,roads)?.elevation,s.newDatum/2);
 assert.equal(verifiedHwarangGrade(s,hall,reg,undefined),null);
 assert.equal(verifiedHwarangGrade(s,hall,reg,Buffer.from('invalid')),null);
 assert.equal(verifiedHwarangGrade(s,Buffer.from('invalid'),reg,roads),null);
 assert.ok(hall.byteLength<750000);
});
test('80 points prove that the broad new terrain blends into the actual world mesh',()=>{
 const [a,b,c,d]=s.rect,pt=[[a+.1,b+.1],[c-.1,b+.1],[c-.1,d-.1],[a+.1,d-.1]];
 const edge=pt.flatMap((p,i)=>{const q=pt[(i+1)%4];return Array.from({length:20},(_,j)=>p.map((v,k)=>v+(q[k]-v)*(j+.5)/20));});
 for(const [x,y] of edge)assert.ok(Math.abs(ground(site,x,y)-z(x,y,dm))<.06,JSON.stringify({x,y}));
});
test('unchanged central asphalt now sits on ground rather than above an artificial drop',()=>{
 const a=[-2906.63,3146.64],b=[-2864.02,3191.47];
 const samples=Array.from({length:31},(_,j)=>a.map((n,k)=>n+j/30*(b[k]-n)));
 let prior=0;
 for(const [x,y] of samples){
   const h=z(x,y,asphalt);
   assert.ok(Number.isFinite(h));
   const d=h-ground(site,x,y);
   const roadFallback=z(x,y,fallback(site));
   assert.ok(d>.25&&d<.50,JSON.stringify({x,y,h,d}));
   assert.ok(Number.isFinite(roadFallback)&&Math.abs(roadFallback-h)<.045);
   prior=Math.max(prior,h-z(x,y,fallback(old)));
 }
 assert.ok(prior>26);
});
test('original hall is retained at its exact plan location, and reset only on vertical datum',()=>{
 const n='Hwarang_StoneCurve_ExteriorShell';
 const a=new Box3().setFromObject(old.getObjectByName(n)),b=new Box3().setFromObject(site.getObjectByName(n));
 for(const edge of ['min','max']){
  assert.ok(Math.abs(a[edge].x-b[edge].x)<.000045);
  assert.ok(Math.abs(a[edge].z-b[edge].z)<.000045);
  assert.ok(Math.abs((b[edge].y-a[edge].y)*1000-s.displayShift)<.060);
 }
 assert.ok(!site.children.some(n=>/Context|Private|Lodging|Interior/.test(n.name)));
});

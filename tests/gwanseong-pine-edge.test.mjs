import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {test} from 'node:test';
import {resolve} from 'node:path';
import {Box3,Matrix4,Quaternion,Raycaster,Vector3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const get=f=>new URL('../'+f,import.meta.url);
const regional=f=>process.env.GWANSEONG_REGIONAL_ASSETS?resolve(process.env.GWANSEONG_REGIONAL_ASSETS,f):get('assets/'+f);
const D=JSON.parse(await readFile(get('data/gwanseong-canopy.odbl.json'))), region=await load(regional('gyeongju.glb')),local=await load(get('assets/gwanseong-pine-edge.glb'));
const select=(scene,r)=>{const a=[];scene.traverse(o=>{if(o.isMesh&&r.test(o.name))a.push(o)});return a};
const near=select(local,/^GwanseongPineNear_/),far=select(local,/^GwanseongPineFar_/),ground=select(local,/Sand_Surface/),base=select(region,/Copernicus_DSM/),sea=select(region,/^동해_수평면$/);
const ray=(p,o)=>new Raycaster(new Vector3(p[0]/1000,.2,-p[1]/1000),new Vector3(0,-1,0),0,.4).intersectObjects(o,false)[0]?.point.y*1000;
const inring=([x,y],r)=>{let ok=false;for(let i=1;i<r.length;i++){const [a,b]=r[i-1],[c,d]=r[i];if((b>y)!==(d>y)&&x<(c-a)*(y-b)/(d-b)+a)ok=!ok;}return ok;};
const inside=(p,q)=>inring(p,q.outer)&&q.holes.every(h=>!inring(p,h));
const dist=([x,y],[[a,b],[c,d]])=>{const t=Math.max(0,Math.min(1,((x-a)*(c-a)+(y-b)*(d-b))/((c-a)**2+(d-b)**2)));return Math.hypot(x-a-(c-a)*t,y-b-(d-b)*t);};
const seg=p=>p.slice(1).map((q,i)=>[p[i],q]);
test('paired original DSM/East Sea and new sand stay landward and out of map guards',()=>{
 assert.equal(D.beachWay,568437409);assert.equal(D.mainCoast,1322778692);assert.equal(ground.length,1);
 assert.equal(select(local,/water|coastline|wave|bridge|parking|road|path|DSM|Reference_only/i).length,0);
 let n=0,lift=0,clear=Infinity,coast=Infinity;
 for(const q of D.drySand){
  const xx=q.outer.map(p=>p[0]),yy=q.outer.map(p=>p[1]);
  for(let x=Math.min(...xx)+.38;x<Math.max(...xx);x+=1.27)for(let y=Math.min(...yy)+.33;y<Math.max(...yy);y+=1.27){
   const p=[x,y];if(!inside(p,q)||Math.min(...seg(q.outer).map(r=>dist(p,r)))<.015)continue;
   const h=ray(p,ground),g=ray(p,base),w=ray(p,sea);
   assert.ok(Number.isFinite(h)&&Number.isFinite(g));assert.ok(h-g>.003&&h-g<.060);assert.ok(Math.abs(w+.8)<.001);
   assert.ok(D.guardArea.every(m=>!inside(p,m)));
   assert.ok(Object.values(D.woodland).every(m=>!inside(p,m)));
   clear=Math.min(clear,h-w);lift=Math.max(lift,h-g);
   coast=Math.min(coast,...seg(D.referenceCoast).map(r=>dist(p,r)));n++;
  }
 }
 assert.ok(n>900&&clear>6&&coast>11.70);
 console.log(`${n} matched visual land rays, maximum relief ${lift.toFixed(5)}m, original sea clearance ${clear.toFixed(4)}m, min mapped shoreline ${coast.toFixed(3)}m`);
});
test('same exact 35 pine roots, 16 LOD pairs and authoritative local ESA coverage only',async()=>{
 let count=0,minCrown=Infinity;assert.equal(near.length,16);assert.equal(far.length,16);const pairs=new Map(far.map(o=>[o.name,o]));
 for(const a of near){
  const b=pairs.get(a.name.replace('Near_','Far_'));assert.ok(b);
  assert.deepEqual(a.matrixWorld.elements,b.matrixWorld.elements);
  if(a.isInstancedMesh)assert.deepEqual(a.instanceMatrix.array,b.instanceMatrix.array);
  assert.ok(a.geometry.index.count>b.geometry.index.count*7);
  for(let i=0;i<(a.isInstancedMesh?a.count:1);i++){
   const m=new Matrix4();if(a.isInstancedMesh)a.getMatrixAt(i,m);
   const v=new Vector3().setFromMatrixPosition(m).applyMatrix4(a.matrixWorld);const p=[v.x*1000,-v.z*1000];
   assert.ok(Object.values(D.woodland).some(q=>inside(p,q)));
   assert.ok(D.guardArea.every(q=>!inside(p,q)), 'no construction overlap');
   assert.ok(D.drySand.every(q=>!inside(p,q)));
   assert.ok(Math.abs(v.y*1000-ray(p,base)+.075)<.006,'physical rooted height');
   const sc=new Vector3(),abs=new Matrix4().multiplyMatrices(a.matrixWorld,m);
   abs.decompose(new Vector3(),new Quaternion(),sc);
   let radius=0;const xyz=a.geometry.attributes.position;
   for(let j=0;j<xyz.count;j++)radius=Math.max(radius,Math.hypot(xyz.getX(j)*sc.x,xyz.getZ(j)*sc.z)*1000);
   const guard=Math.min(...D.guardArea.flatMap(q=>seg(q.outer).map(r=>dist(p,r))));
   minCrown=Math.min(minCrown,guard-radius);
   assert.ok(guard-radius>.345,'new crown stays out of every dimensional road/entity guard');
   assert.ok(Math.min(...seg(D.referenceCoast).map(r=>dist(p,r)))-radius>28);

   count++;
  }
 }
 assert.equal(count,35);console.log('projected crown minimum guard clearance '+minCrown.toFixed(4)+'m');
 assert.deepEqual(JSON.parse(await readFile(get('src/gwanseong-forest-footprints.json'))),Object.values(D.woodland));
});
test('does not collide with any existing forest coast or two southern place assets',async()=>{
 const n=new Box3().setFromObject(local);
 for(const f of ['oryu-pine-strips-city.glb','gampo-nature-coast.glb','gampo.glb','yangnam-columnar-fan-city.glb','munmu-daewangam.glb'])assert.ok(!n.intersectsBox(new Box3().setFromObject(await load(regional(f)))),f);
});
async function load(p){const b=await readFile(p);const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength),'');scene.updateMatrixWorld(true);return scene;}

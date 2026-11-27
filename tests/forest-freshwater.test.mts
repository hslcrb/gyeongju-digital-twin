import {parseFixture} from './fixture-json.mts';
import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {createHash} from 'node:crypto';
import {resolve,join} from 'node:path';
import {loadSource} from './load-source.mts';
import {Vector3,Raycaster,DoubleSide,Mesh} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const {freshwaterAtRoot,createFreshwaterRootMask}=await loadSource<typeof import('../src/forest-freshwater.ts')>('../src/forest-freshwater.ts');
const {readForest,standAnchor,understoryCell,crownKey}=await loadSource<typeof import('../src/gyeongju-forest-data.ts')>('../src/gyeongju-forest-data.ts');
const self=(p:string)=>readFile(new URL('../'+p,import.meta.url));
const root=resolve(process.env.FOREST_REPO??'.');
import type {TreeSample} from '../src/gyeongju-forest-data.ts';
const {surfaces,guardM}=parseFixture<{guardM:number;surfaces:{id:'bomun'|'seocheon'|'wolji';file:string;sha256:string;maskedAreaM2:number;meshAreaM2:number;nodes:string[];dryNodes:string[];areas:{rings:number[][][]}[]}[]}>((await self('src/forest-freshwater-mask.json')).toString('utf8'));
const raw=async (file:string)=>await readFile(join(root,'assets',file));
test('root mask keeps dry land holes and never buffers the water out to cover a crown',()=>{
 const sq=(a:number,b:number,c:number,d:number)=>[[a,b],[c,b],[c,d],[a,d]];
 const has=createFreshwaterRootMask([{id:'water',areas:[{rings:[sq(0,0,10,10),sq(4,4,6,6)]}]}]);
 assert.equal(has(5,5),null);assert.equal(has(5,7),'water');
 assert.equal(has(5,10.1),null);assert.equal(has(12,1),null);
 assert.equal(has(10.1,5),null);
 assert.equal(freshwaterAtRoot(20000,20000),null);
 assert.equal(guardM,.12);
 assert.ok(surfaces.find(s=>s.id==='wolji')?.areas.some(a=>a.rings.length>=4),'modelled island topology');
});
test('mask provenance matches exact source bytes and placement runs before LOD',async()=>{
 for(const s of surfaces){
  const glb=await raw(s.file);
  assert.equal(createHash('sha256').update(glb).digest('hex'),s.sha256,s.file);
  assert.ok(s.maskedAreaM2<s.meshAreaM2,s.id);
 }
 assert.deepEqual(surfaces.map(s=>s.id),['bomun','seocheon','wolji']);
 const src=await self('src/gyeongju-forest.ts');
 assert.match(src.toString(),/const keep=\(tree:TreeSample\)=>\{\s+const \{x,y\}=tree;\s+if\(freshwaterAtRoot\(x,y\)\|\|roadInterior/);
 assert.match(src.toString(),/allFarTrees\.filter\(keep\)/);
 assert.match(src.toString(),/d<radius\*\*2&&keep\(t\)/);
});
test('direct GLB rays agree with the static root predicate at wet points and dry islands',async()=>{
 const probes:Record<typeof surfaces[number]['id'],[number,number,boolean][]>= {
  bomun:[[5938.75,1100.18,true],[5502.32,1963.32,true],[5411.99,2283.89,true]],
  seocheon:[[-1111.35,1410.64,true],[-1029.84,1495.18,false]],
  wolji:[[1442.66,311.63,true],[1453.61,296.41,false],[1389.05,382.54,false]]
 };
 const loader=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder),ray=new Raycaster();
 const load=async (file:string)=>{
  const b=await raw(file),{scene}=await loader.parseAsync(b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength),'');
  scene.updateMatrixWorld(true);return scene;
 };
 const check=(surface:string,mesh:Mesh[],x:number,y:number,wet:boolean,dry:Mesh[]=[])=>{
  for(const a of [...mesh,...dry])for(const material of [a.material].flat())material.side=DoubleSide;
  ray.set(new Vector3(x/1000,1,-y/1000),new Vector3(0,-1,0));
  const w=ray.intersectObjects(mesh,false)[0],land=ray.intersectObjects(dry,false)[0];
  assert.equal(!!w&&(!land||w.point.y>land.point.y),wet,JSON.stringify([surface,x,y]));
 };
 for(const source of surfaces){
  const model=await load(source.file);
  function meshAt(n:string){const mesh=model.getObjectByName(n);assert.ok(mesh instanceof Mesh,n);return mesh;}
  const meshes=source.nodes.map(meshAt);
  const lake=source.id==='bomun'?(await load('bomun-water.glb')).getObjectByName('BomunLakeWaterSurface28419792'):null;
  for(const [x,y,wet] of probes[source.id]){
   assert.equal(freshwaterAtRoot(x,y)===source.id,wet);
   check(source.id,meshes,x,y,wet,source.dryNodes.map(meshAt));
   if(lake){assert.ok(lake instanceof Mesh);check('re-tessellated lake', [lake],x,y,wet);}
  }
 }
});
test('actual ESA-mask candidate roots in verified water are rejected, nearby dry roots remain',async()=>{
 const buffer=await raw('gyeongju-forest.bin');
 const f=readForest(buffer.buffer.slice(buffer.byteOffset,buffer.byteOffset+buffer.byteLength));
 type RootCounts={removedUnderwater:number;preservedDry:number};
 const tally:Record<string,Record<number,RootCounts>>={};
 for(const s of surfaces){
  const pts=s.areas.flatMap(a=>a.rings[0]);
  const bounds=[Math.min(...pts.map(p=>p[0])),Math.min(...pts.map(p=>p[1])),Math.max(...pts.map(p=>p[0])),Math.max(...pts.map(p=>p[1]))];
  const records:Record<number,RootCounts>={};
  for(const step of [1,2,7]){
   const candidates=new Map<string,TreeSample>();
   for(let j=Math.max(0,Math.floor((bounds[1]-f.y0-60)/f.cell/step)*step);j<Math.min(f.rows,Math.ceil((bounds[3]-f.y0+60)/f.cell));j+=step)
    for(let i=Math.max(0,Math.floor((bounds[0]-f.x0-60)/f.cell/step)*step);i<Math.min(f.cols,Math.ceil((bounds[2]-f.x0+60)/f.cell));i+=step){
     const raw=step===1?understoryCell(f,i,j):[standAnchor(f,i,j,step)];
     for(const t of raw)if(t)candidates.set(crownKey(t),t);
    }
   const before=[...candidates.values()];
   const after=before.filter(t=>!freshwaterAtRoot(t.x,t.y));
   const underwater=before.filter(t=>freshwaterAtRoot(t.x,t.y)===s.id);
   assert.equal(before.length,after.length+underwater.length,s.id);
   assert.equal(after.filter(t=>freshwaterAtRoot(t.x,t.y)===s.id).length,0,s.id);
   records[step]={removedUnderwater:underwater.length,preservedDry:after.length};
  }
  tally[s.id]=records;
 }
 console.log('measured full–medium–far ESA candidate roots',JSON.stringify(tally));
 assert.ok(Object.values(tally).some(s=>s[1].removedUnderwater>0));
});

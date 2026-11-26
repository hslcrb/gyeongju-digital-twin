import {readFile} from 'node:fs/promises';
import {test} from 'node:test';
import assert from 'node:assert/strict';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {Box3,Raycaster,Vector3} from 'three';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const load=async bytes=>(await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder)
 .parseAsync(Uint8Array.from(bytes).buffer,'')).scene;
const selected=()=>process.env.BULGUK_GLB ? readFile(process.env.BULGUK_GLB) : file('assets/bulguk-kindergarten-exterior.glb');
const file=async p=>readFile(new URL('../'+p,import.meta.url));
test('Bulguk Kindergarten exterior is at the public address with traced roof, no imagery or interiors',async()=>{
 const m=JSON.parse(await file('data/bulguk-kindergarten-metrics.json'));
 const source=JSON.parse(await file('data/bulguk-kindergarten-exterior.json'));
 const bytes=await selected();
 const gltf=JSON.parse(bytes.subarray(20,20+bytes.readUInt32LE(12)));
 assert.ok(!gltf.images?.length);
 const scene=await load(bytes);
 scene.updateMatrixWorld(true);
 const node=scene.getObjectByName(m.viewNode);
 assert.ok(node);assert.equal(node.userData.evidence,source.exteriorConfidence);
 assert.equal(m.footprintCorners,20);assert.deepEqual(source.footprintLonLat.at(0),source.footprintLonLat.at(-1));
 const w=node.getWorldPosition(new Vector3());
 assert.ok(Math.abs(w.x*1000-m.centerXYM[0])<.01 && Math.abs(-w.z*1000-m.centerXYM[1])<.01);
 assert.ok(Math.abs(w.y*1000-m.visualBaseM)<.01);
 assert.equal(node.children.filter(n=>n.isMesh).length,m.meshCount);
 const b=new Box3().setFromObject(node);assert.ok(b.max.y-b.min.y>.008);
 assert.ok(node.children.some(n=>n.name.startsWith('Tall_green_glazing')));
 assert.ok(node.children.some(n=>n.name.startsWith('Green_roof')));
 const apron=node.getObjectByName('Terrain_BulgukKindergarten_Apron');
 assert.ok(apron?.geometry.getAttribute('color')?.count>1200);
 assert.deepEqual(m.terrainWindowXYM,[2516,2017,2575,2081]);
});

test('the documented curved upper facade coexists with the 2018 street facade and current terrain',async()=>{
 const m=JSON.parse(await file('data/bulguk-kindergarten-metrics.json'));
 const s=JSON.parse(await file('data/bulguk-kindergarten-exterior.json'));
 const bytes=await selected(),model=await load(bytes);model.updateMatrixWorld(true);
 const base=model.getObjectByName(m.viewNode);
 const additions=base.children.filter(n=>n.name.startsWith('Historic_SW_Curved_'));
 assert.equal(additions.length,5);
 const world=(u,v,z)=>new Vector3((m.centerXYM[0]+u)/1000,(m.visualBaseM+z)/1000,-(m.centerXYM[1]+v)/1000);
 const arc=Array.from({length:5},(_,i)=>{
   const p=s.footprintLonLat[13-i];
   return [(p[0]-s.anchorLonLat[0])*111320*Math.cos(35.832*Math.PI/180),(p[1]-s.anchorLonLat[1])*111132];
 });
 const DSM=await load(await file('assets/gyeongju.glb'));DSM.updateMatrixWorld(true);
 const terrain=[];DSM.traverse(n=>{if(n.isMesh&&n.name.includes('DSM'))terrain.push(n);});
 assert.ok(terrain.length,'same packaged DSM used by the browser');
 const apron=base.getObjectByName('Terrain_BulgukKindergarten_Apron');
 assert.ok(additions.every(n=>!n.material.transparent&&n.userData.evidence.includes('capture date unknown')));
 const total=additions.reduce((n,p)=>n+p.geometry.index.count/3,0);
 assert.equal(total,76,'only the upper panes and thin frames of the single curve');
 let minClearance=Infinity;
 for(let i=0;i<arc.length-1;i++){
   const a=arc[i],b=arc[i+1],u=a[0]+(b[0]-a[0])*.37,v=a[1]+(b[1]-a[1])*.37;
   const angle=Math.hypot(b[0]-a[0],b[1]-a[1]),ne=(b[1]-a[1])/angle,nn=-(b[0]-a[0])/angle;
   const ray=new Raycaster(world(u+2*ne,v+2*nn,6.34),new Vector3(-ne,0,nn),0,.0023);
   const [first]=ray.intersectObjects(base.children.filter(o=>o.isMesh),false);
   assert.ok(first?.object.name.startsWith('Historic_SW_Curved_Teal_Upper_Panes'),`new faces sit outside original brick for segment ${i}`);
   ray.set(world(u+ne*.1,v+nn*.1,70),new Vector3(0,-1,0));ray.far=.15;
   const heights=[...ray.intersectObjects(terrain,false),...ray.intersectObject(apron,false)].map(h=>h.point.y*1000);
   assert.ok(heights.length>=2,'both regional DSM and preview apron cover the bay');
   minClearance=Math.min(minClearance,m.visualBaseM+4.104-Math.max(...heights));
   assert.ok(Math.max(...heights)<m.visualBaseM+4.05,'lower window edge clears both surfaces');
 }
 console.log(`Four southwest clearance rays: at least ${minClearance.toFixed(3)} display m to visible terrain/apron`);
 const overlayBox=new Box3().setFromObject(additions[0]);for(const o of additions)overlayBox.union(new Box3().setFromObject(o));
 assert.ok(overlayBox.max.y*1000-m.visualBaseM<8.25);assert.ok(overlayBox.min.y*1000-m.visualBaseM>4.08);
 assert.ok(overlayBox.max.x*1000<m.centerXYM[0]-5.93,'do not touch the east roadside elevation');
 if(process.env.BULGUK_BASELINE){
   const original=await load(await readFile(process.env.BULGUK_BASELINE));original.updateMatrixWorld(true);
   const root=original.getObjectByName(m.viewNode);
   const originals=new Map(root.children.filter(o=>o.isMesh).map(o=>[o.name,o]));
   let compared=0,maxPosition=0,maxColor=0;
   const xyz=(mesh)=>{
     const P=mesh.geometry.attributes.position,X=new Vector3();
     return Array.from({length:P.count},(_,i)=>X.fromBufferAttribute(P,i).applyMatrix4(mesh.matrixWorld).toArray());
   };
   const tris=(I,keys)=>Array.from({length:I.count/3},(_,i)=>Array.from({length:3},(_,k)=>keys[I.getX(i*3+k)]).sort().join(':')).sort();
   for(const next of base.children.filter(o=>o.isMesh&&!o.name.startsWith('Historic_SW_Curved_'))){
     const old=originals.get(next.name);assert.equal(next.material.name,old?.material.name);
     const oo=xyz(old),nn=xyz(next),tolerance=1.55e-6;
     const want=oo.map(p=>p.map(x=>x.toFixed(9)).join(','));
     const hits=nn.map(q=>{
       let hit=-1,delta=Infinity;
       for(let i=0;i<oo.length;i++){
         const v=oo[i],dist=(v[0]-q[0])**2+(v[1]-q[1])**2+(v[2]-q[2])**2;
         if(dist<delta){delta=dist;hit=i;}
       }
       maxPosition=Math.max(maxPosition,Math.sqrt(delta));
       assert.ok(hit>=0&&delta<=tolerance*tolerance,'inherited position unchanged except sub-1.55mm export precision');
       return hit;
     });
     assert.deepEqual(tris(next.geometry.index,hits.map(i=>want[i])),
       tris(old.geometry.index,want),'original rendered triangle topology unchanged');
     if(next===apron){
       const c=next.geometry.attributes.color,d=old.geometry.attributes.color;
       const color=(p,i)=>[p.getX(i),p.getY(i),p.getZ(i)];
       for(let i=0;i<hits.length;i++){
         const uv=color(c,i),before=color(d,hits[i]);
         maxColor=Math.max(maxColor,...uv.map((v,k)=>Math.abs(v-before[k])));
         assert.ok(uv.every((v,k)=>Math.abs(v-before[k])<1.95e-5),'16-bit apron vertex colours stay equal within 0.002%');
       }
     }
     compared++;
   }
   assert.equal(compared,originals.size);
   console.log(`Existing geometry maximum compressor position delta ${(maxPosition*1e6).toFixed(4)} mm, apron colour delta ${maxColor.toFixed(7)}`);

 }
});

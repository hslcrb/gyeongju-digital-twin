import {parseFixture} from './fixture-json.mts';
import test from 'node:test';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {Box3,Vector3,Raycaster,Mesh} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const read=(f:string)=>readFile(new URL('../'+f,import.meta.url));
const p=parseFixture<{center:[number,number];yaw:number;osmMound:number}>((await read('data/cheonmachong-portal.json')).toString('utf8'));
const m=parseFixture<{currentTerrainM:number;internalAreaMade:boolean;width:number;heightVisualEstimate:number}>((await read('data/cheonmachong-portal-metrics.json')).toString('utf8'));
const b=await read('assets/cheonmachong-portal.glb');
function load(bytes:Buffer<ArrayBuffer>){return new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.byteLength),'').then(d=>{d.scene.updateWorldMatrix(true,true);return d.scene;});}
const [cx,cy]=p.center,cs=Math.cos(p.yaw),sn=Math.sin(p.yaw);
const P=(x:number,y:number,z:number)=>new Vector3((cx+x*cs-y*sn)/1000,(m.currentTerrainM+z)/1000,-(cy+x*sn+y*cs)/1000);
test('referenced dimensions and packed exterior-only mesh, no other mound/path replacement',async()=>{
 assert.equal(p.osmMound,382249601);assert.equal(m.internalAreaMade,false);
 assert.ok(m.width>5&&m.width<6);assert.ok(m.heightVisualEstimate>2.4&&m.heightVisualEstimate<3);
 const j=parseFixture<{extensionsUsed:string[];images?:unknown[]}>(b.toString('utf8',20,20+b.readUInt32LE(12)));
 assert.ok(j.extensionsUsed.includes('EXT_meshopt_compression'));
 assert.ok(!j.images?.length);assert.ok(b.length<60000);
 const s=await load(b),names:string[]=[];
 s.traverse(o=>{if(o instanceof Mesh)names.push(o.name);});assert.ok(names.length>=14);assert.ok(names.every(n=>n.startsWith('Cheonmachong_')));
 for(const ch of '天馬塚')assert.ok(s.getObjectByName('Cheonmachong_Plaque_'+ch) instanceof Mesh);
 const limits=new Box3().setFromObject(s);
 assert.ok(limits.getSize(new Vector3()).y<.003);
});
test('three front rays distinguish the actual central post and two recessed exterior shadow panels',async()=>{
 const s=await load(b);
 const toward=P(0,1,0).sub(P(0,0,0)).normalize();
 const surface=(x:number)=>new Raycaster(P(x,-3,1.25),toward).intersectObject(s,true)[0];
 for(const x of [-1.34,1.34]){const h=surface(x);assert.match(h.object.name,/Solid_No_Interior/);assert.ok(h.distance>.0040&&h.distance<.0043);}
 const post=surface(0);assert.match(post.object.name,/Jambs/);assert.ok(post.distance>.0028&&post.distance<.0031);
});
test('original Cheonmachong mound remains in public scene; no duplicate foreground overlay over main path',async()=>{
 const bytes=process.env.BASE_DAEREUNGWON_ASSET?await readFile(process.env.BASE_DAEREUNGWON_ASSET):await read('assets/daereungwon-exterior.glb');
 const original=await load(bytes), paths:Mesh[]=[];
 original.traverse(o=>{if(o instanceof Mesh&&(/Path|Trail|walkway|path/i.test(o.name)))paths.push(o);});
 assert.ok(original.children.length>0&&paths.length>5);
 const ray=new Raycaster(),down=new Vector3(0,-1,0);
 let hits=0;
 for(let a=-2.63;a<2.64;a+=.15)for(let y=-.065;y<1.54;y+=.13){
  const origin=P(a,y,4);ray.set(origin,down);if(ray.intersectObjects(paths,false).length)hits++;
 }
 assert.equal(hits,0,'none of the currently mapped visitor path triangles enter the stone frontage footprint');
});
test('legacy city mound overlaps the photographed front but the separately authored park remains behind',async()=>{
 const legacy=await load(await read('assets/city-detail.glb')),park=await load(await read('assets/daereungwon-exterior.glb')),portal=await load(b);
 const c=new Vector3(cx/1000,.0808,-cy/1000);
 const eye=c.clone().add(new Vector3(-.004,.0014,.015));
 const ray=new Raycaster(eye,c.clone().sub(eye).normalize(),.0001,.04);
 const earlier=ray.intersectObject(legacy,true)[0],newFront=ray.intersectObject(portal,true)[0], retained=ray.intersectObject(park,true)[0];
 assert.match(earlier.object.name,/^mapped-tomb-relief[/_]?earth$/);
 assert.ok(earlier.distance<newFront.distance&&newFront.distance<retained.distance);
 const [x,,z]=earlier.point.toArray();assert.ok(x>=-.0718&&x<=-.0179&&z>=-.7587&&z<=-.7049);
 const w=(await read('src/continuous-world.ts')).toString();
 assert.match(w,/has\('daereungwon-exterior'\)&&has\('cheonmachong-portal'\).*\{\s*cuts.push\(\[-.0718,-.7587,-.0179,-.7049\]\)/);
});
test('only one closed proxy footprint intersects the exact guard rectangle',async()=>{
 const scene=await load(await read('assets/city-detail.glb')), mesh=scene.getObjectByName('mapped-tomb-reliefearth');
 assert.ok(mesh instanceof Mesh);
 const p=mesh.geometry.getAttribute('position'),q=mesh.geometry.index,v=new Vector3(),coords:Vector3[]=[],keys=new Map<string,number>();assert.ok(q);
 const parent=Array.from({length:p.count},(_,i)=>i),find=(i:number):number=>i===parent[i]?i:parent[i]=find(parent[i]);
 const join=(a:number,b:number)=>{const x=find(a),y=find(b);if(x!==y)parent[y]=x;};
 for(let i=0;i<p.count;i++){
  v.fromBufferAttribute(p,i).applyMatrix4(mesh.matrixWorld);
  coords.push(v.clone());const k=v.toArray().map(x=>Math.round(x*100000)).join(':');
  const previous=keys.get(k);if(previous!==undefined)join(previous,i);else keys.set(k,i);
 }
 for(let i=0;i<q.count;i+=3){join(q.getX(i),q.getX(i+1));join(q.getX(i),q.getX(i+2));}
 const groups=new Map<number,Box3>();
 for(let i=0;i<p.count;i++){const k=find(i),b=groups.get(k)??new Box3();b.expandByPoint(coords[i]);groups.set(k,b);}
 assert.equal(groups.size,52);
 const [w,n,e,s]=[-.0718,-.7587,-.0179,-.7049];
 const hits=[...groups.values()].filter(b=>b.min.x<e&&b.max.x>w&&b.min.z<s&&b.max.z>n);
 assert.equal(hits.length,1);
 const [b]=hits;assert.ok(b.min.x>w&&b.max.x<e&&b.min.z>n&&b.max.z<s);
});

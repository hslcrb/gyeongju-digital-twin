import {parseFixture} from './fixture-json.mts';
import {Mesh} from 'three';
import assert from 'node:assert/strict';import {readFile} from 'node:fs/promises';
import {test} from 'node:test';
import {Raycaster,Vector3,Box3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import { type PathLike } from 'fs';
import { type FileHandle } from 'fs/promises';
test('existing out-of-scope coastal pine samples stay intact and all local crowns match the exact DSM',async()=>{
const add=new URL('../assets/jeonchon-pine-grove-city.glb',import.meta.url);
const old=new URL('../assets/gampo-nature-coast.glb',import.meta.url);
const meta=new URL('../data/jeonchon-pine-grove-placement.json',import.meta.url);
const open=async (file:URL)=>{let b=await readFile(file),g=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength),'');g.scene.updateMatrixWorld(true);return [g,b.length] as const};
const [[g,bytes],[prev],m]=await Promise.all([open(add),open(old),readFile(meta,'utf8').then(parseFixture<typeof import('../data/jeonchon-pine-grove-placement.json')>)]);
function inside(x:number,y:number,R:number[][]){let hit=false;
 for(let k=1;k<R.length;k++){const [u,v]=R[k-1],[a,b]=R[k];if((v>y)!==(b>y)&&x<(a-u)*(y-v)/(b-v)+u)hit=!hit;}
 return hit;
}
const occupies=(x: number,y: number)=>m.forestReplacementPolygons.some((p)=>inside(x,y,p.outer)&&!p.holes.some((t)=>inside(x,y,t)));
const land=prev.scene.getObjectByName('Terrain_GampoNature_남부');assert.ok(land);const ray=new Raycaster(),v=new Vector3(),roots=[],needles=[],gaps=[];let tri=0,leafTri=0;
g.scene.traverse((o)=>{
 if(!(o instanceof Mesh))return;
 assert.match(o.name,/^JeonchonPine_\d+_(Canopy|Sapling)_(Bark|Needles)$/);
 assert(o.geometry.attributes.color);tri+=(o.geometry.index?.count??o.geometry.attributes.position.count)/3;
 if(o.name.endsWith('_Needles')){assert(!o.material.transparent&&!o.material.alphaTest);needles.push(o);leafTri+=(o.geometry.index?.count??o.geometry.attributes.position.count)/3;return;}
 roots.push(o);o.getWorldPosition(v);assert(occupies(v.x*1000,-v.z*1000));let t=m.assetTrees.find((a)=>a.id===o.name.replace('_Bark',''));assert(t);
 assert(Math.abs(v.x*1000-t.x-m.anchorMeters[0])<.004);assert(Math.abs(-v.z*1000-t.y-m.anchorMeters[1])<.004);
 ray.set(new Vector3(v.x,.1,v.z),new Vector3(0,-1,0));let hit=ray.intersectObject(land,false)[0];assert(hit);
 let gap=(v.y-hit.point.y)*1000;assert(gap<-.100&&gap>-.120);gaps.push(gap);
 let crown=g.scene.getObjectByName(o.name.replace('_Bark','_Needles'));assert(crown);
 assert(crown.getWorldPosition(new Vector3()).distanceTo(v)<.000002);
 assert(new Box3().setFromObject(crown).max.y>v.y+t.height*.80/1000);
});
assert.equal(roots.length,39);assert.equal(needles.length,39);assert(!m.waterMeshChanged&&!m.globeTerrainMasksToAdd.length);assert(tri>145000&&tri<250000);
const q=parseFixture<typeof import('../data/jeonchon-forest-probes.json')>(await readFile(new URL('../data/jeonchon-forest-probes.json',import.meta.url),'utf8'));assert.equal(q.length,93);
const covered=q.filter(t=>occupies(t.x,t.y)),before=[];
const knownOutside=q.filter(t=>!occupies(t.x,t.y)); const apply=(trees:typeof q,confirmed:boolean)=>trees.flatMap((t)=>confirmed&&occupies(t.x,t.y)?[]:[[t.i,t.j,t.x,t.y,t.h]]);
const after=apply(q,true);assert.deepEqual(after,knownOutside.map(t=>[t.i,t.j,t.x,t.y,t.h]));assert.equal(apply(q,false).length,93);assert.equal(covered.length,58);assert.equal(after.length,35);
for(const t of q){
 ray.set(new Vector3(t.x/1000,.1,-t.y/1000),new Vector3(0,-1,0));const h=ray.intersectObject(land,false)[0];assert(h);
 const delta=t.h-h.point.y*1000;assert(Math.abs(delta-t.rootDelta)<.001);before.push(delta);
}
});

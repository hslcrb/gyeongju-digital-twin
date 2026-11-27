import {parseFixture} from './fixture-json.mts';
import {Mesh} from 'three';
import assert from 'node:assert/strict';import {readFile} from 'node:fs/promises';
import {test} from 'node:test';
import {Raycaster,Vector3,Box3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
test('all 43 Oryu pine crowns and trunks use the same locations and the original Gampo land mesh',async()=>{
const asset=(name:string)=>new URL('../assets/'+name+'.glb',import.meta.url);
const add=asset('oryu-pine-strips-city'),old=asset('gampo-nature-coast'),meta=new URL('../data/oryu-pine-strips-placement.json',import.meta.url);
const open=async (file:URL)=>{let b=await readFile(file),g=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength),'');g.scene.updateMatrixWorld(true);return [g,b.length] as const};
const [[g,bytes],[prev],m]=await Promise.all([open(add),open(old),readFile(meta,'utf8').then(parseFixture<typeof import('../data/oryu-pine-strips-placement.json')>)]);
const land=prev.scene.getObjectByName('Terrain_GampoNature_북부');assert.ok(land);
const ray=new Raycaster(),v=new Vector3(),roots=[],needles=[],gaps=[];let tri=0,leafTri=0;
g.scene.traverse(o=>{
 if(!(o instanceof Mesh))return;
 assert.match(o.name,/^OryuPine_\d+_(Canopy|Sapling)_(Bark|Needles)$/);
 assert(o.geometry.attributes.color);tri+=(o.geometry.index?.count??o.geometry.attributes.position.count)/3;
 if(o.name.endsWith('_Needles')){assert([o.material].flat().every(m=>!m.transparent&&!m.alphaTest));needles.push(o);leafTri+=(o.geometry.index?.count??o.geometry.attributes.position.count)/3;return;}
 roots.push(o);o.getWorldPosition(v);let t=m.assetTrees.find(a=>a.id===o.name.replace('_Bark',''));assert(t);
 assert(Math.abs(v.x*1000-t.x-m.anchorMeters[0])<.004);assert(Math.abs(-v.z*1000-t.y-m.anchorMeters[1])<.004);
 ray.set(new Vector3(v.x,.1,v.z),new Vector3(0,-1,0));let hit=ray.intersectObject(land,false)[0];assert(hit);
 let gap=(v.y-hit.point.y)*1000;assert(gap<-.100&&gap>-.120);gaps.push(gap);
 let crown=g.scene.getObjectByName(o.name.replace('_Bark','_Needles'));assert(crown);
 assert(crown.getWorldPosition(new Vector3()).distanceTo(v)<.000002);
 assert(new Box3().setFromObject(crown).max.y>v.y+t.height*.80/1000);
});
assert.equal(roots.length,43);assert.equal(needles.length,43);assert(!m.waterMeshChanged&&!m.globeMasksToAdd.length);assert(tri>185000&&tri<240000);
});

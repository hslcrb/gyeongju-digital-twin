import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {test} from 'node:test';
import {Box3,Vector3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';

test('Bulguksa outdoor model preserves distinct stone pagodas, axes and terraces at its city coordinates',async()=>{
 const buf=readFileSync(new URL('../assets/bulguksa.glb',import.meta.url));
 const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder)
   .parseAsync(buf.buffer.slice(buf.byteOffset,buf.byteOffset+buf.byteLength),'');
 scene.updateMatrixWorld(true);
 const box=name=>{
   const root=scene.getObjectByName(name);assert.ok(root,name);
   const extent=new Box3().setFromObject(root);assert.ok(!extent.isEmpty(),name);return extent;
 };
 const east=box('Dabotap'),west=box('Seokgatap'),hall=box('Daeungjeon'),westHall=box('Geungnakjeon');
 assert.ok(east.getCenter(new Vector3()).x>west.getCenter(new Vector3()).x+.010);
 for(const t of [east,west])assert.ok(t.getSize(new Vector3()).y>.009&&t.getSize(new Vector3()).y<.012);
 assert.ok(hall.getCenter(new Vector3()).z<east.getCenter(new Vector3()).z);
 assert.ok(hall.min.y>westHall.min.y+.001);
 assert.ok(Math.abs(hall.getCenter(new Vector3()).x-10.924)<.090);
 assert.ok(Math.abs(hall.getCenter(new Vector3()).z-4.7334)<.090);
 for(const n of ['Jahamun','Anyangmun','Cheongungyo_Baegungyo','Yeonhwagyo_Chilbogyo','Museoljeon','Terrain_Bulguksa_apron','Terrain_Bulguksa_courts_main'])box(n);
 const named=new Set(),materials=new Map();
 scene.traverse(n=>{if(n.isMesh){
   named.add(n.name);
   for(const m of (Array.isArray(n.material)?n.material:[n.material]))materials.set(m.name,m.color);
 }});
 // The tint must survive Blender's unsupported procedural graph and GLB export.
 for(const [name,lo,hi] of [['tile',.04,.15],['grass',.08,.30],['granite',.25,.58],['sand',.32,.60]]){
   const c=materials.get(name);assert.ok(c&&c.r>lo&&c.r<hi,name+' procedural export fallback');
 }
 assert.ok(named.size>=30);
 assert.ok(buf.byteLength<4_200_000);
});

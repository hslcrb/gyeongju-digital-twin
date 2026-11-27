import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {Box3,Mesh} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const raw=await readFile(new URL('../assets/gampo-south-breakwater-lighthouse-city.glb',import.meta.url));
const gltf=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder)
  .parseAsync(raw.buffer.slice(raw.byteOffset,raw.byteOffset+raw.byteLength),'');
const {nodes,images,materials,extensionsUsed}=gltf.parser.json as {nodes:{name?:string}[];images?:unknown[];materials:unknown[];extensionsUsed:string[]};
const box=new Box3().setFromObject(gltf.scene,true), meshes=[];
gltf.scene.traverse(x=>{ if (x instanceof Mesh) meshes.push(x); });
assert.ok(meshes.length>=25);
assert.ok(box.min.x>26.9119 && box.max.x<26.9205);
assert.ok(box.min.z>3.1016 && box.max.z<3.1102);
assert.ok(box.min.y>.00314 && box.max.y<.01922);
assert.ok(box.max.y>.01918);
assert.ok(nodes.some(n=>n.name?.includes('실제 관통한 삼층석탑')));
assert.ok(!images?.length);
assert.ok(!extensionsUsed.includes('KHR_lights_punctual'));
assert.ok(extensionsUsed.includes('EXT_meshopt_compression'));
console.log(JSON.stringify({meshes:meshes.length,bounds:[box.min.toArray(),box.max.toArray()],
 materials:materials.length, sizeBytes:raw.byteLength, encoding:'EXT_meshopt_compression', loader:'Three GLTFLoader with MeshoptDecoder'}));

import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {Box3,Mesh} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const raw=await readFile(new URL('../assets/gyeongju-central-market-city.glb',import.meta.url));
const gltf=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder)
  .parseAsync(raw.buffer.slice(raw.byteOffset,raw.byteOffset+raw.byteLength),'');
const json=gltf.parser.json as {nodes:{name?:string}[];images?:unknown[];materials:unknown[];extensionsUsed:string[]};
const box=new Box3().setFromObject(gltf.scene,true), meshes=[];
gltf.scene.traverse(x=>{ if (x instanceof Mesh) meshes.push(x); });
assert.ok(meshes.length>=58);
assert.ok(box.min.x>-.4614 && box.max.x<-.3979);
assert.ok(box.min.z>-1.4057 && box.max.z< -1.3955);
assert.ok(box.min.y>.0765 && box.max.y<.0887);
assert.ok(box.max.y>.088 && box.max.x-box.min.x>.062);
assert.ok(json.nodes.some(n=>n.name?.includes('terrain-following public walk apron')));
assert.ok(json.nodes.some(n=>n.name?.includes('중앙시장')));
assert.ok(!json.images?.length);
assert.ok(json.extensionsUsed.includes('EXT_meshopt_compression'));
console.log(JSON.stringify({meshes:meshes.length,bounds:[box.min.toArray(),box.max.toArray()],
 materials:json.materials.length, encoding:'EXT_meshopt_compression', loader:'Three GLTFLoader with MeshoptDecoder'}));

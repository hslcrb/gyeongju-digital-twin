import {parseFixture} from './fixture-json.mts';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {test} from 'node:test';
import {gunzipSync} from 'node:zlib';
import {Box3,Mesh} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';

const bytes = (path:string) => readFile(new URL(path, import.meta.url));
const snapshot = async <T,>(path:string) => parseFixture<T>(gunzipSync(await bytes(path)).toString('utf8'));

test('Gampo source coverage, licensing and shared projection are explicit', async () => {
  const osm = await snapshot<{license:string;attribution:string;sha256:string;features:{coastline:unknown[];breakwater:unknown[];lights:[number,string][]}}>('../data/gampo-osm.odbl.json.gz');
  const dem = await snapshot<{sha256:string;origin:number[];extent:number[];step:number;heights:number[][]}>('../data/gampo-dsm.json.gz');
  assert.equal(osm.license, 'ODbL-1.0');
  assert.match(osm.attribution, /OpenStreetMap/);
  assert.match(osm.sha256, /^[0-9a-f]{64}$/);
  assert.match(dem.sha256, /^[0-9a-f]{64}$/);
  assert.equal(osm.features.coastline.length, 3);
  assert.equal(osm.features.breakwater.length, 7);
  assert.equal(osm.features.lights[0][1], '송대말등대');
  assert.deepEqual(dem.origin, [129.211,35.832]);
  assert.deepEqual(dem.extent, [25000,-4000,27375,-1750]);
  assert.equal(dem.step,25);
  assert.equal(dem.heights.length,91);
  assert.ok(dem.heights.every(row => row.length===96 && row.every(Number.isFinite)));
});

test('the delivered Gampo asset loads with the production Three.js meshopt path', async () => {
  const data = await bytes('../assets/gampo.glb');
  assert.equal(data.toString('ascii', 0, 4),'glTF');
  assert.equal(data.readUInt32LE(4),2);
  assert.ok(data.length<650*1024);
  const n = data.readUInt32LE(12);
  const json = parseFixture<{extensionsUsed:string[];buffers:{uri?:string}[];images?:unknown[]}>(data.toString('utf8',20,20+n));
  assert.ok(json.extensionsUsed.includes('EXT_meshopt_compression'));
  assert.ok(json.buffers.every(b => !b.uri));
  assert.ok(!json.images?.length);
  const subset = data.buffer.slice(data.byteOffset,data.byteOffset+data.byteLength);
  const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
  const {scene}=await loader.parseAsync(subset,'');
  const bounds = new Box3().setFromObject(scene);
  assert.ok(Math.abs(bounds.min.x-25)<.001);
  assert.ok(Math.abs(bounds.max.x-27.375)<.001);
  assert.ok(Math.abs(bounds.min.z-1.75)<.001);
  assert.ok(Math.abs(bounds.max.z-4)<.001);
  assert.ok(bounds.max.y>.04 && bounds.max.y<.5);
  let meshes=0, triangles=0;
  scene.traverse(object=>{
    if(!(object instanceof Mesh))return;
    meshes++;
    const g=object.geometry;
    triangles+=(g.index?.count??g.attributes.position.count)/3;
  });
  assert.ok(meshes>10 && meshes<25);
  assert.ok(triangles>10000&&triangles<95000);
  console.log({bytes:data.length,meshes,triangles,bounds:[bounds.min.toArray(),bounds.max.toArray()]});
});


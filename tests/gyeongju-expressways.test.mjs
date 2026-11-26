import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {gunzipSync} from 'node:zlib';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {Box3} from 'three';
const bytes=n=>readFile(new URL('../'+n,import.meta.url));

test('three actual municipal expressway routes retain original OSM IDs, separate lane evidence and hidden tunnel geometry',async()=>{
 const d=JSON.parse(gunzipSync(await bytes('data/gyeongju-expressways.odbl.json.gz')).toString());
 assert.equal(d.ways.length,257);
 assert.deepEqual([...new Set(d.ways.map(w=>w.route))].sort(),['1','20','65']);
 assert.equal(d.ways.filter(w=>w.shape==='tunnel').length,22);
 assert.equal(d.ways.filter(w=>w.shape==='bridge').length,86);
 assert.equal(d.ways.filter(w=>w.lanes).length,194);
 assert.ok(d.ways.every(w=>Number.isInteger(w.osm)&&w.osm===w.sourcePart&&w.version>=1&&w.nodeIds.length>=2&&w.p.length>=2));
 assert.ok(d.ways.every(w=>w.p.every(v=>v.every(Number.isFinite))));
 assert.ok(d.ways.some(w=>w.width===null&&w.lanes===null),'no invented width or lane metadata');
});
test('actual GLB has distinct closed pavement, bridge, ramp and marking components',async()=>{
 const b=await bytes('assets/gyeongju-expressways.glb');
 const def=JSON.parse(b.toString('utf8',20,20+b.readUInt32LE(12)));
 assert.ok(def.extensionsUsed.includes('EXT_meshopt_compression'));
 assert.ok(def.buffers.every(x=>!x.uri));
 assert.ok(!def.images?.length);assert.ok(b.length<1_850_000);
 const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(Uint8Array.from(b).buffer,'');
 const names=new Set();scene.traverse(n=>{if(n.name.startsWith('Expressway_')){names.add(n.name);}});
 assert.ok([...names].some(n=>n.includes('Main_1'))&&[...names].some(n=>n.includes('Main_65'))&&[...names].some(n=>n.includes('Main_20')));
 assert.ok([...names].some(n=>n.includes('Bridge_65'))&&[...names].some(n=>n.includes('Ramp_1'))&&[...names].some(n=>n.includes('Marking_20')));
 assert.ok([...names].every(n=>!n.includes('Tunnel')&&!n.includes('DSM')));
 const ext=new Box3().setFromObject(scene);
 assert.ok(ext.min.x<-16&&ext.max.x>21&&ext.min.z<-25&&ext.max.z>20);
 const sides=[...def.materials].find(m=>/pavement section/.test(m.name));
 assert.ok(sides);
});

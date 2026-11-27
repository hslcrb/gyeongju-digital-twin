import {parseFixture} from './fixture-json.mts';
import assert from 'node:assert/strict';
import {test} from 'node:test';
import {readFileSync} from 'node:fs';
import {Box3,Vector3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';

test('the nationally documented museum exterior has four distinct mapped halls and one usable GLB',async()=>{
  const evidence=parseFixture<{halls:{osm:number;node:string;center:[number,number]}[]}>(readFileSync(new URL('../data/gyeongju-museum-footprints.odbl.json',import.meta.url),'utf8'));
  assert.deepEqual(evidence.halls.map(h=>h.osm),[477216516,477216519,477216515,477216518]);
  const b=readFileSync(new URL('../assets/gyeongju-museum-exterior.glb',import.meta.url));
  assert.ok(b.length<800_000);
  const m=parseFixture<{images?:unknown[];nodes:{name?:string}[]}>(b.toString('utf8',20,20+b.readUInt32LE(12)));
  assert.ok(!m.images?.length,'reference photographs are never republished');
  const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(Uint8Array.from(b).buffer,'');
  scene.updateMatrixWorld(true);
  const centers=[];
  for(const hall of evidence.halls){
    const node=scene.getObjectByName(hall.node);
    assert.ok(node,hall.node);
    const b=new Box3().setFromObject(node),p=node.getWorldPosition(new Vector3());
    assert.ok(Math.abs(p.x*1000-hall.center[0])<3&&Math.abs(-p.z*1000-hall.center[1])<3);
    assert.ok(b.getSize(new Vector3()).y>.004);
    centers.push(p);
  }
  assert.ok(centers[0].distanceTo(centers[2])>.07);
  assert.ok(m.nodes.some(n=>n.name?.includes('Historic')&&n.name.includes('stairs')));
});

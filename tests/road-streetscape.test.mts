import {parseFixture} from './fixture-json.mts';
import {glbFixture} from './glb-fixture.mts';
import {Mesh} from 'three';
import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {gunzipSync} from 'node:zlib';
import {Box3,Vector3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';

const from=(path:string)=>new URL('../'+path,import.meta.url);
const source=parseFixture<{signalNodes:[number,unknown,{highway:string}][];ways:[number,Record<string,string>,number[]][];rawSha256:string;license:string;attribution:string;projectionOrigin:number[]}>(gunzipSync(readFileSync(from('data/road-streetscape.osm.odbl.json.gz'))).toString('utf8'));
const audit=parseFixture<typeof import('../data/road-streetscape-metrics.json')>(readFileSync(from('data/road-streetscape-metrics.json'),'utf8'));
const blob=readFileSync(from('assets/road-streetscape.glb'));
const glb=glbFixture(blob);

test('strong provenance: rendered public signal heads and sign names trace to unaltered OSM tags',()=>{
  assert.equal(source.license,'ODbL-1.0');
  assert.equal(source.attribution,'© OpenStreetMap contributors');
  assert.deepEqual(source.projectionOrigin,[129.211,35.832]);
  assert.ok(/^[0-9a-f]{64}$/.test(source.rawSha256));
  assert.equal(audit.sourceSignals,source.signalNodes.length);
  assert.ok(audit.signalAssemblies.length>10&&audit.signalAssemblies.length<=audit.signalClusters);
  const mapped=new Set(source.signalNodes.filter((s)=>s[2].highway==='traffic_signals').map((s)=>s[0]));
  const minted=new Set();
  for(const rig of audit.signalAssemblies){
    assert.ok(rig.anchor.every(Number.isFinite));
    assert.ok(rig.pole.every(Number.isFinite));
    assert.ok(Math.hypot(rig.anchor[0]-rig.pole[0],rig.anchor[1]-rig.pole[1])<24);
    for(const id of rig.nodes){assert.ok(mapped.has(id));assert.ok(!minted.has(id));minted.add(id);}
  }
  const ways=new Map(source.ways.map((w)=>[w[0],w[1]]));
  for(const plaque of audit.roadPlaques){
    assert.equal(ways.get(plaque.way)?.name,plaque.name);
    assert.equal(ways.get(plaque.way)?.['name:en'],plaque.roman);
    assert.ok(plaque.junction_nodes.every(n=>mapped.has(n)));
  }
  for(const sample of audit.surfaceSamples)assert.equal(ways.get(sample.way)?.surface,sample.surface);
});

test('GLB has asset reuse, drawable volumes and no image or label texture dependencies',async()=>{
  assert.equal(blob.readUInt32LE(0),0x46546c67);
  assert.equal(blob.readUInt32LE(8),blob.length);
  assert.ok(blob.length<2_500_000,'additive browser download budget');
  assert.equal(glb.images?.length??0,0);
  assert.equal(glb.textures?.length??0,0);
  const kit=(name: string)=>glb.nodes.filter(n=>n.name?.startsWith(name));
  const plates=kit('Kit · Korean road-name plate');
  const lights=kit('Kit · Korean 1.065m horizontal three-light head');
  assert.equal(plates.length,audit.roadPlaques.length);
  assert.equal(lights.length,audit.signalAssemblies.length);
  assert.equal(new Set(plates.map(n=>n.mesh)).size,1);
  assert.equal(new Set(lights.map(n=>n.mesh)).size,1);
  assert.equal(kit('Glyph mesh').length,plates.length);
  const colors=new Set(glb.materials.map(m=>m.name));
  for(const n of ['Asphalt','AsphaltAggregate','GraniteCurb','Paving','Gravel','Stone','Concrete','LensRed','LensYellow','LensGreen'])
    assert.ok(colors.has(n),n);
  assert.ok(audit.meshCounts.Asphalt>0&&audit.meshCounts.curbBlocks>600&&audit.meshCounts.pavingBlocks>1500);
  assert.deepEqual(audit.lights,[1.065,.355,.30]);
  const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(Uint8Array.from(blob).buffer,'');
  scene.updateMatrixWorld(true);
  let solids=0;
  scene.traverse(node=>{
    if(!(node instanceof Mesh))return;
    assert.ok(node.geometry.attributes.position.count>=6);
    solids++;
  });
  assert.ok(solids>90);
  const box=new Box3().setFromObject(scene);
  assert.ok(box.getSize(new Vector3()).y>.016&&box.getSize(new Vector3()).x>1.8);
  assert.ok(box.min.y>0.05&&box.max.y<.2);
});

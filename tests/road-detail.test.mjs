import assert from 'node:assert/strict';
import {existsSync,readFileSync} from 'node:fs';
import {test} from 'node:test';
import {gunzipSync} from 'node:zlib';
import {Box3,Vector3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';

const file=path=>new URL('../'+path,import.meta.url);

async function asset(name,budget) {
  const path=file('assets/'+name+'.glb');
  assert.ok(existsSync(path),'Blender-baked '+name+' is missing');
  const data=readFileSync(path);
  assert.equal(data.readUInt32LE(0),0x46546c67);
  assert.equal(data.readUInt32LE(8),data.length);
  assert.ok(data.length<budget,name+' exceeds its network budget');
  const json=JSON.parse(data.toString('utf8',20,20+data.readUInt32LE(12)));
  assert.ok(json.extensionsUsed.includes('EXT_meshopt_compression'));
  assert.ok(json.buffers.every(b=>!b.uri),'static models do not load outside their GLB');
  assert.equal(json.images,undefined);
  const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder)
    .parseAsync(Uint8Array.from(data).buffer,'');
  scene.updateMatrixWorld(true);
  return scene;
}

test('municipality-wide road surfaces decode at the city scale',async()=>{
  const tiles=['central','northwest','northeast','southwest','southeast'];
  const scenes=await Promise.all(tiles.map(tile=>asset('road-network-'+tile,2_750_000)));
  const bounds=new Box3();
  for(const scene of scenes) bounds.union(new Box3().setFromObject(scene));
  assert.ok(bounds.min.x < -10 && bounds.max.x > 25,'roads reach both city limits and the coast');
  assert.ok(bounds.min.z < -20 && bounds.max.z > 12,'roads extend far beyond the downtown tile');
  assert.ok(bounds.min.y >= 0 && bounds.max.y < 2);
  assert.ok(bounds.getSize(new Vector3()).length()>45);
  const names=scenes.flatMap(scene=>scene.children.map(p=>p.name));
  assert.equal(new Set(names).size,names.length,'each mesh appears in exactly one tile');
  assert.ok(names.some(name=>name.startsWith('Surface_Public_Asphalt')));
  assert.ok(names.some(name=>name.startsWith('Surface_Public_Gravel')));
  assert.ok(names.some(name=>name.startsWith('DeckEdge_Bridge_')),'raised bridge geometry has side faces');
});

test('source-derived paint and mapped lamps are separate from estimated lit-way fixtures',async()=>{
  const scene=await asset('road-detail',3_500_000);
  const source=JSON.parse(gunzipSync(readFileSync(file('data/road-detail.osm.odbl.json.gz'))));
  const metrics=JSON.parse(readFileSync(file('data/road-detail-metrics.json')));
  assert.equal(source.boundary_code,'47130');
  assert.equal(source.license,'ODbL-1.0');
  assert.ok(/^\d{4}-\d\d-\d\dT/.test(source.replication.osmosis_replication_timestamp));
  assert.ok(/^[\da-f]{64}$/.test(source.pbf_sha256));
  assert.ok(source.ways.length>3000);
  assert.equal(new Set(source.ways.map(w=>w[0])).size,source.ways.length);
  assert.ok(source.ways.every(([,t])=>!Object.hasOwn(t,'name') && !Object.hasOwn(t,'operator') && !Object.hasOwn(t,'access:conditional')));
  assert.ok(metrics.lane_tagged_rendered_parts>40);
  assert.ok(metrics.estimated_poles>0);
  assert.equal(metrics.mapped_poles??0,source.point_counts.street_lamp??0);
  const names=scene.children.map(p=>p.name);
  assert.ok(names.some(name=>name.startsWith('Marking_LaneTagged_')));
  assert.ok(names.some(name=>name.startsWith('Lamp_LitWay_Estimate_')));
  assert.equal(names.some(name=>name.startsWith('Lamp_OSM_Node_')),Boolean(metrics.mapped_poles));
});

test('every pinned road part produces a Blender face and grade-separated roads remain distinct',async()=>{
  const source=JSON.parse(gunzipSync(readFileSync(file('data/road-detail.osm.odbl.json.gz'))));
  const coverage=JSON.parse(readFileSync(file('data/road-mesh-coverage.json')));
  const entries=new Map(coverage.ways.map(([id,parts])=>[id,parts]));
  assert.equal(entries.size,source.ways.length);
  assert.equal(coverage.pbf_sha256,source.pbf_sha256);
  for (const [id,t,parts] of source.ways) {
    const passage=t.tunnel==='building_passage' && !(Number(t.layer)<0);
    const covered=!passage && ((t.tunnel && !['no','false','0'].includes(t.tunnel)) || Number(t.layer)<0);
    const label=passage?'passage':covered?'below-grade':'surface';
    const baked=entries.get(id);
    assert.equal(baked?.length,parts.length,'parts for OSM way '+id);
    for (const [kind,faces] of baked) {
      assert.equal(kind,label,'grade for way '+id);
      assert.ok(Number.isInteger(faces) && faces>0,'faces for way '+id);
    }
  }
  const underground=await asset('road-below-grade',750_000);
  assert.ok(underground.children.some(n=>n.name.startsWith('Underground_')));
  let triangles=0;
  underground.traverse(n=>{if(n.isMesh)triangles+=(n.geometry.index?.count??n.geometry.attributes.position.count)/3});
  assert.ok(triangles>1000);
  const runtime=readFileSync(file('src/continuous-world.ts'),'utf8');
  assert.doesNotMatch(runtime,/road-below-grade/,'buried roadway cannot leak through terrain in the default surface view');
});

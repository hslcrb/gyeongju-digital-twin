import {parseFixture} from './fixture-json.mts';
import {Mesh} from 'three';
import assert from 'node:assert/strict';
import {test} from 'node:test';
import {readFile} from 'node:fs/promises';
import {gunzipSync} from 'node:zlib';
import {Raycaster,Vector3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const dir = new URL('../',import.meta.url);
const file = (name:string)=>readFile(new URL(name,dir));
const metrics=parseFixture<typeof import('../data/poseok-lane-markings.json')>((await file('data/poseok-lane-markings.json')).toString('utf8'));
test('OSM provenance and one-way constraint',async()=>{
  const osm=parseFixture<{rawSha256:string;signalNodes:[number,unknown,{highway?:string}][];ways:[number,Record<string,string>,number[]][]}>(gunzipSync(await file('data/road-streetscape.osm.odbl.json.gz')).toString('utf8'));
  assert.equal(metrics.surveySha256,osm.rawSha256);
  assert.ok(osm.signalNodes.some(([id,,t])=>id===metrics.osmJunctionNode&&t.highway==='traffic_signals'));
  assert.equal(metrics.arms.length,4);
  for(const arm of metrics.arms){
    const source=osm.ways.find(w=>w[0]===arm.osmWay);
    assert.ok(source);assert.deepEqual(arm.tags,source[1]);
    assert.ok(source[2].includes(metrics.osmJunctionNode));
    assert.equal(arm.prisms.EdgeWhite,2);
    assert.equal(arm.prisms.CenterYellow,arm.tags.oneway==='yes'?0:1);
    if(arm.tags.oneway==='yes') assert.equal(source[2].at(-1),metrics.osmJunctionNode);
  }
});
const model = async (path:string) => (await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder)
  .parseAsync(Uint8Array.from(await file(path)).buffer,'')).scene;
test('paint solids decode and sampled GLB vertices cling to the actual packed asphalt',async()=>{
  const roads=await model('assets/road-network-central.glb'), marks=await model('assets/poseok-lane-markings.glb');
  roads.updateMatrixWorld(true);marks.updateMatrixWorld(true);
  const roadObjects:Mesh[]=[], solids:Mesh[]=[];
  roads.traverse(o=>{if((o instanceof Mesh) && o.name.startsWith('Surface_Public_Asphalt'))roadObjects.push(o);});
  marks.traverse(o=>{if((o instanceof Mesh))solids.push(o);});
  assert.equal(solids.length,11);
  const ray=new Raycaster(), down=new Vector3(0,-1,0);
  let samples=0;
  for(const mesh of solids){
    assert.equal(mesh.userData.marking,'inferred');
    const p=mesh.geometry.getAttribute('position');
    assert.ok((mesh.geometry.index?.count??0)>=36);
    for(let i=0; i<p.count; i+=Math.max(1,Math.floor(p.count/10))){
      const v=new Vector3().fromBufferAttribute(p,i).applyMatrix4(mesh.matrixWorld);
      ray.set(v.clone().add(new Vector3(0,.0003,0)),down);
      const nearest=ray.intersectObjects(roadObjects,false).find(hit=>Math.abs(v.y-hit.point.y)<.0001);
      assert.ok(nearest,`no supporting asphalt for ${mesh.name} index ${i}`);
      assert.ok(v.y-nearest.point.y>=.000012 && v.y-nearest.point.y<=.000028,
          `height ${(v.y-nearest.point.y)*1000}m on ${mesh.name}`);
      samples++;
    }
  }
  assert.ok(samples>=110);
});

import test from 'node:test';
import {deepEqual,equal,ok} from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {Box3,Vector3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const file=async path=>readFile(new URL('../'+path,import.meta.url));
const survey=JSON.parse(await file('data/gyeongju-toll-footprints.json'));
const metrics=JSON.parse(await file('data/gyeongju-toll-metrics.json'));
const load=async path=>{
  const b=await file(path);const gltf=JSON.parse(b.subarray(20,20+b.readUInt32LE(12)));
  ok(!gltf.images?.length);
  return (await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(Uint8Array.from(b).buffer,'')).scene;
};
test('four authored Korean toll gates derive from distinct verified OSM roof geometries',async()=>{
  deepEqual(survey.gates.map(g=>g.osmWay),[244635138,915302454,862107433,1531903380]);
  equal(survey.gates.filter(g=>g.modelEvidence.includes('photograph')).length,1);
  for(const [i,row] of survey.gates.entries()){
    const m=metrics[i];
    const scene=await load('assets/gyeongju-'+row.id+'.glb');
    const root=scene.getObjectByName(m.viewNode);
    ok(root,m.viewNode);equal(root.userData.osm_way,row.osmWay);
    scene.updateMatrixWorld(true);
    const pos=root.getWorldPosition(new Vector3());
    ok(Math.abs(pos.x*1000-m.centerXYM[0])<.01);
    ok(Math.abs(-pos.z*1000-m.centerXYM[1])<.01);
    ok(Math.abs(pos.y*1000-m.visualGroundM)<.01);
    const box=new Box3().setFromObject(root);
    ok(box.max.y-box.min.y>.0045);
    let count=0;root.traverse(o=>{if(o.isMesh){count++;ok(o.geometry.getAttribute('position').count>10||o.name.includes('파시아'));}});
    equal(count,m.meshObjects);
    ok(root.children.some(n=>n.name.includes('지형_밀착_요금광장')));
    if(i===0)ok(root.children.some(n=>n.name.includes('공식_다차로_하이패스')));
    else ok(root.children.some(n=>n.name.includes('캐노피_원형_윤곽')));
  }
});

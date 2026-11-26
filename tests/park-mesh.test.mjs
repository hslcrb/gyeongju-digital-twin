import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {test} from 'node:test';
import {Box3,Vector3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';

const path=(p)=>new URL('../'+p,import.meta.url);
const load=async ()=>{
  const data=readFileSync(path('assets/gyeongju-world-park.glb'));
  assert.ok(data.length<1_800_000,'park tracked budget');
  return (await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(Uint8Array.from(data).buffer,'')).scene;
};
test('park GLB is regional, contains gate & coaster detail and is not a point marker',async()=>{
  const scene=await load(), names=[];
  let meshes=0;
  scene.traverse(o=>{if(o.isMesh){meshes++;names.push(o.name)}});
  assert.ok(meshes>20);
  for(const family of ['Park_Map','Park_MainGate','Park_DrakenRails','Park_DrakenStation']){
    assert.ok(names.some(name=>name.startsWith(family)),family);
  }
  const b=new Box3().setFromObject(scene);
  assert.ok(b.min.x>6 && b.max.x<8 && b.min.z>-2 && b.max.z<1);
  assert.ok(b.max.x-b.min.x>.30);
});
test('shared station-start closed route meets the actual mesh throughout its circuit',async()=>{
  const route=JSON.parse(readFileSync(path('src/draken-track.json')));
  assert.equal(route.version,1);
  assert.equal(route.closed,true);
  assert.equal(route.stationIndex,0);
  assert.ok(route.points.length>160);
  const track=route.points.map(a=>new Vector3(...a)), scene=await load();
  const rails=new Box3();
  scene.traverse(o=>{if(o.isMesh&&o.name.startsWith('Park_DrakenRails'))rails.expandByObject(o)});
  const heights=track.map(p=>p.y);
  assert.ok(Math.max(...heights)-Math.min(...heights)>.045,'visible drop');
  let sum=0;
  const offset=[-1,0,1].flatMap(i=>[-1,0,1].flatMap(j=>[-1,0,1].map(k=>[i*.00005,j*.00005,k*.00005])));
  for(let i=0;i<track.length;i++){
    const a=track[i],d=a.distanceTo(track[(i+1)%track.length]);
    assert.ok(d>.00000001 && d<.015,'no jump including seam');
    assert.ok(offset.some(([x,y,z])=>rails.containsPoint(a.clone().add(new Vector3(x,y,z)))),'mesh covers centreline bounds');
    sum+=d;
  }
  assert.ok(sum>.6 && sum<1.5,'kilometre-scaled route');
});
test('platform and grade-aware rail frame follow the ordered pinned XY trace',async()=>{
  const source=JSON.parse(readFileSync(path('data/gyeongju-world-draken-trace.json')));
  const baked=JSON.parse(readFileSync(path('src/draken-track.json')));
  const p=baked.points;
  assert.equal(baked.ups.length,p.length);
  assert.equal(source.wayIds.length,20);
  assert.deepEqual(source.points[0],source.points.at(-1), 'source trace is closed');
  assert.ok(Math.hypot(p[0][0]*1000-source.points[0][0],p[0][2]*1000+source.points[0][1])<.011);
  const line=source.points.map(([x,n])=>new Vector3(x,0,-n));
  const scene=await load();
  const railMeshes=['TrackAmber','TrackHighlight'].map(m=>scene.getObjectByName('Park_DrakenRails_'+m));
  assert.ok(railMeshes.every(Boolean));
  scene.updateMatrixWorld(true);
  const candidates=railMeshes.map(mesh=>{
    const pos=mesh.geometry.attributes.position, result=[];
    for(let i=0;i<pos.count;i++)result.push(new Vector3().fromBufferAttribute(pos,i).applyMatrix4(mesh.matrixWorld));
    return result;
  });
  function deviation(q,a,b) {
    const v=b.clone().sub(a), u= Math.max(0,Math.min(1,q.clone().sub(a).dot(v)/v.lengthSq()));
    return q.distanceTo(a.clone().addScaledVector(v,u));
  }
  let peak=0, bestVertical=0;
  for(let i=0;i<p.length;i++){
    const a=new Vector3(...p[i]);
    const before=new Vector3(...p[(i+p.length-1)%p.length]);
    const after=new Vector3(...p[(i+1)%p.length]);
    const tangent=after.sub(before).normalize();
    const up=new Vector3(...baked.ups[i]);
    assert.ok(Math.abs(up.length()-1)<.00004);
    assert.ok(Math.abs(tangent.dot(up))<.00012);
    bestVertical=Math.max(bestVertical,Math.abs(tangent.y));
    const q=new Vector3(a.x*1000,0,a.z*1000);
    peak=Math.max(peak,Math.min(...line.slice(1).map((b,j)=>deviation(q,line[j],b))));
    if(i%17!==0) continue;
    const side=tangent.clone().cross(up);
    for(let j=0;j<2;j++){
      const contact=a.clone().addScaledVector(side,j===0?-.00112:.00112);
      assert.ok(candidates[j].some(v=>v.distanceTo(contact)<.00033),'meshed rail near the posed 3D centerline frame '+i+':'+j+' gap '+Math.min(...candidates[j].map(v=>v.distanceTo(contact))));
    }
  }
  assert.ok(peak<.71,'XY corner smoothing stays within declared budget');
  assert.ok(bestVertical>.98,'near vertical geometry visible');
});
test('photographic exterior details are actual independently addressable geometry',async()=>{
  const scene=await load();
  for(const [prefix,min] of Object.entries({
    Park_DrakenTrackTies:7000,Park_DrakenCollars:1000,
    Park_DrakenLiftAccess:4000,Park_DrakenPortal:5000,Park_DrakenDragon:8500,
  })){
    let vertices=0;
    scene.traverse(mesh=>{if(mesh.isMesh&&mesh.name.startsWith(prefix))vertices+=mesh.geometry.attributes.position.count});
    assert.ok(vertices>=min,prefix+' mesh vertices: '+vertices);
  }
});

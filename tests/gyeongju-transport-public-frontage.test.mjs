import {readFile} from 'node:fs/promises';
import {test} from 'node:test';
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {Raycaster,Vector3} from 'three';
const f=p=>readFile(new URL('../'+p,import.meta.url));
const sha=p=>createHash('sha256').update(p).digest('hex');
async function open(name){
 const b=await f('assets/'+name+'.glb');
 const r=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(Uint8Array.from(b).buffer,'');
 r.scene.updateMatrixWorld(true);
 assert.equal(r.parser.json.images?.length??0,0);assert(r.parser.json.extensionsUsed.includes('EXT_meshopt_compression'));
 return r.scene;
}
test('operating station public plinth bottom embeds in exact existing land without extending the apron',async()=>{
 const sc=await open('gyeongju-station-exterior'),land=await open('gyeongju');
 const meta=JSON.parse(await f('data/gyeongju-station-exterior-metrics.json'));
 assert.equal(meta.osmWay,175745978);assert.equal(meta.publicFrontage.newRoadGeometry,false);
 const Terra=land.getObjectByName('경주시_전역_·_Copernicus_DSM');assert(Terra);
 const mesh=sc.getObjectByName(meta.viewNode).children.find(o=>o.name.startsWith('Plaza_plinth_local_DSM_fit'));assert(mesh?.isMesh);
 const [e,n]=meta.centerXYM,[a,b]=meta.frontUnitEN,z=meta.visualBaseM;
 const local=(x,y,h)=>new Vector3((e+b*x+a*y)/1e3,(z+h)/1e3,(-n+a*x-b*y)/1e3);
 const inv=(p)=>[b*(p.x*1e3-e)+a*(p.z*1e3+n),a*(p.x*1e3-e)-b*(p.z*1e3+n),p.y*1e3-z];
 const ray=new Raycaster(),down=new Vector3(0,-1,0);
 const verts=Array.from({length:mesh.geometry.attributes.position.count},(_,i)=>inv(new Vector3().fromBufferAttribute(mesh.geometry.attributes.position,i).applyMatrix4(mesh.matrixWorld)));
 const contacts=meta.publicFrontage.plazaGroundContactsM;
 for(const [x,y,h] of contacts){
  const bottom=verts.filter(([xx,yy])=>Math.hypot(xx-x,yy-y)<.008);
  assert(bottom.length>0 && Math.abs(Math.min(...bottom.map(v=>v[2]))-(h-.37))<.008,[x,y,h]);
  ray.set(local(x,y,60),down);const floor=ray.intersectObject(Terra)[0];assert(floor);
  assert(Math.abs(inv(floor.point)[2]-h)<.008,[x,y,h]);
 }
 assert(verts.every(([x,y])=>Math.abs(x)<21.01&&y<57.46&&y>39.14));
 // See a physical front face from the plaza direction, not a one-sided
 // interior sheet accidentally built with its normals reversed.
 for(const x of [-18,0,18]){
  const start=local(x,65,-4),aim=local(x,55,-4);
  ray.set(start,aim.sub(start).normalize());
  const hit=ray.intersectObject(mesh,false)[0];assert(hit,x);
  assert(Math.abs(inv(hit.point)[1]-57.45)<.008,x);
 }
 for(const key of ['Pointed_silver_canopy_eave','Facade_limestone_belt','Curved_rolled_awning_eave','Stair_rail_continuous','Door_threshold_closes_dark_gap']){
  let found=false;sc.traverse(o=>{if(o.isMesh&&o.name.startsWith(key))found=true;});assert(found,key);
 }
 assert.equal(meta.publicFrontage.temporaryEventFurnitureAdded,false);
});

test('main toll architectural refresh preserves indexed road and lane buffers and leaves other gates unchanged',async()=>{
 const sc=await open('gyeongju-toll');
 const node=sc.getObjectByName('toll-focus-toll');assert.equal(node.userData.osm_way,244635138);
 const before={
  "toll_·_고정식_횡단_프레임_·_silver": "1f7e37b3e7eed88ae6ae3611f4c3f6677de20323934f34aff6c0b2f43cc71168",
  "toll_·_공식_다차로_하이패스_2+2_·_표현_·_blue": "0e50aaa42412c9da34edfd5b62ba9a562a38dbc67a4acc01dcaed8218175cfd8",
  "toll_·_광장_외곽선_·_white": "5e0075709d9b5281bd6a24f6dc9ac59b5730f550a90cb6786227f125c93fce50",
  "toll_·_다차로_하이패스_갠트리_·_silver": "95a60e6fac7ac53f5eb1fc08d6bd8594e2991abf6d2665df95e482e4fdc1a99c",
  "toll_·_도로_안전펜스_기둥_·_silver": "0199bf552f988577ef9e331eb8a1104a02e2fd2623472a40e476aef6cd8c1c1a",
  "toll_·_도로_안전펜스_레일_·_silver": "3ad890a9ab7e9ca219f9fb82a61c0a9c7068ab6c8ab41d55cbf6f86fe9ab9d7e",
  "toll_·_지형_밀착_요금광장_·_asphalt": "e4483bf1eea4f3ea4cec2146600996fbb7fe321219f51a6f8837589e85febe72",
  "toll_·_차로_구획선_·_white": "1bd87ff01b33bf70b11eeaec341f816779060c46bbf306a1fe952cf7a025c12e",
  "toll_·_현장_사진의_일반차로_유도색_·_rose": "ca38ce1e737a93fb9a98c3a13e7cad115429aba4e730093268ce19295c763ec2"
};
 for(const [name,expected] of Object.entries(before)){
  const m=sc.getObjectByName(name);assert(m?.isMesh,name);
  const a=m.geometry.attributes.position.array,i=m.geometry.index.array;
  assert.equal(sha(JSON.stringify({a:Array.from(a,x=>Math.round(x*1e9)),i:Array.from(i)})),expected,name);
 }
 for(const fragment of ['입체_백색_내림마루','상승_곡선_추녀_끝','청록_처마_소판','주황_수납부스_창']){
  assert(node.children.some(o=>o.isMesh&&o.name.includes(fragment)),fragment);
 }
 const untouched=['3f37d24e6c7e04d1adb73dda077cd9e9bba7e7166b39c8b501d0b9912a0932b4','f7cd3fd7d423fefdb77b90a57cc6dac83dd637bfa4213fd11700b85f403a71c6','092ff247f4191fe9ca238f38398647199be06fcad4ec77c558eea9feb77860c2'];
 for(const [i,id] of ['seo','dong','nam'].entries())assert.equal(sha(await f('assets/gyeongju-'+id+'-toll.glb')),untouched[i]);
});

import {fileURLToPath} from 'node:url';
import {join} from 'node:path';
import {readFile} from 'node:fs/promises';
import assert from 'node:assert/strict';
import {test} from 'node:test';
import {Box3,Raycaster,Vector3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const assets=process.env.WORLD_ASSETS??fileURLToPath(new URL('../assets/',import.meta.url));
const [asset=new URL('../assets/gyeongju-birdpark-exterior-city.glb',import.meta.url),meta=new URL('../data/gyeongju-birdpark-placement.json',import.meta.url)]=process.argv.slice(2);
const open=async f=>{const b=await readFile(f),{scene,parser}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(Uint8Array.from(b).buffer,'');scene.updateMatrixWorld(true);return {scene,parser,bytes:b.length};};
const [{scene,parser,bytes},{scene:city},p]=await Promise.all([open(asset),open(join(assets,'gyeongju.glb')),readFile(meta,'utf8').then(JSON.parse)]);
const [e,n,z]=p.anchorMeters,c=Math.cos(p.yaw),s=Math.sin(p.yaw);
const w=(x,y,h)=>new Vector3((e+c*x-s*y)/1000,(z+h)/1000,-(n+s*x+c*y)/1000);
const l=v=>{const [E,N]=[v.x*1000-e,-v.z*1000-n];return [c*E+s*N,-s*E+c*N,v.y*1000-z];};
const vertical=new Vector3(0,-1,0),R=new Raycaster();
const find=n=>scene.getObjectByName(n);
test('separate closed entrance / exit, all public exterior and no source rasters',()=>{
 const names=['PublicLeftExit','PublicLeftExitEnglish','PublicRightEntry','PublicRightEntryEnglish'].map(k=>'BirdPark_'+k);
 assert(names.every(n=>find(n)?.isMesh),names);
 const xmid=o=>l(new Box3().setFromObject(o).getCenter(new Vector3()))[0];
 assert(xmid(find(names[0]))<4&&xmid(find(names[2]))>8);
 for(const side of ['Left','Right'])assert(find('BirdPark_ClosedPublicEntryOpaqueGlass_'+side).material.transparent===false);
 assert(find('BirdPark_OpaqueEntranceBackingNoInterior').material.transparent===false);
 assert.equal(parser.json.images?.length??0,0);
 assert(p.interiorAdded===false&&p.animalModeled===false&&p.routeAdded===false&&p.groundCuts.length===0);
 assert(bytes<875000);
});
test('coarse side/rear closure and forecourt meet existing DSM and preserve a clear visitor-facing central lane',()=>{
 const land=city.getObjectByName('경주시_전역_·_Copernicus_DSM');
 const apron=find('BirdPark_OfficialPhotoPublicApproachGroundFitted');assert(land&&apron);
 for(const [x,y,h] of p.secondaryPlinthSamples){
  R.set(w(x,y,45),vertical);
  const q=R.intersectObject(land,false)[0];assert(q);
  assert(Math.abs(l(q.point)[2]-h-.144)<.001);
 }
 const differences=[];
 // A single shared-height boundary between the old footprint and extension.
 // A gap in the coarse ground would reintroduce a visible green stripe.
 for(const x of [9.3,12,15,17]){
  const yz=[];
  for(const [node,y] of [[apron,-13.201],[find('BirdPark_RealTerrainLocalBrickApron'),-13.199]]){
   R.set(w(x,y,45),vertical);
   const hit=R.intersectObject(node,false)[0];assert(hit);
   yz.push(hit.point.y*1000);
  }
  assert(Math.abs(yz[1]-yz[0])<.002,JSON.stringify({x,yz}));
 }
 for(const y of [-27,-25,-23,-21,-19,-17,-15,-14]){
  for(const x of [9.3,12.,15.2]){
   R.set(w(x,y,44),vertical);
   const ground=R.intersectObject(land,false)[0],surface=R.intersectObject(apron,false)[0];
   assert(ground&&surface,'expected terrain-based public approach');
   differences.push((surface.point.y-ground.point.y)*1000);
   assert(Math.abs((surface.point.y-ground.point.y)*1000-.04)<.03);
   const first=R.intersectObject(scene,true)[0];
   assert(!/Plant|Flower|Leaf/.test(first?.object.name??''),'public visitor sight path clear, not a route guarantee');
  }
 }
 for(const [base,dir] of [[[2,107,7],[0,-1]], [[-28,55,7],[1,0]],[[35,55,7],[-1,0]]]){
  R.set(w(...base),w(base[0]+dir[0],base[1]+dir[1],base[2]).sub(w(...base)).normalize());
  const first=R.intersectObject(scene,true)[0];
  assert.match(first?.object.name??'',/SecondaryExterior/);
  assert(!first.object.material.transparent);
 }
 const leaves=[];scene.traverse(o=>{if(/PublicSeasonalFlower/.test(o.name))leaves.push(o);});
 assert.equal(leaves.length,4);
 console.log({rearFoundationSamples:p.secondaryPlinthSamples.length,approachGroundSamples:differences.length,approachClampedLiftMetres:[Math.min(...differences),Math.max(...differences)]});
});
test('replacement entry ribbon does not reoccupy the released public path or extend past its boundary',()=>{
 const body=find('BirdPark_OfficialPhotoPublicApproachGroundFitted');
 const bounds=new Box3().setFromObject(body);assert(body?.isMesh&&!bounds.isEmpty());
 const nodes=[];scene.traverse(o=>{if(o.isMesh&&/OfficialPhotoPublicApproachGroundFitted|PublicApproachRedPaverTop_/.test(o.name))nodes.push(o);});assert.equal(nodes.length,5);
 for(const o of nodes){
  const v=new Vector3(),positions=o.geometry.attributes.position;
  for(let j=0;j<positions.count;j++){
   const [x,y]=l(v.fromBufferAttribute(positions,j).applyMatrix4(o.matrixWorld));
   assert(x>=8.398&&x<=20.052&&y>=-28.002&&y<=-13.198,[o.name,j,x,y]);
  }
 }
 for(const [x,y] of [[5.8,-27],[6.2,-19],[6.7,-14],[7.9,-23],[14,-28.2]]){
  R.set(w(x,y,45),vertical);
  assert.equal(R.intersectObjects(nodes,false).length,0,[x,y]);
 }
});
const A=(a,b)=>a[0]*b[0]+a[1]*b[1];
const close=(a,b)=>[...a,...b].every(p=>Number.isFinite(p[0])&&Number.isFinite(p[1]));
function intersects(t,q){
 if(!close(t,q))throw new Error('nonfinite static road vertex');
 for(const vs of [t,q])for(let i=0;i<vs.length;i++){
  const a=vs[i],b=vs[(i+1)%vs.length],u=[b[1]-a[1],a[0]-b[0]];
  const p=t.map(v=>A(v,u)),r=q.map(v=>A(v,u));
  if(Math.max(...p)<Math.min(...r)-1e-8||Math.max(...r)<Math.min(...p)-1e-8)return false;
 }
 return true;
}
test('unchanged fallback roads, and real NE physical roads when installed, do not touch the expanded apron',async()=>{
 const sections=p.publicApproachSections;
 const quads=sections.slice(0,-1).map(([a,lo,hi],i)=>{
  const [b,lo2,hi2]=sections[i+1];
  return [[lo-.35,a-.25],[hi+.35,a-.25],[hi2+.35,b+.25],[lo2-.35,b+.25]];
 });
 const roads=[['gampo-corridor.glb',/포장|아스팔트|Surface/],['gyeongju.glb',/^(primary|secondary|trunk|residential)$/]];
 try{await readFile(join(assets,'road-network-northeast.glb'));roads.push(['road-network-northeast.glb',/^(Surface_|DeckEdge_|Marking_|Guard_)/]);}
 catch(err){if(err.code!=='ENOENT'||process.env.BIRDPARK_REQUIRE_PHYSICAL==='1')throw err;console.log('NE physical road tile absent in this workspace; no exact NE claim');}
 for(const [file,material] of roads){
  const {scene:road}=await open(join(assets,file));const v=new Vector3();let local=0,total=0;const overlaps=[];
  road.traverse(o=>{
   if(!o.isMesh||!material.test(o.name))return;
   assert(!o.isInstancedMesh,'road proof requires the indexed released geometry');
   const p=o.geometry.attributes.position,i=o.geometry.index;
   const pt=j=>l(v.fromBufferAttribute(p,i?.getX(j)??j).applyMatrix4(o.matrixWorld));
   for(let j=0;j<(i?.count??p.count);j+=3){
    const t=[pt(j),pt(j+1),pt(j+2)];total++;
    if(t.every(q=>q[0]>175)||t.every(q=>q[0]<-175)||t.every(q=>q[1]>125)||t.every(q=>q[1]<-275))continue;
    local++;
    if(quads.some(q=>intersects(t,q)))overlaps.push({mesh:o.name,triangle:j/3,localXYMetres:t.map(([x,y])=>[+x.toFixed(3),+y.toFixed(3)])});
   }
  });
  assert(total>0,'unexpected road mesh names '+file);
  assert.deepEqual(overlaps,[],file);
  console.log({file,total,broadCandidateTriangles:local,overlaps:overlaps.length});
 }
});

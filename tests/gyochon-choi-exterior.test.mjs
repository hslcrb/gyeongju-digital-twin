import {test} from 'node:test';
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {readFileSync} from 'node:fs';
import {Box3,Vector3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const read=(p)=>readFileSync(new URL('../'+p,import.meta.url));
const d=JSON.parse(read('data/gyochon-choi-exterior.json'));
const c=JSON.parse(read('data/gyochon-choi-context.json'));
import {deriveGyochonCurrentProxy} from '../scripts/derive-gyochon-proxy-triangles.mjs';
const [place]=JSON.parse(read('src/gyochon-choi-exterior-place.json'));
const ids=Object.values(d.buildings).map(o=>o.way);
const [X,Y]=d.projectedCenter,theta=d.rotationDegrees*Math.PI/180;
const C=Math.cos(theta),S=Math.sin(theta),Xfactor=111320*Math.cos(35.832*Math.PI/180);
const xy=([x,y])=>[X+C*x-S*y,Y+S*x+C*y];
const names=['02_WestVisibleWing','01_Sarangchae','04_SoseulGatePublicBank','03_EastVisibleStorehouse'];

const asset=async (bytes)=>((await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(
 bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.byteLength),'')).scene);

test('four photo-matched OSM outlines and no road, bridge, private-planning or interior coordinates',()=>{
  assert.equal(d.heritageId,'1483700270000');
  assert.deepEqual(ids,[1483493689,1483493690,1483493691,1483493692]);
  assert.ok(d.cityVisitorPin[0]>35.8305);
  assert.equal(c.ground.length,12);
  assert.ok(d.displayDatumMetres>86.60&&d.displayDatumMetres<86.80);
  assert.equal(place.id,'gyochon-choi');
  for(const b of Object.values(d.buildings))for(let i=0;i<b.wgs84.length;i++){
    const [lon,lat]=b.wgs84[i],[a,c]=xy(b.localMeters[i]);
    assert.ok(Math.abs(a-(lon-129.211)*Xfactor)<1e-7&&Math.abs(c-(lat-35.832)*111132)<1e-7);
  }
  assert.ok(c.ownerOverlapAnalysis.filter(b=>b.footprintOverlapFraction>.999).every(b=>ids.includes(b.way)));
  assert.equal(c.ownerOverlapAnalysis.filter(b=>b.footprintOverlapFraction>.999).length,4);
  assert.ok(Object.values(c.footprints).flatMap(x=>Object.keys(x)).every(k=>k.startsWith('city-detail/')));
});
test('final web GLB keeps roof ribs, each four-wing outline and public forecourt, with no visual backdrop mesh',async()=>{
  const bytes=read('assets/gyochon-choi-exterior.glb');
  assert.equal(bytes.readUInt32LE(0),0x46546c67);assert.equal(bytes.readUInt32LE(8),bytes.length);
  assert.ok(bytes.length<3_700_000);
  const root=await asset(bytes);root.updateMatrixWorld(true);
  const list=[];root.traverse(x=>list.push(x.name));
  const n=(id)=>root.getObjectByName(id);
  assert.ok(n('24_PublicForecourt_Draped_Sand')&&n('23_PhotographedShortStoneWall'));
  assert.ok(n('17_GateRaisedCentralRoof_Individual_Ceramic_Ribs'));
  assert.equal(list.filter(s=>/_Individual_Ceramic_Ribs$/.test(s)).length,9);
  assert.ok(!list.some(k=>/preview|entryroute|privacy|interior|security|ancientfoundations/i.test(k)));
  const rec=new Vector3();
  for(const [i,s] of Object.values(d.buildings).entries()){
    const shell=n(names[i]+'_MappedClosedEnvelope');
    assert.ok(shell);
    const pts=[];
    shell.traverse(node=>{
      if(!node.isMesh)return;
      const a=node.geometry.getAttribute('position');
      for(let j=0;j<a.count;j++){rec.fromBufferAttribute(a,j).applyMatrix4(node.matrixWorld);pts.push([rec.x*1000,-rec.z*1000]);}
    });
    for(const p of s.localMeters)assert.ok(pts.some(o=>Math.hypot(o[0]-xy(p)[0],o[1]-xy(p)[1])<.021),`preserved outline of ${s.way}`);
  }
  // Check both polygon vertices and each triangle's centroid against the
 // actual city mesh, preventing two surfaces from crossing on a diagonal.
 const terrainZ=(x,y)=>{
  for(const [A,B,C] of c.ground){
   const dx=B[0]-A[0],dy=B[1]-A[1],ex=C[0]-A[0],ey=C[1]-A[1];const det=dx*ey-dy*ex;
   if(Math.abs(det)<1e-7)continue;
   const u=((x-A[0])*ey-(y-A[1])*ex)/det,v=(dx*(y-A[1])-dy*(x-A[0]))/det;
   if(Math.min(u,v,1-u-v)>=-.0001)return A[2]+u*(B[2]-A[2])+v*(C[2]-A[2]);
  }
  throw Error('No source terrain at court sample');
 };
 n('24_PublicForecourt_Draped_Sand').traverse(o=>{
  if(!o.isMesh)return;
  const positions=o.geometry.getAttribute('position'),ind=o.geometry.index;
  for(let i=0;i<(ind?.count??positions.count);i+=3){
   const face=[0,1,2].map(k=>new Vector3().fromBufferAttribute(positions,ind?.getX(i+k)??i+k).applyMatrix4(o.matrixWorld).multiplyScalar(1000));
   const sample=face[0].clone().add(face[1]).add(face[2]).multiplyScalar(1/3);
   for(const q of [...face,sample])assert.ok(Math.abs(q.y-terrainZ(q.x,-q.z)-.065)<.014,'near-clipped sand visible above baseline');
  }
 });
 const box=new Box3().setFromObject(root,true).getSize(new Vector3()).multiplyScalar(1000);
  assert.ok(box.x>46&&box.x<54&&box.z>32&&box.z<45);
});
test('index mask is bound to exactly one city binary and leaves all other indices intact',async()=>{
 const bytes=process.env.BASE_CITY_GLTF?readFileSync(process.env.BASE_CITY_GLTF):read('assets/city-detail.glb');
 const p=await deriveGyochonCurrentProxy(bytes);
 assert.equal(createHash('sha256').update(bytes).digest('hex'),p.cityDetailSha256);
 assert.deepEqual(Object.keys(p.ownerTriangles).map(Number),ids);
 assert.deepEqual(Object.values(p.check).map(x=>[x.wallTriangles,x.roofTriangles]),[[18,7],[26,11],[8,2],[8,2]]);
 const root=await asset(bytes);root.updateMatrixWorld(true);
 let removed=0;
 for(const [key,ord] of Object.entries(p.trianglesByMesh)){
  const b=root.getObjectByName(key);assert.ok(b?.isMesh);
  const ii=b.geometry.index;
  assert.equal(ii.count/3,p.meshCounts[key].triangleCount);
  assert.equal(b.geometry.attributes.position.count,p.meshCounts[key].vertexCount);
  assert.equal(new Set(ord).size,ord.length);assert.ok(ord.every(t=>ii.getX(t*3+2)!==undefined));
  const keep=Array.from({length:ii.count/3},(_,t)=>t).filter(t=>!ord.includes(t));
  assert.equal(keep.length+ord.length,ii.count/3);
  assert.ok(keep.length>ii.count/3*.98);
  const digest=ordinals=>{
   const b=Buffer.alloc(ordinals.length*3*4);
   for(let j=0;j<ordinals.length;j++)for(let k=0;k<3;k++)b.writeUInt32LE(ii.getX(ordinals[j]*3+k),(j*3+k)*4);
   return createHash('sha256').update(b).digest('hex');
  };
  assert.equal(digest(Array.from({length:ii.count/3},(_,t)=>t)),p.meshCounts[key].originalIndexSha256LE);
  assert.equal(digest(keep),p.meshCounts[key].retainedIndexSha256LE);
  removed+=ord.length;
 }
 assert.equal(removed,82);
});

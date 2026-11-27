import {test} from 'node:test';
import assert from 'node:assert/strict';
import {Group,BufferGeometry,Float32BufferAttribute,Mesh} from 'three';
import {loadSource} from './load-source.mjs';
import {fullyCovered,proveBirdparkRoadOwnership} from '../scripts/birdpark-road-ownership.mjs';
const {syncBirdparkRoadOwnership}=await loadSource('../src/birdpark-road-transition.ts');
const tri=(vs)=>({vs,bb:[Math.min(...vs.map(p=>p[0])),Math.min(...vs.map(p=>p[1])),Math.max(...vs.map(p=>p[0])),Math.max(...vs.map(p=>p[1]))]});
test('polygon proof requires union coverage and rejects duplicated partial owner area',()=>{
 const source=[[0,0],[10,0],[0,10]];
 const left=tri([[0,0],[10,0],[5,5]]),right=tri([[0,0],[5,5],[0,10]]);
 assert.equal(fullyCovered(source,[left,left,left]),false);
 assert.equal(fullyCovered(source,[left,right]),true);
 assert.equal(fullyCovered(source,[right,left]),true);
 assert.equal(fullyCovered(source,[]),false);
});
test('index filtering only runs for both actual signed assets; loss restores fallback and leaves owner untouched',()=>{
 const src=new Group(),owner=new Group(),mesh=new Mesh(),neighbor=new Mesh();
 const baseline=new BufferGeometry(),indices=Array.from({length:30},(_,i)=>i%3);
 baseline.setAttribute('position',new Float32BufferAttribute([1,0,0,0,1,0,0,0,1],3));
 baseline.setIndex(indices);mesh.geometry=baseline;mesh.name='국도4호선_포장_메시';
 src.add(mesh,neighbor);
 const proof={route:'gampo-corridor.glb',owner:'road-network-northeast.glb',mesh:mesh.name,
  positionCount:3,indexCount:30,removeTriangles:[3],sourceSHA256:'source',ownerSHA256:'verified'};
 src.userData.birdparkRoadSHA256='source';owner.userData.birdparkRoadSHA256='bad';
 const layers=new Map([[proof.route,src],[proof.owner,owner]]);
 assert.equal(syncBirdparkRoadOwnership(proof,layers,true),false);
 assert.equal(mesh.geometry,baseline);
 owner.userData.birdparkRoadSHA256='verified';
 assert.equal(syncBirdparkRoadOwnership(proof,layers,false),false);
 assert.equal(syncBirdparkRoadOwnership(proof,layers,true),true);
 const filtered=mesh.geometry;
 assert.equal(filtered.index.count,27);
 assert.deepEqual([...filtered.attributes.position.array],[...baseline.attributes.position.array]);
 assert.equal(src.children[1],neighbor);
 assert.equal(syncBirdparkRoadOwnership(proof,layers,true),true);
 assert.equal(mesh.geometry,filtered);
 owner.visible=false;
 assert.equal(syncBirdparkRoadOwnership(proof,layers,true),false);
 assert.equal(mesh.geometry,baseline);
});
test('the full province is never inferred from a missing road tile or an absent staging checkout',async()=>{
 const result=await proveBirdparkRoadOwnership(new URL('./absent-fixture/',import.meta.url),()=>{});
 assert.equal(result,null);
});

test('the Blender handoff filters the same raw GLB indices and refuses missing assembly roads',async()=>{
 const {nativeBirdparkNetworkComplete,applyEditableBirdparkRoadOwnership}=await import('../scripts/birdpark-road-blender-bridge.mjs');
 const {readFile}=await import('node:fs/promises');
 const {createHash}=await import('node:crypto');
 const {GLTFLoader}=await import('three/addons/loaders/GLTFLoader.js');
 const {MeshoptDecoder}=await import('three/addons/libs/meshopt_decoder.module.js');
 const files=['central','northeast','northwest','southeast','southwest'].map(k=>'road-network-'+k+'.glb');
 assert.equal(nativeBirdparkNetworkComplete(files),true);
 assert.equal(nativeBirdparkNetworkComplete(files.slice(1)),false);
 const file=process.env.BIRDPARK_ASSET??new URL('../assets/gampo-corridor.glb',import.meta.url);
 const binary=await readFile(file);
 const loader=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
 const mesh='국도4호선_포장_메시';
 const {scene}=await loader.parseAsync(Uint8Array.from(binary).buffer,'');
 const geo=scene.getObjectByName(mesh).geometry;
 const proof={mesh,positionCount:geo.getAttribute('position').count,indexCount:geo.index.count,
   sourceSHA256:createHash('sha256').update(binary).digest('hex'),removeTriangles:[4,5]};
 await assert.rejects(()=>applyEditableBirdparkRoadOwnership(binary,{...proof,sourceSHA256:'other'}),/SHA mismatch/);
 const adjusted=await applyEditableBirdparkRoadOwnership(binary,proof);
 const built=await loader.parseAsync(Uint8Array.from(adjusted).buffer,'');
 const reduced=built.scene.getObjectByName(mesh).geometry;
 assert.equal(reduced.index.count,geo.index.count-6);
 assert.equal(reduced.getAttribute('position').count,geo.getAttribute('position').count);
 assert.equal(built.scene.children.length,scene.children.length);
});

test('two signed physical shells activate the narrow candidate and a bridge tag makes it refuse',async()=>{
 const {mkdtemp,mkdir,writeFile,readFile,rm}=await import('node:fs/promises');
 const {tmpdir}=await import('node:os');
 const {join}=await import('node:path');
 const {pathToFileURL}=await import('node:url');
 const {gunzipSync,gzipSync}=await import('node:zlib');
 const dir=await mkdtemp(join(process.env.TMPDIR??tmpdir(),'birdpark-ownership-'));
 try{
  await Promise.all(['assets','data'].map(x=>mkdir(join(dir,x))));
  const binary=await readFile(process.env.BIRDPARK_ASSET??new URL('../assets/gampo-corridor.glb',import.meta.url));
  const data=await readFile(process.env.BIRDPARK_SOURCE??new URL('../data/gampo-corridor-osm.odbl.json.gz',import.meta.url));
  const route=JSON.parse(gunzipSync(data)).links.find(v=>v.id===1200047854);
  // Synthetic alternate engineering surface: exact source footprint, +4m.
  // This validates the gate and cannot substitute for actual deployed NE geometry.
  const end=20+binary.readUInt32LE(12),j=JSON.parse(binary.toString('utf8',20,end));
  const n=j.nodes.find(x=>x.name==='국도4호선_포장_메시');
  n.name='Surface_Public_Asphalt_1_0';
  if(n.matrix)n.matrix[13]+=.004;
  else{n.translation??=[0,0,0];n.translation[1]+=.004;}
  const json=Buffer.from(JSON.stringify(j)), pad=Buffer.alloc((4-json.length%4)%4,32);
  const h=Buffer.from(binary.subarray(0,20));
  h.writeUInt32LE(h.length+json.length+pad.length+binary.length-end,8);
  h.writeUInt32LE(json.length+pad.length,12);
  const owner=Buffer.concat([h,json,pad,binary.subarray(end)]);
  const pbf_sha256='a'.repeat(64);
  const sources=tags=>gzipSync(JSON.stringify({pbf_sha256,ways:[[route.id,tags,[route.points]]]}));
  const root=pathToFileURL(dir+'/');
  await Promise.all([
   ...['gampo-corridor','road-network-central','road-network-northwest','road-network-southwest','road-network-southeast']
     .map(file=>writeFile(join(dir,'assets',file+'.glb'),binary)),
   writeFile(join(dir,'assets/road-network-northeast.glb'),owner),
   writeFile(join(dir,'data/gampo-corridor-osm.odbl.json.gz'),data),
   writeFile(join(dir,'data/road-mesh-coverage.json'),JSON.stringify({pbf_sha256,ways:[[route.id,[['surface',1]]]]})),
   writeFile(join(dir,'data/road-detail.osm.odbl.json.gz'),sources({highway:'primary'})),
  ]);
  const p=await proveBirdparkRoadOwnership(root,()=>{});
  assert.ok(p?.removeTriangles.length>100);assert.equal(new Set(p.removeTriangles).size,p.removeTriangles.length);
  assert.ok(p.removeTriangles.length<p.indexCount/3*.02);
  await writeFile(join(dir,'data/road-detail.osm.odbl.json.gz'),sources({highway:'primary',bridge:'yes'}));
  assert.equal(await proveBirdparkRoadOwnership(root,()=>{}),null);
 }finally{await rm(dir,{recursive:true,force:true});}
});

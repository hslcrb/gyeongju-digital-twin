import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {Box3,Vector3,Raycaster} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const A='ryomi-hanok-front',get=p=>readFile(new URL('../'+p,import.meta.url));
const d=JSON.parse(await get('data/'+A+'.json')),m=JSON.parse(await get('data/'+A+'-metrics.json'));
const b=await get('assets/'+A+'.glb'),g=JSON.parse(b.subarray(20,20+b.readUInt32LE(12)));
const loader=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
async function parse(b){const {scene}=await loader.parseAsync(Uint8Array.from(b).buffer,'');scene.updateMatrixWorld(true);return scene;}
const a=await parse(b),root=a.getObjectByName(m.focusNode),[X,Y]=m.frontNodeXYM,[[ue,un],[ve,vn]]=m.localAxes;
const input=process.env.RYOMI_PROJECT_ASSETS??new URL('../assets/',import.meta.url);
const p=f=>typeof input==='string'?input+'/'+f:new URL(f,input);
const city=await parse(await readFile(p('city-detail.glb')));
const en=(u,v)=>[X+ue*u+ve*v,Y+un*u+vn*v];
const ray=(e,n)=>new Raycaster(new Vector3(e*.001,.120,-n*.001),new Vector3(0,-1,0));
test('Exact public-facing timber, real tile relief and no copied sign or shop interior',()=>{
 const wp=root.getWorldPosition(new Vector3());
 assert.ok(Math.abs(wp.x*1000-X)<.007&&Math.abs(-wp.z*1000-Y)<.007&&Math.abs(wp.y*1000-m.visualBaseM)<.007);
 assert.ok(g.extensionsUsed.includes('EXT_meshopt_compression')&&!g.images?.length&&b.length<610_000);
 assert.equal(root.userData.public_address,d.officialAddress);assert.equal(root.userData.host_retained,true);
 assert.equal(root.userData.osm_host_way,String(d.osmMainWay));assert.equal(root.userData.brand_text_reproduction,false);
 assert.equal(root.children.length,m.meshCount);
 const tiles=root.getObjectByName('Ryomi_Individual_Overlapping_Giwa');
 assert.equal(tiles.userData.pan_tiles,m.tilePanCount);assert.ok(m.tilePanCount>=800);assert.equal(tiles.userData.rows,17);
 const roof=root.getObjectByName('Ryomi_Visible_Front_Roof_Shell');assert.equal(roof.userData.original_back_roof_retained,true);
 const lattice=root.getObjectByName('Ryomi_Window_Lattice_and_Lintel_Openwork');assert.equal(lattice.userData.real_mesh,true);
 const glazing=root.getObjectByName('Ryomi_Opaque_Glazing_and_Reflection_Panels');assert.equal(glazing.userData.opaque,true);
 glazing.traverse(o=>{if(o.isMesh)assert.equal(o.material.transparent,false);});
 for(const node of root.children)assert.ok(!/interior|shop|road|gate|landscape/i.test(node.name));
});
test('Original south walls and the pitched proxy remain below the detailed roof',()=>{
 let minClearance=Infinity;
 for(const u of [-4.4,-2.24,0,2.24,4.4])for(const v of [.18,.63,1.38,2.08,2.67,3.06]){
  const r=ray(...en(u,v));
  const old=r.intersectObject(city,true).find(x=>/^mapped-or-inferred-pitch/.test(x.object.name));
  const added=r.intersectObject(a,true)[0];
  assert.ok(old&&added,JSON.stringify([u,v]));
  const dz=(added.point.y-old.point.y)*1000;
  minClearance=Math.min(dz,minClearance);assert.ok(dz>.11&&dz<1.5,JSON.stringify([u,v,dz]));
 }
 assert.ok(minClearance>.11);
 const behind=ray(...en(1.5,5.25));
 assert.ok(behind.intersectObject(city,true).some(q=>/^mapped-or-inferred-pitch/.test(q.object.name)));
 const rear=behind.intersectObject(a,true)[0];
 assert.ok(rear&&rear.object.parent?.name==='Ryomi_Inferred_North_Roof');
 for(const u of [-6.85,-4.81,-2.34,0,2.81,5.61,7.14]){
  const [e,n]=en(u,-4);
  const r=new Raycaster(new Vector3(e*.001,(m.visualBaseM+1.16)*.001,-n*.001),new Vector3(ve,0,-vn),0,.020);
  const old=r.intersectObject(city,true).find(q=>/^building-facades/.test(q.object.name));
  const newHit=r.intersectObject(a,true)[0];assert.ok(old&&newHit,JSON.stringify([u,!!old,!!newHit]));
  assert.ok((old.distance-newHit.distance)*1000>.035);
 }
 assert.equal(m.cityProxyCut,null);assert.equal(m.terrainCut,null);
});
test('Plinth lies on packed DSM, nothing new overlaps road or prior nine storefronts',async()=>{
 const [roads,...prior]=await Promise.all(['road-network-central.glb','hwangridan-streetfronts.glb','hwangnam-sand-storefront.glb','hwangnam-bread-main-exterior.glb'].map(async f=>parse(await readFile(p(f)))));
 const plinth=root.getObjectByName('Ryomi_Shallow_Granite_Foundation');
 for(const [e,n,z] of m.foundationGroundProbesM){
  const r=ray(e,n),base=r.intersectObject(city,true).find(q=>q.object.name.startsWith('terrain')),newQ=r.intersectObject(plinth,true)[0];
  assert.ok(base&&Math.abs(base.point.y*1000-z)<.025);
  assert.ok(newQ&&newQ.point.y*1000-z>.21&&newQ.point.y*1000-z<.52);
 }
 for(const u of [-7.5,-6,-3,0,3,6,7.5])for(const v of [-.9,-.6,-.35,0,1.9,3.1]){
  const r=ray(...en(u,v));assert.equal(r.intersectObject(roads,true).length,0);
  assert.ok(!r.intersectObject(city,true).some(q=>/^streets|street-joints/.test(q.object.name)));
 }
 const bb=new Box3().setFromObject(root),over=[];
 for(const scene of prior)scene.traverse(o=>{if(o.isMesh&&bb.intersectsBox(new Box3().setFromObject(o)))over.push(o.name);});
 assert.deepEqual(over,[]);
});

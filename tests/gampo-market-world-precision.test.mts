import {parseFixture} from './fixture-json.mts';
import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {Box3,Vector3,Mesh} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';

test('market lettering, apron and thin side waves survive metre-local Meshopt packing at 26 km east',async()=>{
 const root=new URL('../',import.meta.url);
 const path=process.env.GAMPO_MARKET_GLB??new URL('assets/gampo-public-market-exterior-city.glb',root);
 const placement=process.env.GAMPO_MARKET_PLACEMENT??new URL('data/gampo-public-market-placement.json',root);
 const [raw,p]=await Promise.all([readFile(path),readFile(placement,'utf8').then(parseFixture<{anchorWorld:[number,number,number];yaw:number}>)]);
 const model=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder)
   .parseAsync(raw.buffer.slice(raw.byteOffset,raw.byteOffset+raw.byteLength),'');
 const {scene}=model;
 scene.updateMatrixWorld(true);
 const [x,y,z]=p.anchorWorld,c=Math.cos(p.yaw),s=Math.sin(p.yaw),world=new Vector3();
 function bounds(name:string){
  const object=scene.getObjectByName('Market_'+name);
  assert.ok(object instanceof Mesh,name);
  const attr=object.geometry.getAttribute('position'),box=new Box3(),anchor=new Vector3(x,y,z);
  for(let i=0;i<attr.count;i++) {
   world.fromBufferAttribute(attr,i).applyMatrix4(object.matrixWorld)
    .sub(anchor).multiplyScalar(1000);
   box.expandByPoint(new Vector3(c*world.x-s*world.z,-s*world.x-c*world.z,world.y));
  }
  return box;
 }
 for(let i=1;i<=6;i++){
  const b=bounds('NameLetter_'+i);
  assert.ok(b.min.y>=-.530&&b.max.y<=-.495&&b.max.y-b.min.y<.032,JSON.stringify([i,b.min.y,b.max.y]));
  assert.ok(Math.abs(b.getCenter(new Vector3()).x-(i-3.5)*1.45)<.09,JSON.stringify([i,b.min.x,b.max.x]));
 }
 const sign=bounds('ArchedBlueNamePanel'),wing=bounds('TwoRaisedButterflyWings');
 assert.ok(wing.min.z-sign.max.z>.015,'roof fold must remain above the sign silhouette');
 assert.ok(bounds('ExtOnlyShadeBacking').min.y>.145,'no shallow black panel stretched across the portal front');
 assert.ok(Math.abs(sign.min.y+.47)<.003);
 assert.ok(sign.min.y-bounds('NameLetter_1').max.y>.025);
 for(let i=1;i<=3;i++){
  const b=bounds('OriginalSeaBand_'+i),plane=-.314-(i-1)*.003;
  assert.ok(Math.abs(b.getCenter(new Vector3()).y-plane)<.001);
  assert.ok(b.max.y-b.min.y<.003);
 }
 const apron=bounds('PublicApron_DSMAnchored');
 assert.ok(Math.abs(apron.min.y+5.87)<.004);
 assert.ok(Math.abs(apron.max.y-.29)<.004);
 const shell=bounds('OpaqueExteriorImplantedShell');
 assert.ok(Math.abs(shell.max.y-62)<.004);
 const doc=model.parser.json as {images?:unknown[];extensionsRequired:string[]};
 assert.equal(doc.images?.length??0,0);
 assert.ok(doc.extensionsRequired.includes('EXT_meshopt_compression'));
 const origin=scene.getObjectByName('GampoMarket_MetreOrigin');assert.ok(origin);
 assert.deepEqual(origin.position.toArray(),p.anchorWorld);
 assert.deepEqual(origin.scale.toArray(),[.001,.001,.001]);
});

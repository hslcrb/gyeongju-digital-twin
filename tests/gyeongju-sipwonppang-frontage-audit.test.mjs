import assert from 'node:assert/strict';
import {test} from 'node:test';
import {readFile} from 'node:fs/promises';
import {createHash} from 'node:crypto';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const root=new URL('../',import.meta.url);
const audit=JSON.parse(await readFile(new URL('data/gyeongju-sipwonppang-frontage-audit.json',root)));
const assets=process.env.SIPWON_AUDIT_PROJECT_ASSETS;
const basePath=assets?assets+'/'+audit.existingLayer:new URL('assets/'+audit.existingLayer,root);
const loader=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
const loaded=async p=>{const bytes=await readFile(p), data=await loader.parseAsync(Uint8Array.from(bytes).buffer,'');data.scene.updateMatrixWorld(true);return {scene:data.scene,bytes};};
const near=(a,b,eps)=>a.every((v,i)=>Math.abs(v-b[i])<=eps);
function tangent(lon,lat){return [(lon-129.211)*111320*Math.cos(35.832*Math.PI/180),(lat-35.832)*111132];}
function inRing([x,y],polygon){
 let inside=false;
 for(let i=0,j=polygon.length-1;i<polygon.length;j=i++){
  const [a,b]=polygon[i],[c,d]=polygon[j];
  if(((b>y)!==(d>y))&&(x<(c-a)*(y-b)/(d-b)+a))inside=!inside;
 }
 return inside;
}
test('Exact known address and explicit fail-closed recommendation; wrong branches are not substitutes',()=>{
 assert.equal(audit.candidateExactAddress,'포석로 1083 (황남동 278-1, 1층)');
 assert.equal(audit.separateBranchDoNotUse,'포석로 1076-1');
 assert.equal(audit.sources.publishedDate,'2026-07-22');
 assert.equal(audit.hostWay,1480372693);
 assert.equal(audit.adjacentAlleyWay,1480372812);
 assert.equal(audit.status,'hold-world-placement');
 assert.equal(audit.publishedWorldOverlayAllowed,false);
});
test('Same-address business pin falls outside the older selected polygon, while the real packed candidate is south',async()=>{
 const {bytes,scene}=await loaded(basePath);
 assert.equal(createHash('sha256').update(bytes).digest('hex'),audit.fixtureSourceSha256,
   'The current storefront fixture differs from the audited file; re-check which node owns the documented façade.');
 const host=scene.getObjectByName('shop_'+audit.existingPlaceID);
 assert.ok(host);
 assert.ok(near(host.position.toArray(),audit.fixtureRootGLTFTranslation,1e-7));
 assert.ok(near(host.quaternion.toArray(),audit.fixtureVisualYawQuaternion,1e-7));
 const p=audit.liveMapListingPinLonLat;
 const poly=audit.mappedBuildingRingLonLat;
 assert.equal(inRing(p,poly),false);
 const d=(p[1]-Math.max(...poly.map(c=>c[1])))*111132;
 assert.ok(d>5.50&&d<5.51);
 assert.ok(Math.abs(d-audit.listingNorthOfExistingFootprintM)<.0001);
 const xy=tangent(...p);
 const dy=xy[1]+host.position.z*1000;
 assert.ok(dy>13.15&&dy<13.17,dy);
 assert.ok(near(xy,audit.mapPinXYM,1e-7));
});
test('Gap and north side lane are measurable, but no mapped façade is justified by the pin alone',()=>{
 const alley=audit.nearAlleyWayLonLat;
 assert.ok(alley.length>=2);
 const pin=audit.liveMapListingPinLonLat;
 const delta=(Math.min(...alley.map(x=>x[1]))-pin[1])*111132;
 assert.ok(delta>5&&delta<9,delta);
 assert.ok(audit.requires.some(x=>x.includes('shop wall endpoints')));
 assert.ok(audit.requires.some(x=>x.includes('do not treat shop map pin')));
});

test('the held façade cannot become a registered runtime asset',async()=>{
 const cfg=await readFile(new URL('vite.config.ts',root),'utf8');
 assert.ok(!cfg.includes('gyeongju-sipwonppang-frontage-audit.json'));
 assert.ok(!/detail\([^;]*sipwon[^;]*overlay\.glb/i.test(cfg));
});

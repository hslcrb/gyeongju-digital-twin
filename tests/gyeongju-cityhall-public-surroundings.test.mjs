import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {join,resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
import {createHash} from 'node:crypto';
const root=resolve(process.env.CITYHALL_REPO??'.');
const mod=f=>pathToFileURL(join(root,'node_modules/three',f)).href;
const {Vector3,Raycaster,Box3}=await import(mod('build/three.module.js'));
const {GLTFLoader}=await import(mod('examples/jsm/loaders/GLTFLoader.js'));
const {MeshoptDecoder}=await import(mod('examples/jsm/libs/meshopt_decoder.module.js'));
const read=p=>readFile(new URL('../'+p,import.meta.url));
const [ref,scope,places]=await Promise.all(['data/gyeongju-cityhall-exterior.json','data/gyeongju-cityhall-public-surroundings.json','src/gyeongju-cityhall-exterior-place.json'].map(async p=>JSON.parse(await read(p))));
const s=ref.main,C=Math.cos(s.angle),S=Math.sin(s.angle);
function wp(x,y){return [(s.center[0]+C*x-S*y)/1000,-(s.center[1]+S*x+C*y)/1000];}
const model=await read('assets/gyeongju-cityhall-exterior.glb');
async function load(b){
 const g=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength),'');
 g.scene.updateMatrixWorld(true);return g;
}
function digest(scene){
 const v=new Vector3(),hash=createHash('sha256'),old=[];
 scene.traverse(o=>{if(o.isMesh&&!o.name.startsWith('PublicSurrounding'))old.push(o);});
 for(const o of old.sort((a,b)=>a.name.localeCompare(b.name))){
  const tri=[],p=o.geometry.attributes.position,idx=o.geometry.index;
  for(let i=0;i<(idx?.count??p.count);i+=3){
   const items=Array.from({length:3},(_,k)=>v.fromBufferAttribute(p,idx?.getX(i+k)??i+k)
    .applyMatrix4(o.matrixWorld).toArray().map(x=>Math.round(x*1e8)).join(':')).sort();
   tri.push(items.join(';'));
  }
  hash.update(o.name+'\n'+createHash('sha256').update(tri.sort().join('\n')).digest('hex')+'\n');
 }
 return [old.length,hash.digest('hex')];
}
test('build extends the existing unmodified 87 mesh campus, not a second shell',async()=>{
 const now=await load(model);
 const result=digest(now.scene);
 if(process.env.CITYHALL_BASELINE){
  const old=await load(await readFile(process.env.CITYHALL_BASELINE));
  console.log('baseline world geometry proof',digest(old.scene),result);
  assert.deepEqual(result,digest(old.scene));
 }
 assert.deepEqual(result,[87,'25c9336bcd38b07a00ccf1f231f824435b3a81034d1ff3ab9d36646d7b5af83a']);
 assert.ok(model.length<1_660_000,model.length);
 assert.ok(!now.parser.json.images?.length);
 assert.ok(now.parser.json.extensionsUsed.includes('EXT_meshopt_compression'));
 assert.match(scope.slogan,/^역사를 품은 도시, 미래를 담는 경주$/);
 const sign=now.scene.getObjectByName('PublicSurrounding_BrushSlogan');
 assert.ok(sign?.isMesh);
 const box=new Box3().setFromObject(sign,true).getSize(new Vector3()).multiplyScalar(1000);
 assert.ok(box.x>21&&box.x<22&&box.y>.69&&box.y<.81&&box.z>.16&&box.z<.36,box.toArray());
 for(const id of ['cityhall','cityhall-frontage','cityhall-public-parking'])assert.ok(places.some(p=>p.id===id));
 assert.ok(Math.abs(2*places[0].elevation-s.datum)<1e-5);
});
test('front parking sits on actual base DSM without crossing either existing road layer',async()=>{
 const [now,base,roadsA,roadsB]=await Promise.all([
  load(model),...['gyeongju.glb','road-network-central.glb','road-network-northeast.glb'].map(async name=>load(await readFile(join(root,'assets',name))))
 ]);
 const dsm=base.scene.getObjectByName('경주시_전역_·_Copernicus_DSM');
 const lot=now.scene.getObjectByName('PublicSurrounding_AsphaltExactGrade_Asphalt');
 assert.ok(dsm&&lot);
 const ray=new Raycaster(),dif=[],clearances=[];let road=0,paintOverlap=0;
 const marks=[];now.scene.traverse(o=>{if(o.isMesh&&/PublicSurrounding_(Parking|Internal|Blue|South|Grained)/.test(o.name))marks.push(o);});
 for(let ix=0;ix<12;ix++)for(let iy=0;iy<7;iy++){
  const [x,z]=wp(-38.7+6.21*ix,-63.5+5.37*iy);
  ray.set(new Vector3(x,1,z),new Vector3(0,-1,0));
  const y0=ray.intersectObject(dsm,true)[0]?.point.y,y1=ray.intersectObject(lot,true)[0]?.point.y;
  assert.ok(Number.isFinite(y0)&&Number.isFinite(y1),[ix,iy]);
  dif.push((y1-y0)*1000);
  const hosts=[roadsA,roadsB].flatMap(tile=>ray.intersectObject(tile.scene,true).filter(h=>h.object.name.startsWith('Surface_Public_Asphalt')));
  if(hosts.length){road++;clearances.push(Math.min(...hosts.map(h=>(h.point.y-y1)*1000)));if(ray.intersectObjects(marks,true).length)paintOverlap++;}
 }
 assert.ok(Math.min(...dif)>.022&&Math.max(...dif)<.045,[Math.min(...dif),Math.max(...dif)]);
 assert.ok(road>20);assert.equal(paintOverlap,0);assert.ok(Math.min(...clearances)>.34);
 console.log({parkingSurfaceSamples:dif.length,minAboveDsmM:Math.min(...dif),maxAboveDsmM:Math.max(...dif),retainedRoadSamples:road,minimumUnderlayToRoadM:Math.min(...clearances),paintOnRoadProbes:paintOverlap});
});

test('actual public lot supplies walk support, and only bollards are added to shell collisions',async()=>{
 const {createWalkSurfaces}=await import('../src/walk-surfaces.ts');
 const {isFlightSolid}=await import('../src/flight-solids.ts');
 const [view,base]=await Promise.all([load(model),load(await readFile(join(root,'assets','gyeongju.glb')))]);
 const dsm=base.scene.getObjectByName('경주시_전역_·_Copernicus_DSM');
 const ray=new Raycaster();
 const ground=(x,z)=>{ray.set(new Vector3(x,1,z),new Vector3(0,-1,0));return ray.intersectObject(dsm,true)[0]?.point.y};
 const terrain=createWalkSurfaces(ground);terrain.add(view.scene);
 const [x,z]=wp(-20,-55);
 assert.ok((terrain.sample(x,z).height-ground(x,z))*1000>.022);
 assert.equal(terrain.sample(x,z).grass,false);
 assert.ok(isFlightSolid(view.scene.getObjectByName('PublicSurrounding_ForecourtBollards_Bollard')));
 assert.ok(!isFlightSolid(view.scene.getObjectByName('PublicSurrounding_SouthPlantedBand_Lawn')));
});

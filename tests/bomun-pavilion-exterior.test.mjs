import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {Box3,Vector3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';

const read=(p)=>readFileSync(new URL('../'+p,import.meta.url));
const ref=JSON.parse(read('data/bomun-pavilion-exterior.json'));
const [place]=JSON.parse(read('src/bomun-pavilion-exterior-place.json'));
const ring=ref.primaryPondRing;
const EPS=1e-4;
test('visual anchor is mapped at the roof, source tourist pin remains separate, shore stays in 88 × 54 m join',()=>{
  const [lat,lon]=ref.roofVisualAnchor;
  const a=(lon-129.211)*111320*Math.cos(35.832*Math.PI/180),b=(lat-35.832)*111132;
  assert.ok(Math.abs(a-ref.projectedCenter[0])<EPS&&Math.abs(b-ref.projectedCenter[1])<EPS);
  assert.equal(place.id,'bomun-pavilion');
  assert.equal(place.lat,lat);assert.equal(place.lon,lon);
  assert.ok(Math.abs(place.elevation*2-ref.displayDatumMetres-2.4)<EPS);
  const [phi,lambda]=ref.officialPlacePin;
  const offset=Math.hypot((phi-lat)*111132,(lambda-lon)*111320*Math.cos(35.832*Math.PI/180));
  assert.ok(offset>17&&offset<21);
  assert.equal(ring.length,34);
  const area=.5*Math.abs(ring.reduce((s,[x,y],i)=>{const [a,b]=ring[(i+1)%ring.length];return s+x*b-y*a;},0));
  assert.ok(area>1100&&area<1450,`plausible footprint ${area} m²`);
  const [x0,y0,x1,y1]=ref.regionalJoinLocalMetres;
  assert.deepEqual([x1-x0,y1-y0],[88,54]);
  for(const [x,y] of ring) assert.ok(x>x0&&x<x1&&y>y0&&y<y1);
  assert.deepEqual(ref.primaryPondSourceTile,[18,225217,103083]);
});

const bytes=read('assets/bomun-pavilion-exterior.glb');
async function load(buffer){
  return (await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(buffer.buffer.slice(buffer.byteOffset,buffer.byteOffset+buffer.byteLength),'')).scene;
}
test('production GLB contains octagonal roof, one flat visible water skin, actual crown topology and no physical pond components',async()=>{
  assert.equal(bytes.readUInt32LE(0),0x46546c67);
  assert.equal(bytes.readUInt32LE(8),bytes.length);assert.ok(bytes.length<4_000_000);
  const world=await load(bytes);world.updateMatrixWorld(true);
  const bounds=new Box3().setFromObject(world,true),size=bounds.getSize(new Vector3()).multiplyScalar(1e3);
  assert.ok(Math.abs(size.x-88)<6&&Math.abs(size.z-54)<6);
  const n=(name)=>world.getObjectByName(name);
  const main=n('06_EightCurvedRoofFaces');
  assert.ok(main);
  const r=new Box3().setFromObject(main,true);
  const cx=(r.min.x+r.max.x)*500,cy=-(r.min.z+r.max.z)*500;
  assert.ok(Math.abs(cx-ref.projectedCenter[0])<.013&&Math.abs(cy-ref.projectedCenter[1])<.013);
  assert.ok(n('07_IndividualTiledSeams')&&n('09_HipRidges')&&n('10_TopTerracottaFinial'));
  const lake=n('11_PrimaryPond_DisplaySurface');assert.ok(lake);
  const water=new Box3().setFromObject(lake,true);
  assert.ok(Math.abs(water.max.y-water.min.y)<1e-7);
  assert.ok(Math.abs(water.min.y*1000-ref.displayDatumMetres+.84)<.01);
  const objectNames=[];world.traverse(x=>objectNames.push(x.name));
  assert.equal(objectNames.filter(k=>/^Spring_13_Tree_\d+_spring-cherry_FivePetalBlossoms$/.test(k)).length,6);
  assert.equal(objectNames.filter(k=>/^Spring_13_Tree_\d+_autumn-maple_PalmateLeaves$/.test(k)).length,6);
  assert.equal(objectNames.filter(k=>/^13_Tree_\d+_.+_Twig$/.test(k)).length,12);
  const bank=n('BomunScenicBankMesh'),mask=n('BomunDisplayOnlyWaterMask');
  assert.ok(bank&&mask);
  const join=new Box3().setFromObject(bank,true).union(new Box3().setFromObject(mask,true));
  const expected=ref.regionalCutKilometres;
  for(const [i,value] of [join.min.x,join.min.z,join.max.x,join.max.z].entries())assert.ok(Math.abs(value-expected[i])<.000009);
  const matNames={};
  world.traverse(x=>{
    if(x.isMesh&&x.material?.name)matNames[x.material.name]=x.material.color.toArray();
  });
  assert.ok(matNames.grass[1]>.17&&matNames.grass[0]<.2,'not the white glTF material fallback');
  assert.ok(matNames.cedar[0]>.15&&matNames.cedar[2]<.08,'brown visible material saved');
  assert.ok(matNames.water[0]<.10&&matNames.water[2]>.10,'blue green visual water');

  assert.ok(!objectNames.some(k=>/PreviewOnly|PreviewTree|Autumn_|collider|bathymetry|gardenPlan|entranceInfo/i.test(k)));
});

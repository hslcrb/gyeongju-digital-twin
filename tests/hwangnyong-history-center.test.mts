import {parseFixture} from './fixture-json.mts';
import {Mesh} from 'three';
import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {Box3,Vector3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const read=(p: string)=>readFileSync(new URL('../'+p,import.meta.url));
const ref=parseFixture<typeof import('../data/hwangnyong-history-center.json')>((read('data/hwangnyong-history-center.json')).toString('utf8'));
const [place]=parseFixture<typeof import('../src/hwangnyong-history-center-place.json')>((read('src/hwangnyong-history-center-place.json')).toString('utf8'));
const X_FAC=111320*Math.cos(35.832*Math.PI/180);
const zipped=(a:number[][],b:number[][])=>a.map((x,i)=>[x,b[i]] as const);
const epsilon=.014;

test('present-day named OSM L-shaped outline and rendered coordinate transform',()=>{
  assert.equal(ref.sourceWay,1421035189);assert.equal(ref.sourceWayVersion,1);
  assert.equal(ref.address,'경주시 임해로 64-19');
  assert.equal(ref.boundaryWgs84.length,6);
  for(const [[lon,lat],[u,v]] of zipped(ref.boundaryWgs84,ref.boundaryMetres)){
    assert.ok(Math.abs((lon-129.211)*X_FAC-ref.projectedCenter[0]-u)<1e-8);
    assert.ok(Math.abs((lat-35.832)*111132-ref.projectedCenter[1]-v)<1e-8);
  }
  const area=ref.boundaryMetres.reduce((acc,[x,y],i,poly)=>{
    const [X,Y]=poly[(i+1)%poly.length];
    return acc+x*Y-X*y;
  },0)*.5;
  assert.ok(Math.abs(area-2281.22693545)<.0001);
  assert.equal(place.id,'hwangnyong-history-center');
  assert.ok(Math.abs(place.elevation*2-ref.displayDatumMetres-5.1)<.00001);
});
test('compressed GLB retains the six mapped points, detailed extant facades, plaque and only the immediate apron', async()=>{
  const bytes=read('assets/hwangnyong-history-center.glb');
  assert.equal(bytes.readUInt32LE(0),0x46546c67);
  assert.equal(bytes.readUInt32LE(8),bytes.length);
  assert.ok(bytes.length<4_000_000,`expected compact GLB, got ${bytes.length}`);
  const buffer=bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.byteLength);
  const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(buffer,'');
  scene.updateMatrixWorld(true);
  const ob=(name: string)=>scene.getObjectByName(name);
  const shell=ob('01_OSM1421035189_ClosedFacadeEnvelope');
  assert.ok(shell);
  const B=new Box3().setFromObject(shell,true);const dims=B.getSize(new Vector3()).multiplyScalar(1000);
  assert.ok(Math.abs(dims.x-ref.runExtentsMetres[0])<epsilon&&Math.abs(dims.z-ref.runExtentsMetres[1])<epsilon);
  const shellPoints: number[][]=[];
  shell.traverse(o=>{
    if(!(o instanceof Mesh))return;
    const a=o.geometry.getAttribute('position');
    for(let i=0;i<a.count;i++){
      const v=new Vector3().fromBufferAttribute(a,i).applyMatrix4(o.matrixWorld);
      shellPoints.push([v.x*1000-ref.projectedCenter[0],-v.z*1000-ref.projectedCenter[1]]);
    }
  });
  for(const k of ref.boundaryMetres)assert.ok(shellPoints.some(p=>Math.hypot(p[0]-k[0],p[1]-k[1])<epsilon),`mapped vertex retained: ${k}`);
  assert.ok(ob('13_PhotographedEntrancePorch_Individual_Tile_Ribs'));
  assert.ok(ob('07_HighSouthwestTowerHall_CeramicFaces'));
  assert.ok(ob('08_SouthLowerConnection_HippedRaisedRidges'));
  assert.ok(ob('09_EastLongGallery_ExposedRafters'));
  assert.ok(ob('19_SouthGlassHallExternalCurtainWall'));
  assert.ok(ob('23_PlaqueKoreanLettersMesh'));
  const paving=ob('20_Immediate_Photographed_Paving');assert.ok(paving);
  const patch=new Box3().setFromObject(paving,true),size=patch.getSize(new Vector3()).multiplyScalar(1000);
  assert.ok(size.x<17.1&&size.z<19.0);
  let roofs=0;
  scene.traverse(o=>{
    assert.ok(!/preview|pagoda|nine.?storey|temple.?reconstruction|interior|exhibit|opening.?schedule/i.test(o.name),o.name);
    if(/Individual_Tile_Ribs$/.test(o.name))roofs++;
  });
  assert.equal(roofs,6);
});

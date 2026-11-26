import assert from 'node:assert/strict';
import {readFileSync,existsSync} from 'node:fs';
import {test} from 'node:test';
import {pathToFileURL} from 'node:url';
import {Box3,Vector3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';

const file=path=>new URL('../'+path,import.meta.url);

test('Geunhwa Middle School loads a separate photo-based exterior at the regional position',async()=>{
  const url=process.env.GEUNHWA_GLB ? pathToFileURL(process.env.GEUNHWA_GLB) : file('assets/geunhwa-middle-exterior.glb');
  assert.ok(existsSync(url),'photo-based facade GLB is missing');
  const data=readFileSync(url);
  assert.equal(data.readUInt32LE(8),data.length);
  assert.ok(data.length<450_000);
  const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder)
    .parseAsync(data.buffer.slice(data.byteOffset,data.byteOffset+data.byteLength),'');
  scene.updateMatrixWorld(true);
  const place=JSON.parse(readFileSync(file('src/education-exteriors.json'))).find(p=>p.id==='geunhwa-girls-middle');
  assert.equal(place.exteriorConfidence,'photo-based-facade-approximation');
  const bounds=new Box3().setFromObject(scene);
  assert.ok(bounds.containsPoint(new Vector3(place.xy[0]/1000,place.elevation/500,-place.xy[1]/1000)));
  assert.ok(bounds.getSize(new Vector3()).y>.017,'the upper facade and raised clock bay are present');
  const names=[];
  scene.traverse(o=>{if(o.isMesh) names.push(o.name);});
  for(const feature of ['RibbonWindows','ClockBay','TurquoiseBay','EntryCanopy','BrickPiers','RibbonTrim','ClockMasonryDetail','ForecourtEdge','ForecourtPlanting']){
    assert.ok(names.some(name=>name.includes(feature)),feature+' is missing');
  }
});

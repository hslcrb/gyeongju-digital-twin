import {parseFixture} from './fixture-json.mts';
import {Mesh} from 'three';
import assert from 'node:assert/strict';
import {readFileSync, existsSync} from 'node:fs';
import {test} from 'node:test';
import {Box3,Vector3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';

const file=(path:string)=>new URL('../'+path,import.meta.url);

test('eight mapped storefronts and venues load as one regional asset with separately frameable exterior geometry',async()=>{
  const url=file('assets/hwangridan-streetfronts.glb');
  assert.ok(existsSync(url),'photo-referenced storefronts GLB is missing');
  const data=readFileSync(url);
  assert.equal(data.readUInt32LE(8),data.length);
  assert.ok(data.length<1_400_000);
  const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder)
    .parseAsync(data.buffer.slice(data.byteOffset,data.byteOffset+data.byteLength),'');
  scene.updateMatrixWorld(true);
  const places=parseFixture<typeof import('../src/hwangridan-streetfronts-places.json')>(readFileSync(file('src/hwangridan-streetfronts-places.json')).toString('utf8'));
  assert.deepEqual(places.map(p=>p.id),['hwangnam-jjondeugi','gyeongju-sipwonppang','gabae-hyangju','olivee','no-words','hwangnam-jutaek','hwangnam-toad','premium-dance-studio']);
  assert.equal(new Set(places.map(p=>p.osm)).size,8);
  for(const place of places){
    const model=scene.getObjectByName(place.modelNode);
    assert.ok(model,'missing model: '+place.modelNode);
    const bounds=new Box3().setFromObject(model);
    const [x,n]=place.xy;
    assert.ok(Math.abs(bounds.getCenter(new Vector3()).x-x/1000)<.014);
    assert.ok(Math.abs(bounds.getCenter(new Vector3()).z+n/1000)<.014);
    assert.ok(bounds.getSize(new Vector3()).y>.0025);
    const namedMeshes: string[]=[];
    model.traverse(o=>{if((o instanceof Mesh))namedMeshes.push(o.name);});
    assert.ok(namedMeshes.some(n=>n.includes('Sign')));
    assert.ok(namedMeshes.some(n=>n.includes('Glass')));
    if(place.facadeFrame){
      assert.ok(place.positionSource.startsWith('https:'));
      assert.equal(place.facadeFrame.length,3);
      assert.ok(place.facadeFrame.every(v=>Number.isFinite(v)&&v>0));
    }
    const distinguishingParts:Record<string,string[]>={
      olivee:['GardenGate','GravelGrains','GatePanelSeam'],
      'no-words':['GridTile','EntryTransom','SecondFloorApron'],
      'hwangnam-jutaek':['VerticalStoreSign','OutdoorChair','RidgeCapping'],
      'hwangnam-toad':['MarqueeBulbs','PortalHeader','BambooStem'],
      'premium-dance-studio':['StudioSign','AcademySign','SecondLevelBand'],
    };
    for(const detail of distinguishingParts[place.id]??[])assert.ok(namedMeshes.some(n=>n.includes(detail)),detail);
    assert.ok(place.cut[0]<x/1000&&place.cut[2]>x/1000);
    assert.ok(place.cut[1]<-n/1000&&place.cut[3]>-n/1000);
  }
});


test('location-confirmed academy is visible as a schematic, not labeled photo-based',()=>{
  const places=parseFixture<typeof import('../src/hwangridan-streetfronts-places.json')>(readFileSync(file('src/hwangridan-streetfronts-places.json')).toString('utf8'));
  assert.ok(places.slice(3,7).every(p=>p.photo?.startsWith('https:')&&!p.approximate));
  const academy=places.find(p=>p.id==='premium-dance-studio');assert.ok(academy);
  assert.equal(academy.approximate,true);
  assert.match(academy.address,/중앙로29번길 4, 2층/);
  assert.match(academy.detail,/외관 사진 미확인/);
});

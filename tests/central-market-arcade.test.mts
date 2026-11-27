import {parseFixture} from './fixture-json.mts';
import {Mesh, type Object3DEventMap, Object3D} from 'three';
import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {Box3,Vector3,Raycaster} from 'three';
const read=(path:string)=>readFile(new URL('../'+path,import.meta.url));
async function open(path: string){
 const b=await read(path);
 const result=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder)
  .parseAsync(b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength),'');
 result.scene.updateMatrixWorld(true);
 return result;
}

test('north market keeps the public beam, covered arcade, recessed counters and an unobstructed entry gap',async()=>{
 const {scene,parser}=await open('assets/gyeongju-central-market-city.glb');
 const placement=parseFixture<typeof import('../data/gyeongju-central-market-placement.json')>((await read('data/gyeongju-central-market-placement.json')).toString('utf8'));
 const oldOrigins=[-.42965,.07705628871917725,-1.39645];
 assert.deepEqual(placement.staticGlbWorldOriginXYZ,oldOrigins);
 assert.deepEqual(placement.optionalProxyCutWorldXZ,[-.46113,-1.40388,-.39811,-1.3956]);
 assert.equal(placement.authoredPublicKioskModules,8);
 assert.equal(placement.countsAreRepresentative,true);
 assert.equal(placement.publicForecourtBenches,4);
 assert.ok(!parser.json.images?.length,'no downloaded sign/photo texture');
 const all:Mesh[]=[];scene.traverse(o=>{if((o instanceof Mesh))all.push(o)});
 assert.ok(all.length>=74&&all.length<85);
 const one=(prefix:string)=>{const o=all.find(o=>o.name.startsWith(prefix));assert.ok(o,prefix);return o;};
 const participants=['public_kiosk_lower_service_counter','public_low_platform_bench_slats',
  'public_kiosk_task_diffuser','zigzag_public_light_line','arcade_suspended_warm_diffuser','folded_covered_arcade_soffit',
  'public_night_market_visible_threshold_sign','중앙야시장','Visible_warm_header','English_explanatory_sign'];
 for(const n of participants)one(n);
 let energy=0;
 for(const n of ['public_kiosk_task_diffuser','zigzag_public_light_line','arcade_suspended_warm_diffuser'])
  for(const m of [one(n).material].flat()){if("emissiveIntensity" in m&&typeof m.emissiveIntensity==="number")energy+=m.emissiveIntensity;}
 assert.ok(energy>=2);
 const kiosks=one('public_kiosk_lower_service_counter');
 const world=(x: number,y: number,z: number)=>new Vector3(oldOrigins[0]+.001*x,oldOrigins[1]+.001*z,oldOrigins[2]-.001*y);
 const cast=new Raycaster();
 let booths=0;
 for(const x of [-26.6,-22.3,-17.9,5.7,11.25,17.25,23.15,28.1]){
  cast.set(world(x,2.9,5),new Vector3(0,-1,0));
  assert.ok(kiosks);if(cast.intersectObject(kiosks,false).length)booths++;
 }
 assert.equal(booths,8);
 const lowBarriers=all.filter(o=>/public_kiosk_lower|public_low_platform/.test(o.name));
 for(let x=-13;x<1.8;x+=.4)for(let y=2;y<5.75;y+=.15){
  cast.set(world(x,y,3),new Vector3(0,-1,0));
  assert.equal(cast.intersectObjects(lowBarriers,false).length,0,'entry gap '+x+'/'+y);
 }
 for(const n of ['public_kiosk_lower_service_counter','public_low_platform_bench_slats']){
  const b=new Box3().setFromObject(one(n),true);
  // These additions are under the existing roof, set back from the north rim.
  assert.ok(b.min.z>-.001*1402.5&&b.max.z<-.001*1397.7);
 }
});

test('public arcade and broad frontage expose two authored views on the same city GLB',async()=>{
 const views=parseFixture<typeof import('../src/gyeongju-central-market-place.json')>((await read('src/gyeongju-central-market-place.json')).toString('utf8'));
 assert.deepEqual(views.map(p=>p.id),['central-market','central-night-market-arcade']);
 assert.ok(views[0].eyeOffsetMetres[2]<-36&&views[0].minHorizontalFovDegrees>=69);
 assert.ok(views[1].eyeOffsetMetres[0]>=18&&views[1].eyeOffsetMetres[0]<20);
 assert.ok(Math.abs(views[1].eyeOffsetMetres[2])<2,'look along the arcade, not from across the roadway');
 assert.equal(views[1].frameNearMetres,.22);
});

test('the wider live camera has 27 clear sightlines to the north façade beyond surrounding city props',async()=>{
 const {scene}=await open('assets/city-detail.glb');
 const [view]=parseFixture<typeof import('../src/gyeongju-central-market-place.json')>((await read('src/gyeongju-central-market-place.json')).toString('utf8'));
 const p=parseFixture<typeof import('../data/gyeongju-central-market-placement.json')>((await read('data/gyeongju-central-market-placement.json')).toString('utf8'));
 const eye=new Vector3(...[view.xy[0],view.elevation*2,-view.xy[1]].map((v,i)=>(v+view.eyeOffsetMetres[i])*.001));
 const surroundings: Object3D<Object3DEventMap>[]=[];
 scene.traverse(o=>{if((o instanceof Mesh)&&/^(?:building-facades|flat-roofs|mapped-or-inferred-pitch)/.test(o.name))surroundings.push(o)});
 assert.ok(surroundings.length>=3);
 const ray=new Raycaster();
 for(const x of [-31,-24,-16,-8,0,8,16,24,31])for(const z of [2,5.8,8]){
  const point=new Vector3(p.staticGlbWorldOriginXYZ[0]+x*.001,p.staticGlbWorldOriginXYZ[1]+z*.001,p.staticGlbWorldOriginXYZ[2]-.0067);
  const d=point.sub(eye);ray.far=d.length()-.0012;
  ray.set(eye,d.normalize());
  assert.equal(ray.intersectObjects(surroundings,false).length,0,'foreground city blockage at '+x+'/'+z);
 }
});

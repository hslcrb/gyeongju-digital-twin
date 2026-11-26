import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {test} from 'node:test';
import {resolve} from 'node:path';
import {Box3,Raycaster,Vector3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const get=(p)=>new URL('../'+p,import.meta.url);
const regional=(file)=>process.env.BONGGIL_REGIONAL_ASSETS
  ?resolve(process.env.BONGGIL_REGIONAL_ASSETS,file):get('assets/'+file);
const D=JSON.parse(await readFile(get('data/bonggil-landward.odbl.json')));
const newScene=await load(get('assets/bonggil-landward-sandscape.glb')),region=await load(regional('gyeongju.glb'));
const find=(s,r)=>{const a=[];s.traverse(o=>{if(o.isMesh&&r.test(o.name))a.push(o)});return a};
const land=find(region,/Copernicus_DSM/),sea=find(region,/^동해_수평면$/),surface=find(newScene,/Sand_Surface|Herb_Surface/);
const ray=(objects,x,y)=>new Raycaster(new Vector3(x/1000,.15,-y/1000),new Vector3(0,-1,0),0,.4).intersectObjects(objects,false)[0]?.point.y*1000;
const inRing=([x,y],ring)=>{let t=false;for(let i=1;i<ring.length;i++){const [a,b]=ring[i-1],[c,d]=ring[i];if((b>y)!==(d>y)&&x<(c-a)*(y-b)/(d-b)+a)t=!t;}return t};
const within=(p,q)=>inRing(p,q.outer)&&q.holes.every(h=>!inRing(p,h));
const distance=([x,y],[[a,b],[c,d]])=>{const t=Math.max(0,Math.min(1,((x-a)*(c-a)+(y-b)*(d-b))/((c-a)**2+(d-b)**2)));return Math.hypot(x-a-(c-a)*t,y-b-(d-b)*t)};
const segments=arr=>arr.slice(1).map((q,i)=>[arr[i],q]);
const ground=Object.fromEntries(surface.map(o=>[o.name.includes('Sand_')?'sand':'grass',o]));
test('one landward sand patch and tiny backshore plot sit above the actual DSM, outside mapped development and coastline',()=>{
 assert.equal(D.beachWay,564995117);assert.equal(D.mainCoastWay,22493499);
 assert.equal(surface.length,2);assert.ok(land.length===1&&sea.length===1);
 assert.equal(find(newScene,/water|wave|bridge|access|path|coastline|East_Sea|Reference_only|DSM/i).length,0);
 let n=0,lift=0,shore=Infinity,above=Infinity,grass=0;
 for(const [k,items] of Object.entries({sand:D.sand,grass:D.grass}))for(const poly of items){
   const xs=poly.outer.map(a=>a[0]),ys=poly.outer.map(a=>a[1]),step=k==='sand'?1.5:.42;
   for(let x=Math.min(...xs)+.25;x<Math.max(...xs);x+=step)for(let y=Math.min(...ys)+.18;y<Math.max(...ys);y+=step){
     if(!within([x,y],poly))continue;
     if(Math.min(...segments(poly.outer).map(seg=>distance([x,y],seg)))<.011)continue;
     const t=ray([ground[k]],x,y),z=ray(land,x,y),p=ray(sea,x,y);assert.ok(Number.isFinite(t)&&Number.isFinite(z));
     assert.ok(t-z>.002&&t-z<.049,`exact DSM drape ${t-z}m`);
     assert.ok(Math.abs(p+.8000135)<.0003,'same source ocean plane under the land');
     assert.ok(D.roadAndBuildingGuard.every(g=>!within([x,y],g)),'no unrelated development');
     assert.ok(!Number.isFinite(ray([ground[k==='sand'?'grass':'sand']],x,y)));
     shore=Math.min(shore,...segments(D.referenceCoast).map(s=>distance([x,y],s)));above=Math.min(above,t-p);
     lift=Math.max(lift,t-z);n++;if(k==='grass')grass++;
   }
 }
 assert.ok(n>1000&&grass>50&&shore>=9.49&&above>=4);
 console.log(`dry ray pairs=${n} (grass ${grass}); farthest lift=${lift.toFixed(5)}m, min actual sea clearance=${above.toFixed(3)}m, shore reference min=${shore.toFixed(3)}m`);
});
test('all four decorative mesh groups stay local without colliding with existing offshore, pavilion or Gampo models',async()=>{
 const here=new Box3().setFromObject(newScene);
 assert.equal(find(newScene,/^Bonggil_/).length,4);
 for(const name of ['munmu-daewangam','igyeondae-pavilion-exterior-city','gampo-nature-coast','najeong-sand-fringe-city','oryu-pine-strips-city']){
   const obj=new Box3().setFromObject(await load(regional(name+'.glb')));
   assert.ok(!obj.intersectsBox(here),name);
 }
 const veg=find(newScene,/Folded_Leaf_Blades/)[0],rocks=find(newScene,/Small_Pebble_Volumes/)[0];
 assert.ok(veg.geometry.index.count>2200);assert.ok(rocks.geometry.index.count>7000);
 const v=new Vector3();
 for(const [m,key] of [[veg,'grass'],[rocks,'sand']]){
  const attr=m.geometry.attributes.position;
  for(let i=0;i<attr.count;i++){
   v.fromBufferAttribute(attr,i).applyMatrix4(m.matrixWorld);
   const p=[v.x*1000,-v.z*1000];assert.ok(D[key].some(g=>within(p,g)));
  }
 }
});
async function load(path){const b=await readFile(path);const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength),'');scene.updateMatrixWorld(true);return scene;}

import {fileURLToPath} from 'node:url';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {test} from 'node:test';
import {Box3,Raycaster,Vector3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const root=process.env.GAMPO_ASSETS??fileURLToPath(new URL('../assets',import.meta.url)),p=f=>new URL('../'+f,import.meta.url);
const D=JSON.parse(await readFile(p('data/gampo-yongoreum-plaza.odbl.json')));
const [plaza,gampo,nature]=await Promise.all([load(p('assets/gampo-yongoreum-plaza.glb')),load(root+'/gampo.glb'),load(root+'/gampo-nature-coast.glb')]);
const select=(s,re)=>{const a=[];s.traverse(o=>{if(o.isMesh&&re.test(o.name))a.push(o)});return a};
const plates=select(plaza,/^YongoreumPlaza_Paving_/),land=select(gampo,/절단한_DSM/),sea=select(gampo,/수심_없는/),built=select(gampo,/방파제|아스팔트/),natural=select(nature,/Terrain_GampoNature|RockShelf|수평면/);
const hit=(a,[x,y])=>new Raycaster(new Vector3(x/1000,.25,-y/1000),new Vector3(0,-1,0),0,.4).intersectObjects(a,false)[0];
const ring=([x,y],r)=>{let included=false;for(let k=1;k<r.length;k++){const [a,b]=r[k-1],[c,d]=r[k];if((b>y)!==(d>y)&&x<(c-a)*(y-b)/(d-b)+a)included=!included}return included};
const inside=(p,q)=>ring(p,q.outer)&&q.holes.every(h=>!ring(p,h));
const seg=r=>r.slice(1).map((p,i)=>[r[i],p]);
const minDist=([x,y],g)=>Math.min(...g.map(([[a,b],[c,d]])=>{const t=Math.max(0,Math.min(1,((x-a)*(c-a)+(y-b)*(d-b))/((c-a)**2+(d-b)**2)));return Math.hypot(x-(a+(c-a)*t),y-(b+(d-b)*t))}));
const shore=D.coast.flatMap(seg);
function sampleRGB(H){
 const c=H.object.geometry.attributes.color;
 return [0,1,2].map((column)=>[H.face.a,H.face.b,H.face.c].reduce((s,k,i)=>s+H.barycoord.getComponent(i)*c.getComponent(k,column),0));
}
test('five dry colors fit actual Gampo DSM and do not stand on sea, road or breakwater',()=>{
 assert.equal(plates.length,5);assert.equal(select(plaza,/./).length,6);assert.ok(land.length&&sea.length&&built.length);
 assert.equal(D.osmCoast,576373406);
 const all=D.base.flatMap(p=>p.outer),xs=all.map(p=>p[0]),ys=all.map(p=>p[1]);let count=0,high=0,minWater=Infinity,normal=0,coast=Infinity;
 for(let x=Math.min(...xs)+.19;x<Math.max(...xs);x+=1.07)for(let y=Math.min(...ys)+.23;y<Math.max(...ys);y+=1.07){
  const q=[x,y];if(!D.base.some(k=>inside(q,k)))continue;
  const a=hit(land,q),b=hit(plates,q);
  assert.ok(a&&b,JSON.stringify(q));assert.ok(!hit(built,q)&&!hit(natural,q));
  const depth=(b.point.y-a.point.y)*1000;assert.ok(depth>.003&&depth<.036,JSON.stringify({q,depth}));
  normal=Math.max(normal,a.normal.clone().normalize().angleTo(b.normal.clone().normalize()));
  assert.ok(D.guard.every(z=>!inside(q,z)));
  high=Math.max(high,depth);minWater=Math.min(minWater,a.point.y*1000);coast=Math.min(coast,minDist(q,shore));count++;
 }
 assert.ok(count>3200&&minWater>.20&&coast>15.4&&normal<.008,JSON.stringify({count,minWater,high,coast,normal}));
 console.log({pairedDryTerrain:count,maxDisplayLift:high,minimumHeightAboveExistingSea:minWater,minimumOSMCoastM:coast,maxNormalAngleRad:normal});
});
test('the boundary really matches source color; the five fields are actual vertex color treatment',()=>{
 let count=0,m=0;
 for(const P of D.base){
  for(const [[a,b],[c,d]] of seg(P.outer)){
   const l=Math.hypot(c-a,d-b);if(l<.24)continue;
   for(let i=1;i<9;i++){
    const u=i/9,q=[a+(c-a)*u-(d-b)/l*.036,b+(d-b)*u+(c-a)/l*.036];
    if(!inside(q,P))continue;
    const old=hit(land,q),newer=hit(plates,q);if(!old||!newer)continue;
    const k=sampleRGB(old),z=sampleRGB(newer);m=Math.max(m,...z.map((u,j)=>Math.abs(u-k[j])));count++;
   }
  }
 }
 const colours=new Set();
 for(const M of plates){
  const V=M.geometry.attributes.color,I=M.geometry.index;
  assert.ok(V.count>30&&I.count>60);
  const C=[...Array(V.count).keys()].map(i=>V.getX(i)-V.getZ(i));
  colours.add(Math.round(C.sort((a,b)=>a-b)[Math.floor(C.length*.5)]*100));
 }
 assert.ok(count>90&&m<.055&&colours.size===5,JSON.stringify({pairedColorRim:count,rgbDeviation:m,distinctColors:colours.size}));
 console.log({pairedColorRim:count,rgbDeviationNearVisibleTrim:m,distinctColors:colours.size});
});
test('existing lighthouse, market, Cheoksa and Najeong laid out elsewhere; no new cuts or sea',async()=>{
 const B=new Box3().setFromObject(plaza);
 for(const file of ['gampo-south-breakwater-lighthouse-city','gampo-public-market-exterior-city','cheoksa-north-rock','najeong-sand-fringe-city']){
     const m=await load(root+'/'+file+'.glb');assert.equal(B.intersectsBox(new Box3().setFromObject(m)),false,file);
 }
 const composition=await readFile(p('src/continuous-world.ts'),'utf8');
 assert.match(composition,/const yongoreumPlaza=layers\.get\('gampo-yongoreum-plaza\.glb'\);\s*if\(yongoreumPlaza\)yongoreumPlaza\.visible=has\('gampo'\);/);
 assert.equal(composition.split('\n').filter(line=>line.includes('yongoreumPlaza')).length,2);
});
test('land-side guard is grounded, no connection over canal or water',()=>{
 const parts=select(plaza,/^YongoreumPlaza_Dry_Canal_Railing$/);assert.equal(parts.length,1);
 const m=parts[0],G=m.geometry,P=G.attributes.position;assert.ok(P.count>210);
 const L=seg(D.rail);
 let touched=0,maxRise=0,minOsm=Infinity;
 for(let i=0;i<P.count;i++){
    const v=new Vector3().fromBufferAttribute(P,i).applyMatrix4(m.matrixWorld),q=[v.x*1000,-v.z*1000];
    const a=hit(land,q);assert.ok(a&&minDist(q,L)<.24&&D.guard.every(z=>!inside(q,z)));
    const h=(v.y-a.point.y)*1000;
    assert.ok(h>-.035&&h<1.19);
    if(Math.abs(h)<.035)touched++;
    maxRise=Math.max(maxRise,h);minOsm=Math.min(minOsm,minDist(q,shore));
 }
 assert.ok(touched>20&&maxRise>1.1&&minOsm>17);
 console.log({landRailLengthM:D.railLengthM,groundedSamples:touched,maximumRailRiseM:maxRise,nearestOSMCoastM:minOsm});
});
async function load(f){const b=await readFile(f),{scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength),'');scene.updateMatrixWorld(true);return scene;}

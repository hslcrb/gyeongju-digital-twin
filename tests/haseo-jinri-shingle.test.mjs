import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {test} from 'node:test';
import {resolve} from 'node:path';
import {Box3,Raycaster,Vector3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const get=f=>new URL('../'+f,import.meta.url);
const regional=f=>process.env.HASEO_REGIONAL_ASSETS?resolve(process.env.HASEO_REGIONAL_ASSETS,f):get('assets/'+f);
const D=JSON.parse(await readFile(get('data/haseo-jinri-shingle.odbl.json'))),L=await load(get('assets/haseo-jinri-shingle.glb')),R=await load(regional('gyeongju.glb'));
const sel=(s,r)=>{const a=[];s.traverse(o=>{if(o.isMesh&&r.test(o.name))a.push(o)});return a};
const beach=sel(L,/Dry_Shingle_Surface/),dsm=sel(R,/Copernicus_DSM/),sea=sel(R,/^동해_수평면$/);
const sphere=(xx,p)=>new Raycaster(new Vector3(p[0]/1000,.15,-p[1]/1000),new Vector3(0,-1,0),0,.4).intersectObjects(xx,false)[0]?.point.y*1000;
const within=([x,y],r)=>{let yes=false;for(let i=1;i<r.length;i++){const [a,b]=r[i-1],[c,d]=r[i];if((b>y)!==(d>y)&&x<(c-a)*(y-b)/(d-b)+a)yes=!yes;}return yes;};
const inside=(p,r)=>within(p,r.outer)&&r.holes.every(h=>!within(p,h));
const segs=r=>r.slice(1).map((q,i)=>[r[i],q]);
const dist=([x,y],[[a,b],[c,d]])=>{const t=Math.max(0,Math.min(1,((x-a)*(c-a)+(y-b)*(d-b))/((c-a)**2+(d-b)**2)));return Math.hypot(x-a-(c-a)*t,y-b-(d-b)*t);};
test('dry drape agrees with original DSM, excludes shore, river, ramp/roads and changes no water',()=>{
 assert.equal(D.coastWay,1322778692);assert.equal(D.streamWay,40049034);assert.equal(beach.length,1);
 assert.equal(sel(L,/^(?:.*(?:water|foam|wave|bridge|road|path|coastline)|Reference_only)/i).length,0);
 let n=0,inland=Infinity,river=Infinity,max=0,seaGap=Infinity;
 for(const p0 of D.sand){
  const xx=p0.outer.map(q=>q[0]),yy=p0.outer.map(q=>q[1]);
  for(let x=Math.min(...xx)+.19;x<Math.max(...xx);x+=1.97)for(let y=Math.min(...yy)+.35;y<Math.max(...yy);y+=1.97){
   const p=[x,y];if(!inside(p,p0)||Math.min(...segs(p0.outer).map(q=>dist(p,q)))<.012)continue;
   const base=sphere(dsm,p),dry=sphere(beach,p),oldSea=sphere(sea,p);
   assert.ok(Number.isFinite(dry)&&Number.isFinite(base));assert.ok(dry-base>.002&&dry-base<.057,`same dry base ${dry-base}m`);
   assert.ok(Math.abs(oldSea+.80001)<.0004);
   assert.ok(D.guardArea.every(g=>!inside(p,g)));
   inland=Math.min(inland,...D.referenceCoast.flatMap(segs).map(a=>dist(p,a)));
   river=Math.min(river,...D.referenceStream.flatMap(segs).map(a=>dist(p,a)));
   max=Math.max(max,dry-base);seaGap=Math.min(seaGap,dry-oldSea);n++;
  }
 }
 assert.ok(n>1700&&inland>24.45&&river>140&&seaGap>2);
 console.log(`${n} paired rays, max elevation change ${max.toFixed(5)}m, prior water clearance ${seaGap.toFixed(3)}m, shore ${inland.toFixed(3)}m, river ${river.toFixed(3)}m`);
});
test('514 independently closed pebbles and individually formed herb tufts remain inside photo-derived patterns',()=>{
 const rock=sel(L,/Rounded_Pebble_Shells/)[0],herbs=sel(L,/Folded_Leaf_Blades/)[0];assert.ok(rock&&herbs);
 const E=new Map(),g=rock.geometry,p=g.attributes.position,idx=g.index;
 const weld=new Map(),all=[];
 for(let i=0;i<p.count;i++){
  const key=[p.getX(i),p.getY(i),p.getZ(i)].map(v=>v.toFixed(9)).join(',');if(!weld.has(key))weld.set(key,weld.size);all.push(weld.get(key));
 }
 const parent=Array.from({length:weld.size},(_,i)=>i);
 const root=x=>parent[x]===x?x:parent[x]=root(parent[x]);
 for(let i=0;i<idx.count;i+=3){const a=all[idx.getX(i)],b=all[idx.getX(i+1)],c=all[idx.getX(i+2)];
   for(const [j,k] of [[a,b],[b,c],[c,a]]){const x=[j,k].sort((r,s)=>r-s).join(',');E.set(x,(E.get(x)??0)+1);parent[root(j)]=root(k);}
 }
 assert.ok([...E.values()].every(n=>n===2),'watertight shells');assert.equal(new Set(parent.map((_,i)=>root(i))).size,514);
 assert.equal(herbs.geometry.index.count,166*6*3*3);
 const v=new Vector3();
 for(const [m,ps] of [[rock,D.sand],[herbs,D.green]]){
  const xyz=m.geometry.attributes.position;
  for(let j=0;j<xyz.count;j++){
   v.fromBufferAttribute(xyz,j).applyMatrix4(m.matrixWorld);
   assert.ok(ps.some(p=>inside([v.x*1000,-v.z*1000],p)));
  }
 }
});
test('new layer bounding boxes do not touch any already-authored shore',async()=>{
 const here=new Box3().setFromObject(L);
 for(const n of ['yangnam-columnar-fan-city','gwanseong-pine-edge','oryu-pine-strips-city','jeonchon-pine-grove-city','bonggil-landward-sandscape','munmu-daewangam','gampo-nature-coast']){
  const others=new Box3().setFromObject(await load(regional(n+'.glb')));
  assert.ok(!here.intersectsBox(others),n);
 }
});
async function load(f){const b=await readFile(f);const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength),'');scene.updateMatrixWorld(true);return scene;}

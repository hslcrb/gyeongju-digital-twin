import {test} from 'node:test';
import a from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {Vector3} from 'three';
const path=(s)=>new URL('../'+s,import.meta.url);
const J=async path=>JSON.parse(await readFile(path));
const D=await J(path('data/bomun-north-shore.odbl.json'));
const [W0,S0,W1,S1]=D.cut;
const [CX0,CZ0,CX1,CZ1]=await J(path("src/bomun-north-shore-cut.json"));
async function load(p){const b=await readFile(p),{scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength),'');scene.updateMatrixWorld(true);return scene}
const [world, local]=await Promise.all([load(process.env.BOMUN_REGIONAL_GLB??path('assets/gyeongju.glb')),load(path('assets/bomun-north-shore.glb'))]);
const get=(p,re)=>{const o=[];p.traverse(n=>{if(n.isMesh&&re.test(n.name))o.push(n)});return o};
const regional=get(world,/Copernicus_DSM/),water=get(world,/수역_28419792/),inset=get(local,/./);
function field(nodes){
 const bins=new Map();const t=new Vector3(),NN=new Vector3();const s=5;
 for(const p of nodes){
  const g=p.geometry,v=g.attributes.position,n=g.attributes.normal,C=g.attributes.color,I=g.index;const arr=[];
  for(let j=0;j<(I?.count??v.count);j+=3){
   const idx=[0,1,2].map(k=>I?I.getX(j+k):j+k);const q=idx.map(k=>t.fromBufferAttribute(v,k).applyMatrix4(p.matrixWorld).toArray().map((x,j)=>x*(j===2?-1000:1000)));
   const xs=q.map(x=>x[0]),ys=q.map(x=>x[2]);const xl=Math.max(Math.min(...xs),W0-3),xu=Math.min(Math.max(...xs),W1+3),yl=Math.max(Math.min(...ys),S0-3),yu=Math.min(Math.max(...ys),S1+3);
   if(xl>xu||yl>yu)continue;
   const V=idx.map(k=>[...(C?[C.getX(k),C.getY(k),C.getZ(k)]:[0,0,0]),...(n?NN.fromBufferAttribute(n,k).toArray():[0,1,0])]);
   const [r,u,w]=q;const den=(u[0]-r[0])*(w[2]-r[2])-(u[2]-r[2])*(w[0]-r[0]);if(Math.abs(den)<1e-12)continue;
   const T=[r,u,w,1/den,V];
   for(let ix=Math.floor(xl/s);ix<=Math.floor(xu/s);ix++)for(let iy=Math.floor(yl/s);iy<=Math.floor(yu/s);iy++){
    const k=ix+'|'+iy,b=bins.get(k)??[];b.push(T);bins.set(k,b);
   }
  }
 }
 return(x,y)=>{
  const items=bins.get(Math.floor(x/s)+'|'+Math.floor(y/s))??[];
  for(const [r,u,w,k,Q] of items){
   const b=((x-r[0])*(w[2]-r[2])-(y-r[2])*(w[0]-r[0]))*k,c=((u[0]-r[0])*(y-r[2])-(u[2]-r[2])*(x-r[0]))*k,l=1-b-c;
   if(b<-.00028||c<-.00028||l<-.00028)continue;
   return [r[1]*l+u[1]*b+w[1]*c,...Q[0].map((n,i)=>n*l+Q[1][i]*b+Q[2][i]*c)];
  }
 };
}
const before=field(regional),after=field(inset),wet=field(water);
const ring=(x,y,a)=>{let b=false;for(let i=1;i<a.length;i++){const [p,q]=a[i-1],[r,s]=a[i];if((q>y)===(s>y))continue;if(x<(r-p)*(y-q)/(s-q)+p)b=!b}return b};
const inside=(x,y,p)=>ring(x,y,p.outer)&&p.holes.every(h=>!ring(x,y,h));
const allowed=(x,y,polys=D.allowed)=>polys.some(p=>inside(x,y,p));
test('replacement is original land colour and normal at every seam, exports only regional terrain',()=>{
 a.equal(inset.length,1);a.equal(inset[0].name,'Terrain_BomunNorthShore_Reconciled');a.ok(regional.length&&water.length);
 let n=0,seamZ=0,seamRGB=0,seamN=0;
 const check=(x,y)=>{
  const o=before(x,y),p=after(x,y);a.ok(o&&p,JSON.stringify({x,y}));
  seamZ=Math.max(seamZ,Math.abs(o[0]-p[0]));seamRGB=Math.max(seamRGB,...p.slice(1,4).map((v,i)=>Math.abs(v-o[i+1])));const A=new Vector3(...o.slice(4)).normalize(),B=new Vector3(...p.slice(4)).normalize();seamN=Math.max(seamN,A.angleTo(B));n++;
 };
 for(let x=CX0*1000;x<=CX1*1000;x+=.5){check(x,-CZ0*1000);check(x,-CZ1*1000)}
 for(let y=-CZ1*1000;y<=-CZ0*1000;y+=.5){check(CX0*1000,y);check(CX1*1000,y)}
 a.ok(seamZ<.001);a.ok(seamRGB<.00002);a.ok(seamN<.002);
 console.log({pairedEdges:n,seamZ,seamRGB,seamNormalRad:seamN});
});
test('only observed lake is lowered and the existing real plane becomes visible in a connected region',()=>{
 let samples=0,previousOccluded=0,reveal=0,outside=0,maxDrop=0;
 const valid=new Set(),seeds=[];
 for(let x=W0+.5;x<W1;x++)for(let y=S0+.5;y<S1;y++){
  const p=after(x,y),o=before(x,y),w=wet(x,y);
  a.ok(p&&o,'gap in rectangle');const delta=o[0]-p[0];
  a.ok(delta>-.001,JSON.stringify({x,y,delta}));maxDrop=Math.max(maxDrop,delta);
  if(!allowed(x,y)){
   a.ok(Math.abs(delta)<.004,JSON.stringify({x,y,delta}));outside++;
  }
  if(delta>.012){
   a.ok(w&&allowed(x,y,D.osm)&&allowed(x,y,D.photoWater),JSON.stringify({x,y,delta}));
   a.ok(Math.abs(w[0]-D.surfaceZ)<.0005);
  }
  if(w){
   if(o[0]>w[0]+.006)previousOccluded++;
   if(p[0]<w[0]-.006){
    const k=x+'|'+y;valid.add(k);if(o[0]>w[0]+.006)reveal++;else seeds.push([x,y]);
   }
  }
  samples++;
 }
 const q=[...seeds], seen=new Set(seeds.map(([x,y])=>x+'|'+y));
 for(let i=0;i<q.length;i++){
  const [x,y]=q[i];
  for(const [X,Y] of [[x-1,y],[x+1,y],[x,y-1],[x,y+1]]){
   const k=X+'|'+Y;
   if(!seen.has(k)&&valid.has(k)){seen.add(k);q.push([X,Y])}
  }
 }
 const disconnected=[...valid].filter(k=>!seen.has(k)).length;
 a.ok(reveal>12000&&previousOccluded>25000&&outside>1300,JSON.stringify({reveal,previousOccluded,outside}));
 a.ok(disconnected<Math.max(7,valid.size/180),JSON.stringify({disconnected,wets:valid.size}));a.ok(maxDrop<8.53);
 console.log({samples,previousOccluded,independentDryProtected:outside,reveal,connectedOld:seeds.length,disconnected,maxDrop});
});
test('success gating never mutates the old lake, and flight uses actual replacement terrain',async()=>{
 const composition=await readFile(path('src/continuous-world.ts'),'utf8');
 const main=await readFile(path('src/main.ts'),'utf8');
 const uses=composition.split('\n').filter(line=>line.includes("has('bomun-north-shore'"));
 a.deepEqual(uses.map(line=>line.trim()),["if(has('bomun-north-shore')&&terrain)cuts.push(bomunNorthShoreCut);"]);
 const offset=main.indexOf("if(spec.asset==='bomun-north-shore.glb')model.traverse");
 a.ok(offset>=0&&main.slice(offset,510+offset).includes("node.name!=='Terrain_BomunNorthShore_Reconciled'"));
 a.ok(D.dryB18Clearance>16);
 a.match(inset[0].name,/^terrain[/_ -]/i);
});

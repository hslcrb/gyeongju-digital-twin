import {fileURLToPath} from 'node:url';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {test} from 'node:test';
import {Box3,Raycaster,Vector3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const root=process.env.CHEOKSA_REGIONAL_ASSETS??fileURLToPath(new URL('../assets',import.meta.url)),get=f=>new URL('../'+f,import.meta.url);
const D=JSON.parse(await readFile(get('data/cheoksa-north-rock.odbl.json')));
const [L,R,S]=await Promise.all([load(get('assets/cheoksa-north-rock.glb')),load(root+'/gampo.glb'),load(root+'/gampo-nature-coast.glb')]);
const sel=(s,r)=>{const a=[];s.traverse(o=>{if(o.isMesh&&r.test(o.name))a.push(o)});return a};
const presentBuilt=sel(R,/방파제_·|아스팔트_폐합/);
const land=sel(R,/절단한_DSM/),sea=sel(R,/^동해_·_수심_없는/),rock=sel(L,/CheoksaNorth_Exposed_Rock_/),detail=sel(S,/Terrain_GampoNature|RockGrotto|BeachWet|BeachDry|수평면/);
const hit=(a,[x,y],dn=true)=>new Raycaster(new Vector3(x/1000,dn?.25:-.02,-y/1000),new Vector3(0,dn?-1:1,0),0,.4).intersectObjects(a,false)[0];
const ray=(a,q,dn=true)=>hit(a,q,dn)?.point.y*1000;
const ring=([x,y],q)=>{let hit=false;for(let i=1;i<q.length;i++){const [a,b]=q[i-1],[c,d]=q[i];if((b>y)!==(d>y)&&x<(c-a)*(y-b)/(d-b)+a)hit=!hit;}return hit;};
const within=(p,r)=>ring(p,r.outer)&&r.holes.every(h=>!ring(p,h));
const seg=r=>r.slice(1).map((p,i)=>[r[i],p]);
const dist=([x,y],[[a,b],[c,d]])=>{const t=Math.max(0,Math.min(1,((x-a)*(c-a)+(y-b)*(d-b))/((c-a)**2+(d-b)**2)));return Math.hypot(x-a-(c-a)*t,y-b-(d-b)*t);};
test('three exposed exterior patches rest on unchanged regional land and clear existing natural cuts and harbor buffers',()=>{
 assert.equal(D.coastWay,576409437);assert.deepEqual(D.breakwaterWays,[1499209907,1499209916]);assert.equal(rock.length,3);
 assert.equal(sel(L,/water|^sea|dock|road|foot|breakwater|bridge|DSM|reference/i).length,0);
 let n=0,relief=0,seaGap=Infinity,coast=Infinity,gampo=Infinity,guard=Infinity;
 for(const row of D.rocks){
  const ob=rock.find(o=>o.name.endsWith('_'+row.id)),p=row.ring;
  assert.ok(ob);
  const xx=p.outer.map(q=>q[0]),yy=p.outer.map(q=>q[1]);
  for(let x=Math.min(...xx)+.08;x<Math.max(...xx);x+=.458)for(let y=Math.min(...yy)+.13;y<Math.max(...yy);y+=.458){
   const q=[x,y];if(!within(q,p)||Math.min(...seg(p.outer).map(s=>dist(q,s)))<.013)continue;
   const top=ray([ob],q),base=ray(land,q),closed=ray([ob],q,false),wat=ray(sea,q);
   assert.ok(Number.isFinite(top)&&Number.isFinite(base)&&Number.isFinite(closed));
   assert.ok(top-base>.022&&top-base<row.displayReliefM+.08,'actual foot to visible surface relation');
   assert.ok(Math.abs(base-closed-.36)<.009,'fully closed underside intersects original DSM');
   assert.ok((!Number.isFinite(wat)||Math.abs(wat)<.001)&&D.guardArea.every(g=>!within(q,g)));
   assert.ok(!Number.isFinite(ray(detail,q))&&!within(q,D.sourceRectAvoid));
   assert.ok(!Number.isFinite(ray(presentBuilt,q)));
   assert.ok(rock.filter(o=>o!==ob).every(o=>!Number.isFinite(ray([o],q))));
   relief=Math.max(relief,top-base);seaGap=Math.min(seaGap,base);
   gampo=Math.min(gampo,...seg(D.sourceRectAvoid.outer).map(s=>dist(q,s)));
   coast=Math.min(coast,...D.referenceCoast.flatMap(seg).map(s=>dist(q,s)));
   guard=Math.min(guard,...D.guardArea.flatMap(q=>seg(q.outer)).map(s=>dist(q,s)));n++;
  }
 }
 assert.ok(n>535&&relief<1.10&&coast>6.30&&gampo>118&&guard>6.80&&seaGap>2.5,`${n}, ${relief}, ${coast}, ${gampo}, ${guard}, ${seaGap}`);
 console.log(`${n} dry terrain paired rays, max relief ${relief.toFixed(3)}m, water clearance ${seaGap.toFixed(3)}m, coastline ${coast.toFixed(3)}m, Gampo cliff cut ${gampo.toFixed(3)}m, nearest infrastructure guard ${guard.toFixed(3)}m`);
});
test('the grounded mineral transition adds no shoreline or existing developed overlap',()=>{
 const a=sel(L,/Mineral_Apron/);assert.equal(a.length,1);
 const p=D.apron,xx=p.outer.map(q=>q[0]),yy=p.outer.map(q=>q[1]);let n=0,top=0,g=Infinity;
 for(let x=Math.min(...xx)+.22;x<Math.max(...xx);x+=.83)for(let y=Math.min(...yy)+.37;y<Math.max(...yy);y+=.83){
   const q=[x,y];if(!within(q,p)||Math.min(...seg(p.outer).map(s=>dist(q,s)))<.014)continue;
   const v=ray(a,q)-ray(land,q);assert.ok(v>.003&&v<.034);
   assert.ok(!within(q,D.sourceRectAvoid)&&D.guardArea.every(s=>!within(q,s)));
   assert.ok(!Number.isFinite(ray(detail,q)));
   g=Math.min(g,...D.guardArea.flatMap(s=>seg(s.outer)).map(s=>dist(q,s)));top=Math.max(top,v);n++;
 }
 assert.ok(n>335&&g>.60);
 console.log(`${n} apron rays, relief ${top.toFixed(5)}m, near infrastructure guard ${g.toFixed(3)}m`);
});
test('all three rock bodies are watertight closed triangle surfaces',()=>{
 for(const m of rock){
  const g=m.geometry,pos=g.attributes.position,idx=g.index,lookup=new Map(),weld=[];
  for(let i=0;i<pos.count;i++){const key=[pos.getX(i),pos.getY(i),pos.getZ(i)].map(x=>x.toFixed(9)).join(',');if(!lookup.has(key))lookup.set(key,lookup.size);weld.push(lookup.get(key));}
  const E=new Map();
  for(let i=0;i<idx.count;i+=3){
   const [a,b,c]=[weld[idx.getX(i)],weld[idx.getX(i+1)],weld[idx.getX(i+2)]];
   assert.equal(new Set([a,b,c]).size,3);
   for(const [u,v] of [[a,b],[b,c],[c,a]]){const k=[u,v].sort((x,y)=>x-y).join(',');E.set(k,(E.get(k)??0)+1);}
  }
  assert.ok([...E.values()].every(a=>a===2),m.name);
 }
});
test('current public cave, shoreline pines, rocky lighthouse and nearby beach models have independent extents',async()=>{
 const box=new Box3().setFromObject(L);
 for(const n of ['gampo-yonggul-exterior-city','jeonchon-pine-grove-city','najeong-sand-fringe-city','oryu-pine-strips-city','gampo-south-breakwater-lighthouse-city','songdaemal-lighthouse-exterior','jeonchon-outer-rock-exposure']){
  assert.ok(!new Box3().setFromObject(await load(root+'/'+n+'.glb')).intersectsBox(box),n);
 }
});
async function load(p){const b=await readFile(p);const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength),'');scene.updateMatrixWorld(true);return scene;}

test('rim RGB and interpolated normals actually match the old Gampo mesh',()=>{
 const p=D.apron,apron=sel(L,/Mineral_Apron/);let n=0,dc=0,dn=0;
 for(const [a,b] of seg(p.outer)){
  const [x0,y0]=a,[x1,y1]=b;
  for(let i=1;i<8;i++){
   const t=i/8;const dx=x1-x0,dy=y1-y0,l=Math.hypot(dx,dy);if(l<.28)continue;
   const q=[x0+t*dx-dy/l*.028,y0+t*dy+dx/l*.028];if(!within(q,p))continue;
   const R=hit(land,q),N=hit(apron,q);if(!R||!N)continue;
   const C=(h)=>{const v=h.object.geometry.attributes.color;return [0,1,2].map(j=>[h.face.a,h.face.b,h.face.c].reduce((s,k,i)=>s+h.barycoord.getComponent(i)*v.getComponent(k,j),0))};
   dc=Math.max(dc,...C(R).map((x,i)=>Math.abs(x-C(N)[i])));
   dn=Math.max(dn,R.normal.clone().normalize().angleTo(N.normal.clone().normalize()));
   n++;
  }
 }
 assert.ok(n>40&&dc<.007&&dn<.032,JSON.stringify({rimSamples:n,maximumRGBError:dc,maximumAngleRad:dn}));
 console.log({rimSamples:n,maximumRGBError:dc,maximumAngleRad:dn});
});
test('successful Gampo ground is a prerequisite; no new cuts',async()=>{
 const composition=await readFile(get('src/continuous-world.ts'),'utf8');
 assert.match(composition,/const cheoksa=layers\.get\('cheoksa-north-rock\.glb'\);\s*if\(cheoksa\)cheoksa\.visible=has\('gampo'\);/);
 assert.equal(composition.split('\n').filter(line=>line.includes('cheoksa')).length,2);
});

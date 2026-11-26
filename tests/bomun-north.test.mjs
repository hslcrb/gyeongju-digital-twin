import {fileURLToPath} from 'node:url';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {test} from 'node:test';
import {Raycaster,Vector3,Matrix4,BufferGeometry,Float32BufferAttribute,Mesh,MeshBasicMaterial,DoubleSide,Box3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const get=(f)=>new URL('../'+f,import.meta.url),D=JSON.parse(await readFile(get('data/bomun-north.odbl.json')));
const [local,region]=await Promise.all([load(get('assets/bomun-north-verge.glb')),load(process.env.BOMUN_REGIONAL_GLB??get('assets/gyeongju.glb'))]);
const find=(scene,re)=>{const a=[];scene.traverse(o=>{if(o.isMesh&&re.test(o.name))a.push(o)});return a};
const root=find(local,/^BomunNorth_Verified_Dry_Verge_\d+$/);
const crop=(nodes)=>{
 const v=new Vector3(),chunks=[];
 for(const o of nodes){
  const b=o.geometry.attributes.position,I=o.geometry.index,xyz=[];
  for(let i=0,count=I?.count??b.count;i<count;i+=3){
   const p=[0,1,2].map(k=>v.fromBufferAttribute(b,I?I.getX(i+k):i+k).applyMatrix4(o.matrixWorld).toArray());
   if(p.every(a=>a[0]<6.05)||p.every(a=>a[0]>6.19)||p.every(a=>a[2]<-1.91)||p.every(a=>a[2]>-1.74))continue;
   xyz.push(...p.flat());
  }
  if(xyz.length){const g=new BufferGeometry();g.setAttribute('position',new Float32BufferAttribute(xyz,3));chunks.push(new Mesh(g,new MeshBasicMaterial({side:DoubleSide})))}
 }
 return chunks;
};
const dsm=crop(find(region,/Copernicus_DSM/)),water=crop(find(region,/수역_28419792/)),sourceFoot=find(region,/^footway$/),originalFoot=crop(sourceFoot);

const ray=(a,[x,y],down=true)=>new Raycaster(new Vector3(x/1000,down?.55:0,-y/1000),new Vector3(0,down?-1:1,0),0,1).intersectObjects(a,false)[0]?.point.y*1000;
const inRing=([x,y],ring)=>{let t=false;for(let i=1;i<ring.length;i++){const [a,b]=ring[i-1],[c,d]=ring[i];if((b>y)!==(d>y)&&x<(c-a)*(y-b)/(d-b)+a)t=!t}return t};
const within=(p,q)=>inRing(p,q.outer)&&q.holes.every(h=>!inRing(p,h));
const distance=([x,y],[[a,b],[c,d]])=>{const t=Math.max(0,Math.min(1,((x-a)*(c-a)+(y-b)*(d-b))/((c-a)**2+(d-b)**2)));return Math.hypot(x-a-(c-a)*t,y-b-(d-b)*t)};
const metrics=JSON.parse(await readFile(get('data/bomun-north-metrics.json')));
const ignoreNaN=(m)=>Number.isNaN(m)||m===undefined;
test('only three dry grass pockets; unchanged OSM and original city footway, lake and bridge',()=>{
 assert.deepEqual(D.osmWays,[28419792,441854114,1501239476]); assert.equal(root.length,3);
 assert.ok(dsm.length&&water.length&&sourceFoot.length);
 assert.deepEqual(find(local,/수역|water|bridge|carriageway|Reference_only|Copernicus_DSM|footway/i),[]);
 const blades=find(local,/Folded_Grass_Blades/); assert.equal(blades.length,1); assert.ok(metrics.bladeTufts>180);
 let n=0,minGuard=Infinity,maxRise=0,minLakeH=Infinity;
 const allProtect=[...D.protect,...D.lake];
 const guardEdges=allProtect.flatMap(q=>[q.outer,...q.holes].flatMap(r=>r.slice(1).map((p,i)=>[r[i],p])));
 for(const m of [...root,...blades]){
  const isblade=m===blades[0],a=m.geometry.attributes.position;
  for(let i=0;i<a.count;i+=isblade?5:1){
   const v=new Vector3().fromBufferAttribute(a,i).applyMatrix4(m.matrixWorld),p=[v.x*1000,-v.z*1000],h=v.y*1000,g=ray(dsm,p);
   assert.ok(Number.isFinite(g));assert.ok(ignoreNaN(ray(water,p)),'no water overlap');assert.ok(ignoreNaN(ray(originalFoot,p)),'no original footway mesh overlap');
   assert.ok(allProtect.every(q=>!within(p,q)));
   minLakeH=Math.min(minLakeH,h-195.49560546875);
   if(!isblade){assert.ok(h-g>=.003&&h-g<.062,JSON.stringify([p,h,g,h-g]));maxRise=Math.max(maxRise,h-g)}
   minGuard=Math.min(minGuard,...guardEdges.map(q=>distance(p,q)));
   n++;
  }
 }
 assert.ok(n>1000&&minLakeH>6&&minGuard>.01);
 console.log({pairedTerrainRays:n,maximumGrassTerrainLiftDisplayM:maxRise,minimumWaterPlaneHeightDisplayM:minLakeH,minimumGuardM:minGuard});
});
test('low- and high-detail foliage transform including positions and roots are identical, leaf geometry smaller',()=>{
 const hi=find(local,/^BomunNorthCanopyNear_/),lo=find(local,/^BomunNorthCanopyFar_/);
 assert.ok(hi.length>2);assert.equal(hi.length,lo.length);
 let n=0;
 for(const h of hi){
  const l=lo.find(o=>o.name===h.name.replace('Near','Far'));assert.ok(l,h.name);
  assert.deepEqual(l.matrixWorld.elements,h.matrixWorld.elements);
  if(h.isInstancedMesh){assert.equal(h.count,l.count);assert.deepEqual(h.instanceMatrix.array,l.instanceMatrix.array)}
  assert.ok(h.geometry.index.count>=l.geometry.index.count*6);
  for(let i=0;i<(h.isInstancedMesh?h.count:1);i++){
   const m=new Matrix4();if(h.isInstancedMesh)h.getMatrixAt(i,m);
   const v=new Vector3().setFromMatrixPosition(m).applyMatrix4(h.matrixWorld),p=[v.x*1000,-v.z*1000];
   assert.ok(D.tree.some(q=>within(p,q)));assert.ok(D.protect.every(q=>!within(p,q)));assert.ok(ignoreNaN(ray(water,p)));assert.ok(ignoreNaN(ray(originalFoot,p)));
   const gap=v.y*1000-ray(dsm,p);assert.ok(gap<-.073&&gap>-.078,JSON.stringify({gap,p}));n++;
  }
 }
 assert.equal(n,metrics.trees.length);assert.ok(metrics.guardMinimum>=.3499);
 console.log({pairedRoots:n,pairedBatches:hi.length,minimumCanopyGuardM:metrics.guardMinimum});
});
test('mapped coverage and safety-gated integration remain narrow and additive',async()=>{
 const mask=JSON.parse(await readFile(get('src/bomun-north-forest-footprints.json')));assert.deepEqual(mask,D.tree);
 assert.ok(metrics.treeArea>400&&metrics.treeArea<440);assert.ok(metrics.grassArea>60&&metrics.grassArea<65);
 const main=await readFile(get('src/main.ts'),'utf8');
 const composition=await readFile(get('src/continuous-world.ts'),'utf8');
 assert.match(main,/if\(mounted.has\('bomun-north-verge\.glb'\)\)\{\s*forest\.setLocalPlantingPolygons\('bomun-north',/);
 assert.match(main,/if\(spec.asset==='bomun-north-verge\.glb'&&forest\)\{\s*forest\.setLocalPlantingPolygons\('bomun-north',/);
 assert.ok(!composition.includes('bomun-north-verge'),'the new ground does not cut old terrain or water');

});
async function load(path){const b=await readFile(path);const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength),'');scene.updateMatrixWorld(true);return scene;}

test('five previously shipped Bomun assets are spatially disjoint',async()=>{
 const bounds=(scene)=>new Box3().setFromObject(scene);
 const here=bounds(local);assert.ok(here.max.x-here.min.x<.055&&here.max.z-here.min.z<.080);
 const inputs=['bomun-woodland.glb','bomun-mulneoul.glb','bomun-stage-exterior.glb','bomun-pavilion-exterior.glb','bomun-donggungwon-exterior.glb'];
 const root=process.env.BOMUN_ASSETS_DIR??fileURLToPath(new URL('../assets',import.meta.url));
 const by=await Promise.all(inputs.map(x=>load(root+'/'+x)));
 const gaps=by.map(scene=>{const b=bounds(scene);return Math.hypot(Math.max(0,here.min.x-b.max.x,b.min.x-here.max.x),Math.max(0,here.min.z-b.max.z,b.min.z-here.max.z))*1000});
 assert.ok(Math.min(...gaps)>120,JSON.stringify(gaps));console.log('Nearby old mesh AABB gaps: '+inputs.map((x,i)=>x+'='+gaps[i].toFixed(1)+'m').join(', '));
});

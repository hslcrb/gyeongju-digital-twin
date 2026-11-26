import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {test} from 'node:test';
import {Raycaster,Vector3,Matrix4} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const get=(f)=>new URL('../'+f,import.meta.url),D=JSON.parse(await readFile(get('data/bomun-woodland.odbl.json')));
const [local,region]=await Promise.all([load(get('assets/bomun-woodland.glb')),load(process.env.BOMUN_REGIONAL_GLB??get('assets/gyeongju.glb'))]);
const find=(scene,re)=>{const a=[];scene.traverse(o=>{if(o.isMesh&&re.test(o.name))a.push(o)});return a};
const root=find(local,/^BomunWoodland_Trail_OSM_441854115$/);
const dsm=find(region,/Copernicus_DSM/),water=find(region,/수역_28419792/),originalFoot=find(region,/^footway$/);
const ray=(a,[x,y],down=true)=>new Raycaster(new Vector3(x/1000,down?.55:0,-y/1000),new Vector3(0,down?-1:1,0),0,1).intersectObjects(a,false)[0]?.point.y*1000;
const inRing=([x,y],ring)=>{let t=false;for(let i=1;i<ring.length;i++){const [a,b]=ring[i-1],[c,d]=ring[i];if((b>y)!==(d>y)&&x<(c-a)*(y-b)/(d-b)+a)t=!t}return t};
const within=(p,q)=>inRing(p,q.outer)&&q.holes.every(h=>!inRing(p,h));
const distance=([x,y],[[a,b],[c,d]])=>{const t=Math.max(0,Math.min(1,((x-a)*(c-a)+(y-b)*(d-b))/((c-a)**2+(d-b)**2)));return Math.hypot(x-a-(c-a)*t,y-b-(d-b)*t)};
test('existing mapped promenade retains exact dry DSM ground, width and clearance',()=>{
 assert.equal(D.osmPath,441854115);assert.equal(D.osmLake,28419792);
 assert.equal(root.length,1);assert.ok(dsm.length&&water.length&&originalFoot.length);
 assert.equal(find(local,/수역|water|bridge|carriageway|검수용|Copernicus_DSM/i).length,0);
 let n=0,lateral=0,roadMin=Infinity,worst=0;
 const roads=Object.values(D.roadReference).flatMap(r=>r.slice(1).map((p,i)=>[r[i],p]));
 for(let i=1;i<D.path.length;i++){
   const [a,b]=D.path[i-1],[c,d]=D.path[i],len=Math.hypot(c-a,d-b);
   if(len>4){
     const cx=(a+c)/2,cy=(b+d)/2,nx=-(d-b)/len,ny=(c-a)/len;
     for(const sign of [-1,1]){
       assert.ok(Number.isFinite(ray(root,[cx+nx*sign*1.06,cy+ny*sign*1.06])));
       assert.ok(!Number.isFinite(ray(root,[cx+nx*sign*1.32,cy+ny*sign*1.32])));
       lateral++;
     }
   }
   for(let u=.3;u<len-.3;u+=1){
     const t=u/len,p=[a+(c-a)*t,b+(d-b)*t],top=ray(root,p),floor=ray(root,p,false),g=ray(dsm,p);
     assert.ok(Number.isFinite(top)&&Number.isFinite(floor)&&Number.isFinite(g));
     assert.ok(Math.abs(top-g-.105)<.003,'direct terrain seam');
     assert.ok(floor-g>-.138&&floor-g<-.122,'closed ground seam');
     assert.ok(!Number.isFinite(ray(water,p))&&!Number.isFinite(ray(originalFoot,p)),'do not overwrite old water or any present pedestrian mesh');
     assert.ok(D.localWaterOutline.every(poly=>!within(p,poly)));
     roadMin=Math.min(roadMin,...roads.map(seg=>distance(p,seg)));
     worst=Math.max(worst,top-g);n++;
   }
 }
 assert.ok(n>185&&lateral>=14&&roadMin>19);
 console.log(`dry ray samples=${n}; closest mapped carriageway center=${roadMin.toFixed(3)}m; maximum raised surfacing=${worst.toFixed(4)}m`);
});
test('precise path/road/lake exclusions and identical near/far roots',async()=>{
 const high=find(local,/^BomunWoodlandPineNear_/),low=find(local,/^BomunWoodlandPineFar_/);assert.equal(high.length,16);assert.equal(low.length,16);
 let count=0;
 for(const n of high){const f=low.find(q=>q.name===n.name.replace('Near_','Far_'));assert.ok(f);assert.deepEqual(n.matrixWorld.elements,f.matrixWorld.elements);
    if(n.isInstancedMesh){assert.deepEqual(n.instanceMatrix.array,f.instanceMatrix.array);assert.equal(n.count,f.count)}
    assert.ok(n.geometry.index.count>f.geometry.index.count*7);
    for(let i=0;i<(n.count&&n.isInstancedMesh?n.count:1);i++){
      let m=new Matrix4();if(n.isInstancedMesh)n.getMatrixAt(i,m);
      const o=new Vector3().setFromMatrixPosition(m).applyMatrix4(n.matrixWorld);const p=[o.x*1000,-o.z*1000];
      assert.ok(Object.values(D.woodland).some(q=>within(p,q)));
      assert.ok(!within(p,D.pathSurface)&&D.localWaterOutline.every(q=>!within(p,q)));
      assert.ok(Math.abs(o.y*1000-ray(dsm,p)+.12)<.006);
      count++;
    }
 }
 assert.equal(count,22);
 const mask=JSON.parse(await readFile(get('src/bomun-woodland-forest-footprints.json')));assert.deepEqual(mask,Object.values(D.woodland));
});
async function load(path){const b=await readFile(path);const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength),'');scene.updateMatrixWorld(true);return scene;}

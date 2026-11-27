/** Exact orphan bridge side faces whose own regional pavement is clipped beneath Gampo. */
import {createHash} from 'node:crypto';
import {readFileSync,writeFileSync} from 'node:fs';
import {join} from 'node:path';
import assert from 'node:assert/strict';
import {Mesh,Vector3,Raycaster} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';

const [assets,out]=process.argv.slice(2);
if(!assets||!out)throw Error('usage: node scripts/prove-gampo-central-edge.mts assets proof.json');
const sha=(bytes:Buffer)=>createHash('sha256').update(bytes).digest('hex');
const loader=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
async function from(name:string){
 const raw=readFileSync(join(assets,name));
 const {scene}=await loader.parseAsync(Uint8Array.from(raw).buffer,'');
 scene.updateMatrixWorld(true);
 return [scene,sha(raw)] as const;
}
const regional='road-network-southeast.glb',owner='gampo.glb';
const [region,regionalSHA256]=await from(regional),[local,ownerSHA256]=await from(owner);
assert.equal(regionalSHA256,'8759aef6d9aa4c092e5a9d71ec902ac8451dec4aa68960de4320d128a56c88c7');
assert.equal(ownerSHA256,'b629580951fd27e6f53b6b5b71df00e354e7f5f2272655dc3fc74e1e55f75226');
const meshName='DeckEdge_Bridge_Asphalt_6_-1';
const edge=region.getObjectByName(meshName);
const asphalt=local.getObjectByName('감포_도로_아스팔트_폐합_볼륨');
assert.ok(edge instanceof Mesh&&asphalt instanceof Mesh);
assert.ok(edge.geometry.groups.length<=1);
const p=[26500.265,-2531.487] as const,q=[26507.467,-2521.241] as const;
const length=Math.hypot(q[0]-p[0],q[1]-p[1]),a=[(q[0]-p[0])/length,(q[1]-p[1])/length] as const;
const mid=[(p[0]+q[0])/2,(p[1]+q[1])/2];
const xz=(v:Vector3)=>[v.x*1000,-v.z*1000,v.y*1000] as const;
const station=([x,y,z]:readonly number[])=>[(x-mid[0])*a[0]+(y-mid[1])*a[1],-(x-mid[0])*a[1]+(y-mid[1])*a[0],z];
const geom=edge.geometry,idx=geom.getIndex(),pos=geom.getAttribute('position');
assert.ok(idx&&idx.count%3===0&&pos);
const world=(k:number)=>new Vector3().fromBufferAttribute(pos,idx.getX(k)).applyMatrix4(edge.matrixWorld);
const remove:number[]=[],sourceIndices:number[]=[],faces:number[][][]=[];
for(let i=0;i<idx.count;i+=3){
 const vs=[0,1,2].map(j=>xz(world(i+j))),s=vs.map(station);
 if(s.every(([along,cross,height])=>Math.abs(along)<7.05&&Math.abs(cross)<5&&height>=10.1&&height<=11.6)){
   remove.push(i/3);sourceIndices.push(...[0,1,2].map(j=>idx.getX(i+j)));faces.push(vs.map(v=>[...v]));
   assert.ok(vs.every(([x,y])=>x>=25000&&x<=27375&&y>=-4000&&y<=-1750),'face outside Gampo cut');
 }
}
assert.deepEqual(remove,Array.from({length:12},(_,i)=>524+i));
const ray=new Raycaster();
const groundMaterials=(m:Mesh)=>Array.isArray(m.material)?m.material:[m.material];
for(const m of groundMaterials(asphalt))m.side=2;
let minDiff=Infinity,maxDiff=-Infinity;
const zMatrix:number[][]=[];
const modelFaces=faces.map(f=>f.map(station));
for(let j=0;j<=48;j++){
 const along=-6+j*.25,zRow=[];
 for(const cross of [-2,0,2]){
   const x=mid[0]+a[0]*along-a[1]*cross,y=mid[1]+a[1]*along+a[0]*cross;
   ray.set(new Vector3(x*.001,2,-y*.001),new Vector3(0,-1,0));
   const hit=ray.intersectObject(asphalt,false)[0];
   assert.ok(hit&&hit.point.y>0,'legacy local asphalt is not continuous');
   const height=hit.point.y*1000; zRow.push(height);
   if(Math.abs(along)<=5){
     const section:number[]=[];
     for(const tri of modelFaces)for(let i=0;i<3;i++){
       const j=(i+1)%3,[u,,z0]=tri[i],[v,,z1]=tri[j];
       if(Math.abs(u-v)>.00001&&along>=Math.min(u,v)&&along<=Math.max(u,v)){
         section.push(z0+(z1-z0)*(along-u)/(v-u));
       }
     }
     assert.ok(section.length>=12);
     minDiff=Math.min(minDiff,Math.min(...section)-height);maxDiff=Math.max(maxDiff,Math.max(...section)-height);
   }
 }
 zMatrix.push(zRow);
}
assert.ok(minDiff>1.25&&maxDiff<2.8);
writeFileSync(out,JSON.stringify({regional,owner,regionalSHA256,ownerSHA256,meshName,positionCount:pos.count,indexCount:idx.count,
 remove,sourceIndices,faces,centre:[...mid],centreLineWays:[1499253493,1499253494,182033522],bridgeCycleWays:[1499891733,1499891735],roadSideSampleCount:147,
 actualSectionOffsetModelM:[minDiff,maxDiff],zMatrix},null,2)+'\n');
console.log({regionalSHA256,ownerSHA256,positionCount:pos.count,indexCount:idx.count,remove,actualSectionOffset:[minDiff,maxDiff]});

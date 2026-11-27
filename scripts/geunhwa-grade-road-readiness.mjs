/** Do not enable the new terrain cut without the original road-layer evidence. */
import {createHash} from 'node:crypto';
import {Vector3,Raycaster} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const hash=(b,mode)=>createHash(mode).update(b).digest('hex');
const NE_GIT_BLOB='af62a8815646c45190eaf9b4d9ba340e48c6d905';
export const GEUNHWA_RECT=[1.31025,-4.44975,1.52975,-4.26525]; // 0.25 m inward overlap avoids subpixel gaps
const EXPECTED_HASHES={
 regional:'b2e79981c04bf62e4ec4c8206dc733eb985987b83d953fd7ea3ad4bec4c8b880',
 school:'98ad6512bd706f925306086591b9c3d350e2ec1d7eff5c3202ddcca2c2291c27',
 grade:'584221b81cdcf85a7b857892a1e3fee52c02ac67e0e89585c5db74079bcca176'
};
const SHA1=(b)=>hash(Buffer.concat([Buffer.from('blob '+b.length+'\x00'),b]),'sha1');
export async function inspectGeunhwaGrade({regional,school,grade,northeast}){
 for(const [name,input] of Object.entries({regional,school,grade}))if(!input||hash(input,'sha256')!==EXPECTED_HASHES[name])return {ready:false,reason:'unverified-'+name};
 if(!northeast||SHA1(northeast)!==NE_GIT_BLOB)return {ready:false,reason:'missing-exact-northeast-road',expectedGitBlob:NE_GIT_BLOB};
 const load=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
 const parse=async b=>{const {scene}=await load.parseAsync(Uint8Array.from(b).buffer,'');scene.updateMatrixWorld(true);return scene;};
 const [region,dense,road]=await Promise.all([regional,grade,northeast].map(parse));
 const terrain=region.getObjectByName('경주시_전역_·_Copernicus_DSM');
 const gradeMesh=dense.getObjectByName('Geunhwa_DSM_ContinuousApproach');
 if(!terrain||!gradeMesh)return {ready:false,reason:'missing-terrain-mesh'};
 const [x0,z0,x1,z1]=GEUNHWA_RECT;
 const ray=new Raycaster(),down=new Vector3(0,-1,0);
 function ground(x,z,mesh){ray.set(new Vector3(x,1,z),down);return ray.intersectObject(mesh,true,[])[0]?.point.y;}
 let count=0,maxDiff=0,inc=0,tooClose=0,miss=0;
 const v=new Vector3();
 road.traverse(m=>{
  if(!m.isMesh||!/(?:Surface_(?:Public|Private)|Surface_Asphalt)/i.test(m.name))return;
  const p=m.geometry.getAttribute('position'),idx=m.geometry.getIndex();
  if(!p)return;
  for(let i=0;i<(idx?.count??p.count);i+=3){
   const t=[0,1,2].map(k=>v.fromBufferAttribute(p,idx?idx.getX(i+k):i+k).applyMatrix4(m.matrixWorld).clone());
   if(Math.max(...t.map(a=>a.x))<x0||Math.min(...t.map(a=>a.x))>x1||Math.max(...t.map(a=>a.z))<z0||Math.min(...t.map(a=>a.z))>z1)continue;
   const [a,b,c]=t,L=Math.max(a.distanceTo(b),a.distanceTo(c),b.distanceTo(c));const n=Math.max(3,Math.ceil(L/.003));
   for(let j=0;j<=n;j++)for(let k=0;k<=n-j;k++){
    const q=a.clone().lerp(b,j/n).addScaledVector(c.clone().sub(a),k/n);
    if(q.x<=x0||q.x>=x1||q.z<=z0||q.z>=z1)continue;
    count++;
    const old=ground(q.x,q.z,terrain),next=ground(q.x,q.z,gradeMesh);
    if(old===undefined||next===undefined){miss++;continue;}
    maxDiff=Math.max(maxDiff,Math.abs(next-old)*1000);inc=Math.max(inc,(next-old)*1000);
    if(next>q.y-0.00008&&old<q.y-0.00008&&next-old>0.00006)tooClose++;
   }
  }
 });
 return {ready:count>=20&&miss===0&&maxDiff<=.20&&tooClose===0,reason:'published-road-samples',count,maxDiff,inc,tooClose,miss};
}

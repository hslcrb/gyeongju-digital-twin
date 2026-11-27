/** Do not enable the new terrain cut without the original road-layer evidence. */
import {createHash} from 'node:crypto';
import {Vector3,Raycaster,type Mesh,type Object3D} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const hash=(b:Buffer,mode:string)=>createHash(mode).update(b).digest('hex');
const NE_GIT_BLOB='af62a8815646c45190eaf9b4d9ba340e48c6d905';
export const GEUNHWA_RECT=[1.31025,-4.44975,1.52975,-4.26525]; // 0.25 m inward overlap avoids subpixel gaps
const EXPECTED_HASHES={
 regional:'b2e79981c04bf62e4ec4c8206dc733eb985987b83d953fd7ea3ad4bec4c8b880',
 school:'98ad6512bd706f925306086591b9c3d350e2ec1d7eff5c3202ddcca2c2291c27',
 grade:'cdc25dff07da4a6bc43ecd788dd8f15063f57f662d317264f34565e07dfe856f'
};
const SHA1=(b:Buffer)=>hash(Buffer.concat([Buffer.from('blob '+b.length+'\x00'),b]),'sha1');
export async function inspectGeunhwaGrade({regional,school,grade,northeast}:{regional:Buffer;school?:Buffer;grade?:Buffer;northeast?:Buffer}){
 for(const [name,input] of Object.entries({regional,school,grade}))if(!input||hash(input,'sha256')!==EXPECTED_HASHES[name as keyof typeof EXPECTED_HASHES])return {ready:false,reason:'unverified-'+name};
 if(!northeast||SHA1(northeast)!==NE_GIT_BLOB)return {ready:false,reason:'missing-exact-northeast-road',expectedGitBlob:NE_GIT_BLOB};
 const load=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
 const parse=async (b:Buffer)=>{const {scene}=await load.parseAsync(Uint8Array.from(b).buffer,'');scene.updateMatrixWorld(true);return scene;};
 const [region,dense,road]=await Promise.all([regional,grade!,northeast].map(parse));
 const terrain=region.getObjectByName('경주시_전역_·_Copernicus_DSM');
 const gradeMesh=dense.getObjectByName('Geunhwa_DSM_ContinuousApproach');
 if(!terrain||!gradeMesh)return {ready:false,reason:'missing-terrain-mesh'};
 const [x0,z0,x1,z1]=GEUNHWA_RECT;
 const ray=new Raycaster(),down=new Vector3(0,-1,0);
 function ground(x:number,z:number,mesh:Object3D){ray.set(new Vector3(x,1,z),down);return ray.intersectObject(mesh,true,[])[0]?.point.y;}
 let count=0,maxOutsideTip=0,inc=0,tooClose=0,miss=0,tapered=0,buried=0,minClearance=Infinity,maxTipCut=0;
 const v=new Vector3();
 road.traverse(node=>{
  const m=node as Mesh;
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
    const x=q.x*1000,y=-q.z*1000,tip=x>1360&&x<1410&&y>4288&&y<4332;
    const shift=(next-old)*1000;
    if(!tip)maxOutsideTip=Math.max(maxOutsideTip,Math.abs(shift));
    else {maxTipCut=Math.max(maxTipCut,-shift);if(shift<-.005)tapered++;}
    inc=Math.max(inc,shift);minClearance=Math.min(minClearance,(q.y-next)*1000);
    if(next>q.y-0.00008)buried++;
    if(next>q.y-0.00008&&old<q.y-0.00008&&next-old>0.00006)tooClose++;
   }
  }
 });
 return {ready:count>=2000&&miss===0&&maxOutsideTip<=.20&&inc<=.20&&tooClose===0&&buried===0&&tapered>20,reason:'published-road-samples',count,maxOutsideTip,inc,tooClose,miss,tapered,buried,minClearance,maxTipCut};
}

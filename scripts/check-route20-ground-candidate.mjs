/** Analyze exact host/NE witnesses without enabling undocumented face removal. */
import {readFile} from 'node:fs/promises';
import {Vector3,Raycaster} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
const [context,asset]=process.argv.slice(2);
if(!asset)throw Error('Usage: exact owner-context.json candidate.glb');
const d=JSON.parse(await readFile(context));
const bytes=await readFile(asset);const {scene}=await new GLTFLoader().parseAsync(Uint8Array.from(bytes).buffer,'');scene.updateMatrixWorld(true);
const mesh=scene.getObjectByName('Expressway20_DSM_Approach_Inlay');
const DSM=Object.values(d.gyeongju.types)[0],pavement=Object.values(d['gyeongju-expressways'].types).flat(),NE=Object.values(d['road-network-northeast'].types).flat();
const ray=new Raycaster(),down=new Vector3(0,-1,0);
function candidate(x,y){ray.set(new Vector3(x/1000,1,-y/1000),down);return ray.intersectObject(mesh)[0]?.point.y*1000;}
function zAt(t,x,y){
 const [a,b,c]=t,ux=b[0]-a[0],uy=b[1]-a[1],vx=c[0]-a[0],vy=c[1]-a[1],det=ux*vy-uy*vx;
 if(Math.abs(det)<1e-8)return -Infinity;
 const p=x-a[0],q=y-a[1],s=(p*vy-q*vx)/det,t1=(ux*q-uy*p)/det;
 if(Math.min(s,t1,1-s-t1)<-1e-6)return -Infinity;
 return a[2]+s*(b[2]-a[2])+t1*(c[2]-a[2]);
}
function highest(set,x,y){return Math.max(...set.map(t=>zAt(t,x,y)));}
let count=0,before=0,after=0,neCount=0,neDominates=0,min=Infinity,max=-Infinity;
for(let x=4238.3;x<4311;x+=1.4)for(let y=24083.3;y<24146;y+=1.4){
 const h=highest(pavement,x,y);if(!Number.isFinite(h))continue;
 count++;const old=highest(DSM,x,y);if(old>h)before++;
 const w=candidate(x,y);if(!Number.isFinite(w))throw Error('Inlay coverage gap');
 if(w>h)after++;
 const ne=highest(NE,x,y);
 if(Number.isFinite(ne)){const gap=ne-h;neCount++;if(gap>.05)neDominates++;min=Math.min(min,gap);max=Math.max(max,gap);}
}
const rect=[4198,24051,4347,24196];let seam=0;
for(let n=0;n<20;n++){
 const k=(n+.5)/20,x=(1-k)*rect[0]+k*rect[2],y=(1-k)*rect[1]+k*rect[3];
 for(const a of [[x,rect[1]+.04],[x,rect[3]-.04],[rect[0]+.04,y],[rect[2]-.04,y]]){
  const delta=Math.abs(candidate(...a)-highest(DSM,...a));
  if(!Number.isFinite(delta))throw Error('Missing overlapping boundary');
  seam=Math.max(seam,delta);
 }
}
console.log(JSON.stringify({count,before,after,neCount,neDominates,neDiffMin:min,neDiffMax:max,seam,productionReady:false},null,2));
if(count<500||after>0||seam>.045)process.exitCode=1;

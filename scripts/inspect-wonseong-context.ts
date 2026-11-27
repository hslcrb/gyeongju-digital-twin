import {isMesh,type Point2,type Point3,type Bounds4} from './build-geometry-types.ts';
/** Analyze actual mounted model buffers, without modifying baseline assets. */
import {readFile,writeFile} from 'node:fs/promises';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {Vector3,Box3,Matrix4,InstancedMesh} from 'three';
import {createHash} from 'node:crypto';
import {gunzipSync} from 'node:zlib';
const [, ,assets,dest,citySource=assets+'/../data/city-detail.json.gz']=process.argv;
type XY=readonly number[];
const ref=JSON.parse(await readFile(new URL('../data/wonseong-tomb.json',import.meta.url),'utf8')) as {projectedCenter:Point2;rotationDegrees:number;orientationDegrees:number;footprint:Point2[];stoneOffset:Point2};
const [X,Y]=ref.projectedCenter,theta=ref.orientationDegrees*Math.PI/180,cos=Math.cos(theta),sin=Math.sin(theta);
const worldPoint=([x,y]:XY):Point2=>[X+x*cos-y*sin,Y+x*sin+y*cos];
const shapes={mound:ref.footprint.map(worldPoint),frontStone:[[-1.3,-.8],[1.3,-.8],[1.3,.8],[-1.3,.8]].map(([x,y])=>worldPoint([x+ref.stoneOffset[0],y+ref.stoneOffset[1]]))};
const P=Object.values(shapes).flat();
const limits=[Math.min(...P.map(p=>p[0]))-4,Math.min(...P.map(p=>p[1]))-4,
              Math.max(...P.map(p=>p[0]))+4,Math.max(...P.map(p=>p[1]))+4];
const close=([x,y]:XY)=>x>=limits[0]&&x<=limits[2]&&y>=limits[1]&&y<=limits[3];
const sides=(vs:XY[])=>vs.map((v,i)=>[v,vs[(i+1)%vs.length]] as const);
const inside=([x,y]:XY,vs:XY[])=>sides(vs).reduce((s,[[a,b],[c,d]])=>s^Number((b>y)!==(d>y)&&x<(c-a)*(y-b)/(d-b)+a),0)===1;
const orient=([a,b]:XY,[c,d]:XY,[e,f]:XY)=>(c-a)*(f-b)-(d-b)*(e-a);
const sign=(x:number)=>x<0?-1:x>0?1:0;
const cross=(A:XY,B:XY,C:XY,D:XY)=>sign(orient(A,B,C))*sign(orient(A,B,D))<0&&sign(orient(C,D,A))*sign(orient(C,D,B))<0;
const overlaps=(t:XY[],p:XY[])=>t.some(k=>inside(k,p))||p.some(k=>inside(k,t))||sides(t).some(([a,b])=>sides(p).some(([c,d])=>cross(a,b,c,d)));
const footprints:Record<string,Record<string,{count:number;ordinals:number[];localSamples:number[][]}>>=Object.fromEntries(Object.keys(shapes).map(n=>[n,{}]));
const ground:number[][][]=[],regionalGround:number[][][]=[],previewGround:number[][][]=[],nearest:Record<string,number>={};
const provenance:Record<string,string>={};
for(const label of ['city-detail','gyeongju','road-network-central','road-network-southwest','road-streetscape','kim-yusin-tomb-exterior','muyeol-royal-tomb-exterior','oreung-exterior','bulguksa','seokguram-exterior']){
  const bytes=await readFile(assets+'/'+label+'.glb');
  provenance[label]=createHash('sha256').update(bytes).digest('hex');
  const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(Uint8Array.from(bytes).buffer,'');
  scene.updateMatrixWorld(true);
  scene.traverse(o=>{
    if(!isMesh(o))return;
    const cityGround=label==='city-detail'&&o.name.startsWith('terrain');
    const regional=label==='gyeongju'&&/Copernicus_DSM/.test(o.name);
    const compare=!regional&&!cityGround;
    if(o instanceof InstancedMesh){
      const tmp=new Matrix4(),xx=new Box3();o.geometry.computeBoundingBox();
      for(let i=0;i<o.count;i++){
        o.getMatrixAt(i,tmp);tmp.premultiply(o.matrixWorld);
        const q=xx.copy(o.geometry.boundingBox!).applyMatrix4(tmp);
        const b=[q.min.x*1000,-q.max.z*1000,q.max.x*1000,-q.min.z*1000];
        const r=limits;
        const m=Math.hypot(Math.max(0,r[0]-b[2],b[0]-r[2]),Math.max(0,r[1]-b[3],b[1]-r[3]));
        const key=label+' instanced';
        nearest[key]=Math.min(nearest[key]??Infinity,m);
        if(m<=0 && Object.values(shapes).some(poly=>overlaps([[b[0],b[1]],[b[2],b[1]],[b[2],b[3]],[b[0],b[3]]],poly))) throw new Error('Instance needs narrower geometry verification '+key+' '+o.name+' '+i);
      }
      return;
    }
    const g=o.geometry,tmp=new Vector3(),a=g.getAttribute('position'),b=g.index;
    const points:Point3[]=[];
    for(let i=0;i<a.count;i++){
      tmp.fromBufferAttribute(a,i).applyMatrix4(o.matrixWorld);points.push([tmp.x*1000,-tmp.z*1000,tmp.y*1000]);
    }
    for(let i=0,n=b?.count??a.count;i<n;i+=3){
      const t=[0,1,2].map(k=>points[b?b.getX(i+k):i+k]);
      if(t[0]==null||t[1]==null||t[2]==null)continue;
      const near=t.some(close)||(!(t.every(v=>v[0]<limits[0])||t.every(v=>v[0]>limits[2])||t.every(v=>v[1]<limits[1])||t.every(v=>v[1]>limits[3])));
      if(regional){
       if(!(t.every(x=>x[0]<X-2200)||t.every(x=>x[0]>X+2200)||t.every(x=>x[1]<Y-2200)||t.every(x=>x[1]>Y+2200)))previewGround.push(t.map(v=>v.map(k=>Number(k.toFixed(5)))));
      }
      if(compare && /kim-yusin|muyeol|oreung|bulguksa|seokguram/.test(label)){
        if(label!=='gyeongju'||/draken|world|expo|park|roller/i.test(o.name)){
          const bounds=[Math.min(...t.map(p=>p[0])),Math.min(...t.map(p=>p[1])),Math.max(...t.map(p=>p[0])),Math.max(...t.map(p=>p[1]))];
          const m=Math.hypot(Math.max(0,limits[0]-bounds[2],bounds[0]-limits[2]),Math.max(0,limits[1]-bounds[3],bounds[1]-limits[3]));
          const key=label==='gyeongju'?label+' '+o.name:label;
          nearest[key]=Math.min(nearest[key]??Infinity,m);
        }
      }
      if(!near)continue;
      if(cityGround)ground.push(t.map(v=>v.map(k=>Number(k.toFixed(5)))));
      else if(regional)regionalGround.push(t.map(v=>v.map(k=>Number(k.toFixed(5)))));
      else for(const [id,poly] of Object.entries(shapes))if(overlaps(t,poly)){
        const k=label+'/'+o.name;const group=footprints[id][k]??{count:0,ordinals:[],localSamples:[]};
        group.count++;group.ordinals.push(i/3);
        if(group.localSamples.length<10)group.localSamples.push(...t.map(([x,y,z])=>[x,y,z].map(n=>Number(n.toFixed(4)))));
        footprints[id][k]=group;
      }
    }
  });
}
const sourceBytes=await readFile(citySource);
const {ways:sourceWays}=JSON.parse(gunzipSync(sourceBytes).toString('utf8')) as {ways:[number,Point2[],Record<string,string>][]};
const candidateRectangle=limits.map((n,i)=>n+(i<2?-25:25));
const candidates=sourceWays.filter(([,ring,tags])=>tags.building&&ring.length>3&&
 ![0,1].some(a=>ring.every(p=>p[a]<candidateRectangle[a])||ring.every(p=>p[a]>candidateRectangle[a+2]))).map(([way,ring,tags])=>({way,ring,tags}));
const exactComparison={
 regionalDeploymentGitBlob:'936fec0a7e2bb40502693912f4f647e30812f7dd',
 cityComparisonStatus:'local preview city GLB bytes only; use script and source candidates to revalidate current packed city GLB',
 citySourceSha256:createHash('sha256').update(sourceBytes).digest('hex'),
 candidateRectangle,candidates
};
if(!regionalGround.length)throw Error('No triangle evidence for exact regional ground');
await writeFile(dest,JSON.stringify({provenance,limits,ground,regionalGround,previewGround,footprints,nearest,exactComparison},null,2)+'\n');
console.log('ground triangles',ground.length,JSON.stringify(Object.fromEntries(Object.entries(footprints).map(([k,m])=>[k,Object.fromEntries(Object.entries(m).map(([l,a])=>[l,a.count]))])),null,2));

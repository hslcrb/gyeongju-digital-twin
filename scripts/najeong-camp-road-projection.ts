import {isMesh,type Point2,type Point3,type Bounds4} from './build-geometry-types.ts';
import {readFile} from 'node:fs/promises';
import {resolve,join} from 'node:path';
import {createHash} from 'node:crypto';
import {pathToFileURL} from 'node:url';
import {Box3,Vector3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';

const baseRoads=['gyeongju.glb','gampo-corridor.glb','road-detail.glb',...['central','northwest','northeast','southwest','southeast'].map(n=>'road-network-'+n+'.glb')];
const materials=/^(Surface_|DeckEdge_|Marking_|Guard_|Road|도로|국도|감포연결|OSM_교량|(?:motorway|trunk|primary|secondary|tertiary|residential|unclassified|service|living_street|pedestrian|footway|path|track)(?:$|[._]))/i;
const load=async(filename:string)=>{
  const bytes=await readFile(filename);
  const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(Uint8Array.from(bytes).buffer,'');
  scene.updateMatrixWorld(true);
  return {scene,bytes,hash:createHash('sha1').update('blob '+bytes.length+'\0').update(bytes).digest('hex')};
};
const cross=(a:Point2|Point3,b:Point2|Point3,c:Point2|Point3)=>(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]);
const area=(p:(Point2|Point3)[])=>Math.abs(p.reduce((a,v,i)=>a+v[0]*p[(i+1)%p.length][1]-v[1]*p[(i+1)%p.length][0],0))/2;
const bounds=(p:(Point2|Point3)[])=>[Math.min(...p.map(x=>x[0])),Math.max(...p.map(x=>x[0])),Math.min(...p.map(x=>x[1])),Math.max(...p.map(x=>x[1]))];
const disjoint=(a:number[],b:number[])=>a[0]>b[1]||a[1]<b[0]||a[2]>b[3]||a[3]<b[2];
function clipArea(t:(Point2|Point3)[],poly:Point2[]) {
    let side=0;for(let i=0;i<poly.length;i++){const a=poly[i],b=poly[(i+1)%poly.length];side+=a[0]*b[1]-a[1]*b[0];}
    const winding=Math.sign(side);
    for(let i=0;i<poly.length&&t.length;i++){
      const a=poly[i],b=poly[(i+1)%poly.length];
      const out:(Point2|Point3)[]=[];
      for(let j=0;j<t.length;j++){
        const c=t[j],d=t[(j+1)%t.length],u=winding*cross(a,b,c),v=winding*cross(a,b,d);
        if(u>=0)out.push(c);
        if((u<0)!==(v<0)){const f=u/(u-v);out.push([c[0]+(d[0]-c[0])*f,c[1]+(d[1]-c[1])*f]);}
      }t=out;
    }
    return area(t);
}
type CampPlacement={outlineLocal:Point2[];anchorMeters:Point3;yaw:number};
export function pavilionEnvelopes(p:CampPlacement):Record<string,Point2[]> {
  const w=p.outlineLocal[1][0];
  return {
    pavilion:[[-.115,-.20],[w+.06,-.20],[w+.06,4.64],[-.115,4.64]],
    canopy:[[.945,-.611],[5.72,-.611],[5.72,-.12],[.945,-.12]],
  };
}
export async function inspectCampRoads(directory:string, placement:CampPlacement, envelopes:Record<string,Point2[]>=pavilionEnvelopes(placement)){
  const [E,N]=placement.anchorMeters,a=placement.yaw,C=Math.cos(a),S=Math.sin(a);
  const world=(x:number,y:number)=>new Vector3((E+C*x-S*y)/1e3,0,-(N+S*x+C*y)/1e3);
  const worldBounds=new Box3().setFromPoints(Object.values(envelopes).flatMap(p=>p.map(q=>world(...q))));
  worldBounds.min.y=-10;worldBounds.max.y=10;
  const regions=Object.entries(envelopes).map(([key,p])=>[key,p,bounds(p)] as const);
  const reports=[],missing=[],vector=new Vector3();
  let tested=0,overlaps=0;
  for(const name of baseRoads){
    let glb;
    try {glb=await load(join(directory,name));}
    catch(e){if(!e||typeof e!=='object'||!('code' in e)||e.code!=='ENOENT')throw e;missing.push(name);continue;}
    const hits=new Map<string,{region:string;mesh:string;triangles:number;triangleM2:number;localBounds:number[];altitudeM:number[];examples:{index:number;localTriangle:Point3[]}[]}>(),file={name,gitBlob:glb.hash,bytes:glb.bytes.length,selectedSurfaces:0,tested:0};
    glb.scene.traverse(o=>{
      if(!isMesh(o)||!materials.test(o.name))return;
      file.selectedSurfaces++;
      if(!new Box3().setFromObject(o).intersectsBox(worldBounds))return;
      const p=o.geometry.attributes.position, I=o.geometry.index, count=I?.count??p.count;
      const vertex=(k:number):Point3=>{vector.fromBufferAttribute(p,I?I.getX(k):k).applyMatrix4(o.matrixWorld);const x=vector.x*1000-E,y=-vector.z*1000-N;return [C*x+S*y,-S*x+C*y,vector.y*1000];};
      for(let k=0;k<count;k+=3){
        file.tested++;tested++;
        const tri=[vertex(k),vertex(k+1),vertex(k+2)],bb=bounds(tri);
        for(const [key,region,rb] of regions){
          if(disjoint(bb,rb))continue;
          const m2=clipArea(tri,region);
          if(m2<=1e-8)continue;
          overlaps++;
          const hk=key+'/'+o.name;
          if(!hits.has(hk))hits.set(hk,{region:key,mesh:o.name,triangles:0,triangleM2:0,localBounds:[Infinity,-Infinity,Infinity,-Infinity],altitudeM:[Infinity,-Infinity],examples:[]});
          const h=hits.get(hk)!;h.triangles++;h.triangleM2+=m2;
          if (h.examples.length<3)h.examples.push({index:k/3,localTriangle:tri});
          h.localBounds=h.localBounds.map((v,i)=>i%2===0?Math.min(v,bb[i]):Math.max(v,bb[i]));
          h.altitudeM=[Math.min(h.altitudeM[0],...tri.map(v=>v[2])),Math.max(h.altitudeM[1],...tri.map(v=>v[2]))];
        }
      }
    });
    if(!file.selectedSurfaces)throw new Error('No road meshes in '+name);
    reports.push({...file,hits:[...hits.values()]});
  }
  return {certified:missing.length===0&&overlaps===0,missing,tested,overlaps,reports};
}
if(import.meta.url===pathToFileURL(resolve(process.argv[1])).href){
  const [directory,placement,region]=process.argv.slice(2);
  const p=JSON.parse(await readFile(placement,'utf8'));
  const result=await inspectCampRoads(directory,p,region==='grounds'?{campground:p.footprint}:undefined);
  console.log(JSON.stringify(result,null,2));
}

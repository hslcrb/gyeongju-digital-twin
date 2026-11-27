import {isMesh,type Point2,type Point3,type Bounds4} from './build-geometry-types.ts';
import {readFile} from 'node:fs/promises';
import {join} from 'node:path';
import {Matrix4,Vector3,Box3,InstancedMesh,type BufferAttribute,type InterleavedBufferAttribute} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const roadNames=['gyeongju.glb','road-detail.glb',...['central','northwest','northeast','southwest','southeast'].map(k=>'road-network-'+k+'.glb')];
export function roadTriangleTouchesEnvelope(T:Point2[],[x0,x1,y0,y1]:Bounds4) {
    const minU=Math.min(...T.map(p=>p[0])),maxU=Math.max(...T.map(p=>p[0]));
    const minV=Math.min(...T.map(p=>p[1])),maxV=Math.max(...T.map(p=>p[1]));
    if(maxU<x0||minU>x1||maxV<y0||minV>y1)return false;
    for(let i=0;i<3;++i){
      const a=T[i], b=T[(i+1)%3],u=b[1]-a[1],v=a[0]-b[0];
      const t=T.map(p=>u*p[0]+v*p[1]), f=u*(u<0?x1:x0)+v*(v<0?y1:y0), g=u*(u<0?x0:x1)+v*(v<0?y0:y1);
      if(g<Math.min(...t)-1e-9||f>Math.max(...t)+1e-9)return false;
    }
    return true;
}

/** Complete physical road surface vs a padded exact civic envelope; treats touching as overlap. */
export async function cheonbukRoadGate(assets:string,P:{A:number;w:number;d:number;E:number;N:number}){
  const C=Math.cos(P.A),S=Math.sin(P.A);
  const envelope:Bounds4=[-.27,P.w+.27,-.43,P.d+.27]; // pitches include modeled 0.21m sills + 0.22m margin.
  const world=(x:number,y:number)=>new Vector3((P.E+C*x-S*y)/1000,0,-(P.N+S*x+C*y)/1000);
  const [x0,x1,y0,y1]=envelope;
  const broad=new Box3().setFromPoints([world(x0,y0),world(x1,y0),world(x1,y1),world(x0,y1)]);
  broad.min.y=-10;broad.max.y=10;
  const actualSurface=/^(Surface_|DeckEdge_|Marking_|Guard_)/;
  const fallbackSurface=/^(motorway|trunk|primary|secondary|tertiary|residential|unclassified|footway|service|pedestrian|living_street)(?:$|_|[.])/;
  const missing=[], hits:{name:string;mesh:string;triangle:number}[]=[], processed=[];
  const raw=new Vector3(), w=new Vector3(), base=new Matrix4();
  const cv=(a:BufferAttribute|InterleavedBufferAttribute,i:number,m:Matrix4):Point2=>{w.copy(raw.fromBufferAttribute(a,i)).applyMatrix4(m);
    const ex=w.x*1000-P.E,ny=-w.z*1000-P.N;return [C*ex+S*ny,-S*ex+C*ny];};
  let testedTriangles=0,overlapTriangles=0;
  for(const name of roadNames){
    let contents, scene;
    try {
      contents=await readFile(join(assets,name));
      ({scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(Uint8Array.from(contents).buffer,''));
    } catch(err) {
      missing.push({name,reason:typeof err==='object'&&err&&'code' in err&&err.code==='ENOENT'?'missing':'unreadable'});
      continue;
    }
    scene.updateMatrixWorld(true);let surfaces=0;
    scene.traverse(o=>{
      if(!isMesh(o)||!(name==='gyeongju.glb'?fallbackSurface:actualSurface).test(o.name))return;
      surfaces++;
      if(!new Box3().setFromObject(o).intersectsBox(broad))return;
      const A=o.geometry.attributes.position,I=o.geometry.index;
      const scan=(m:Matrix4)=>{
        const count=I?.count??A.count;
        if(count%3!==0)throw new Error('road primitive shape mismatch: '+o.name);
        for(let j=0;j<count;j+=3){
          testedTriangles++;
          if(roadTriangleTouchesEnvelope([cv(A,I?.getX(j)??j,m),cv(A,I?.getX(j+1)??j+1,m),cv(A,I?.getX(j+2)??j+2,m)],envelope)){
            overlapTriangles++;
            if(hits.length<12) hits.push({name,mesh:o.name,triangle:j/3});
          }
        }
      };
      if(o instanceof InstancedMesh){
        const instance=new Matrix4();
        for(let k=0;k<o.count;k++){o.getMatrixAt(k,instance);scan(base.multiplyMatrices(o.matrixWorld,instance));}
      } else scan(o.matrixWorld);
    });
    if(!surfaces)missing.push({name,reason:'unexpected mesh structure'});
    else processed.push({name,bytes:contents.length,surfaces});
  }
  return {ready:missing.length===0&&overlapTriangles===0,reason:missing.length?'road-coverage-incomplete':overlapTriangles?'road-surface-conflict':'clear',missing,processed, testedTriangles,overlapTriangles,hits};
}

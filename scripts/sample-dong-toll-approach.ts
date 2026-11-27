import type {Object3D,Mesh,Color,Material} from 'three';
import {isMesh,type Point2,type Point3,type Bounds4} from './build-geometry-types.ts';
/** Extract actual packed regional terrain and source mesh names in the local window. */
import {readFileSync} from 'node:fs'
import {Box3,Vector3} from 'three'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js'
const window=new Box3(new Vector3(20.10,0,5.80),new Vector3(20.445,.8,6.15))
const files=process.argv.slice(2)
if (!files.length)throw Error('Supply assets/gyeongju.glb and optional local reference GLBs')
const v=new Vector3()
const triangles:number[][][]=[],roads:number[][][]=[],sources:Record<string,{name:string;parent:string;triangles:number;material?:string;color?:number[]}[]>={}
for(const file of files){
 const b=readFileSync(file)
 const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(Uint8Array.from(b).buffer,'')
 scene.updateMatrixWorld(true)
 const names:typeof sources[string]=[];sources[file]=names
 scene.traverse(o=>{
  if(!isMesh(o)||!new Box3().setFromObject(o).intersectsBox(window))return
  const g=o.geometry, p=g.getAttribute('position'),color=g.getAttribute('color'),idx=g.index
  const selected=[]
  const round=(q:number)=>Math.round(q*1000000)/1000000
  for(let k=0;k<(idx?.count??p.count);k+=3){
    const t=[k,k+1,k+2].map(k=>{
      const i=idx?.getX(k)??k
      v.fromBufferAttribute(p,i).applyMatrix4(o.matrixWorld)
      return [v.x*1000,-v.z*1000,v.y*1000,...(color?[color.getX(i),color.getY(i),color.getZ(i)]:[1,1,1])].map(round)
    })
    if(Math.min(...t.map(v=>v[0]))>20445||Math.max(...t.map(v=>v[0]))<20100||Math.min(...t.map(v=>v[1]))>-5800||Math.max(...t.map(v=>v[1]))<-6150)continue
    selected.push(t)
  }
  if(!selected.length)return
  const material=o.material as Material & {color?:Color};
  names.push({name:o.name,parent:o.parent!.name,triangles:selected.length, material:material.name, color:material.color?.toArray()})
  if(file.endsWith('/gyeongju.glb')&&/Copernicus/.test(o.name))triangles.push(...selected)
  if(file.endsWith('/road-network-southeast.glb')&&/^Surface_Public_Asphalt/.test(o.name))roads.push(...selected.map(tri=>tri.map(v=>v.slice(0,3))))
 })
}
console.log(JSON.stringify({terrain:triangles,roads,sources},null,2))

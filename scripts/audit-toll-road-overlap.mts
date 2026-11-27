/** Inspect visible-road projections before local ownership rules; not a survey. */
import {readFileSync} from 'node:fs'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js'
import {Vector3,type Mesh,type Object3D} from 'three'

const asset=(name:string)=>readFileSync(new URL('../assets/'+name+'.glb',import.meta.url))
async function open(name:string) {
 const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(Uint8Array.from(asset(name)).buffer,'')
 scene.updateMatrixWorld(true);return scene
}
const tagged=[
 ['network',/^Surface_Public_/,['northwest','northeast','central','southwest','southeast'].map(x=>'road-network-'+x)],
 ['expressway',/^Expressway_(Main|Ramp|Bridge)_/,['gyeongju-expressways']],
] as const
const gates=JSON.parse(readFileSync(new URL('../data/gyeongju-toll-metrics.json',import.meta.url),'utf8')) as {id:string;centerXYM:[number,number]}[]
type Tri = readonly [Vector3,Vector3,Vector3]
function fragments(scene:Object3D,pat:RegExp,cx:number,cy:number,r:number){
 const picked:Tri[]=[]
 scene.traverse(obj=>{
  const o=obj as Mesh
  if(!o.isMesh||(!pat.test(o.name)&&!pat.test(o.parent?.name??'')))return
  const p=o.geometry.getAttribute('position'), index=o.geometry.index
  const vertex=(k:number)=>{
   const a=new Vector3().fromBufferAttribute(p,index?.getX(k)??k).applyMatrix4(o.matrixWorld)
   return new Vector3(a.x*1000,-a.z*1000,a.y*1000)
  }
  for(let i=0;i<(index?.count??p.count);i+=3){
   const tri=[vertex(i),vertex(i+1),vertex(i+2)] as const
   if(tri.every(v=>v.x<cx-r)||tri.every(v=>v.x>cx+r)||tri.every(v=>v.y<cy-r)||tri.every(v=>v.y>cy+r))continue
   const [a,b,c]=tri
   const z=(b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x)
   if(z>.0001)picked.push(tri) // upward faces only; side and bottom are not rendered road top
  }
 })
 return picked
}
function highest(tris:Tri[],x:number,y:number){
 let top=-Infinity
 for(const [a,b,c] of tris){
  const u=b.x-a.x,v=b.y-a.y,w=c.x-a.x,h=c.y-a.y,d=u*h-v*w
  const s=((x-a.x)*h-(y-a.y)*w)/d,t=(u*(y-a.y)-v*(x-a.x))/d
  if(s>=-1e-6&&t>=-1e-6&&s+t<=1+1e-6)top=Math.max(top,a.z+s*(b.z-a.z)+t*(c.z-a.z))
 }
 return top
}
const read=new Map<string,Object3D>()
for(const name of new Set([...tagged.flatMap(x=>x[2]),...gates.map(x=>'gyeongju-'+x.id)]))read.set(name,await open(name))
const out=[]
for(const {id,centerXYM:[cx,cy]} of gates){
 const radius=56,step=2
 const layers={toll:fragments(read.get('gyeongju-'+id)!,/지형_밀착_요금광장/,cx,cy,radius),
   ...Object.fromEntries(tagged.map(([key,pat,names])=>[key,names.flatMap(n=>fragments(read.get(n)!,pat,cx,cy,radius))]))} as Record<string,Tri[]>
 let roadSamples=0,coincidentAtMost20cm=0,threeLayers=0,overlappingWithOverOneMHeightGap=0
 for(let y=-radius+1;y<radius;y+=step)for(let x=-radius+1;x<radius;x+=step){
  const h=Object.values(layers).map(t=>highest(t,cx+x,cy+y)).filter(Number.isFinite).sort((a,b)=>a-b)
  if(h.length)roadSamples++
  if(h.length===3)threeLayers++
  if(h.some((z,i)=>i>0&&z-h[i-1]<=.20))coincidentAtMost20cm++
  if(h.length>1&&h.at(-1)!-h[0]>1)overlappingWithOverOneMHeightGap++
 }
 out.push({id,sampleSpacingM:step,windowRadiusM:radius,roadSamples,threeLayers,coincidentAtMost20cm,overlappingWithOverOneMHeightGap})
}
console.log(JSON.stringify({limits:'Pre-correction upper-face projection from exact original assets. Overlap near a true overpass is not automatic evidence of a defect.',gates:out},null,2))

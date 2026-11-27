import assert from 'node:assert/strict';
import {readFileSync,writeFileSync} from 'node:fs';
import {Mesh} from 'three';
import {createHash} from 'node:crypto';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const [source,out]=process.argv.slice(2);
if(!source||!out)throw Error('usage: regional.glb out.json');
type Point=[number,number,number];
const b=readFileSync(source);
const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(Uint8Array.from(b).buffer,'');
const lake=scene.getObjectByName('수역_28419792');
assert(lake instanceof Mesh,'regional Bomun lake not present');
const {attributes:{position},index}=lake.geometry;
assert.equal(position.count,279);
assert(index);
const p=(i:number):Point=>[position.getX(i)*1000,-position.getZ(i)*1000,position.getY(i)*1000];
const canonical=new Map<string,number>(),v:Point[]=[],ids:number[]=[];
for(let i=0;i<position.count;i++){
 const q=p(i),key=q.join('/');
 if(!canonical.has(key)){canonical.set(key,v.length);v.push(q);}
 ids.push(canonical.get(key)!);
}
assert(v.every(q=>Math.abs(q[2]-v[0][2])<.001));
const edges=new Map<string,{a:number;b:number;n:number}>();let area=0;
for(let i=0;i<index.count;i+=3){
 const ii=[0,1,2].map(j=>ids[index.getX(i+j)]);
 const [a,b,c]=ii.map(j=>v[j]);
 area+=Math.abs((b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]))/2;
 for(let j=0;j<3;j++){
  const a=ii[j],b=ii[(j+1)%3],key=[Math.min(a,b),Math.max(a,b)].join('/');
  if(a!==b)edges.set(key,{a,b,n:(edges.get(key)?.n??0)+1});
 }
}
const links=new Map<number,number[]>();
for(const {a,b,n} of edges.values()){
 assert(n<=2);
 if(n===1){for(const [i,j] of [[a,b],[b,a]])links.set(i,[...(links.get(i)??[]),j]);}
}
assert([...links.values()].every(ns=>ns.length===2));
const start=links.keys().next().value,outline:number[][]=[];assert(start!==undefined,'lake boundary must not be empty');
let previous=-1,id:number=start;
do {
 assert(outline.length<links.size,'unexpected boundary islands or broken winding');
 outline.push(v[id].slice(0,2));const next=links.get(id)?.find(i=>i!==previous);assert(next!==undefined,'missing outline neighbor');previous=id;id=next;
}while(id!==start);
assert.equal(outline.length,links.size,'unexpected extra boundary');
writeFileSync(out,JSON.stringify({method:'OpenStreetMap way 28419792; exact active regional rendered outline',regionalSha256:createHash('sha256').update(b).digest('hex'),sourceNode:lake.name,sourceVertices:position.count,sourceTriangles:index.count/3,planeDisplayM:v[0][2],areaSqM:area,outline})+'\n');

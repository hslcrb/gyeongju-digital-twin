import {readFile,writeFile} from 'node:fs/promises';
import {createHash} from 'node:crypto';
import {Mesh,Vector3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const [host,ground,precursor,out]=process.argv.slice(2);
if(!out)throw Error('Usage: host.glb regional.glb author-uncompressed.glb output');
const decode=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
const sha=(b:Buffer)=>createHash('sha256').update(b).digest('hex');
const f32=new Vector3();
type Part={name:string;material:string;family:string;coords:number[][];indices:number[]};
async function extract(path:string,project:'road'|'terrain'){
 const bytes=await readFile(path),{scene}=await decode.parseAsync(Uint8Array.from(bytes).buffer,'');
 scene.updateMatrixWorld(true);const part:Part[]=[];
 scene.traverse(o=>{
  if(!(o instanceof Mesh))return;
  const parent=o.parent?.name??'';
  const name=/^Expressway_/.test(parent)?parent:o.name;
  if(Array.isArray(o.material))return;
  const material=o.material.name;
  const family=project==='terrain'?(/Copernicus.?DSM/.test(o.name)?'terrain':''):
  /^Expressway_Marking_/.test(name)?'paint':
  /asphalt shoulders/.test(material)?'shoulder':
  /Expressway (?:rough|bridge) asphalt/.test(material)?'lane':'';
  if(!family)return;
  const attr=o.geometry.getAttribute('position'),ix=o.geometry.index;
  const coords=Array.from({length:attr.count},(_,i)=>{
    f32.fromBufferAttribute(attr,i).applyMatrix4(o.matrixWorld);
    return [f32.x*1000,-f32.z*1000,f32.y*1000].map(n=>Math.round(n*10000)/10000);
  });
  const indices=ix?Array.from({length:ix.count},(_,i)=>ix.getX(i)):Array.from({length:attr.count},(_,i)=>i);
  part.push({name,material,family,coords,indices});
 });
 return {sha256:sha(bytes),part};
}
const prec=await extract(precursor,'road'); const proof={host:await extract(host,'road'),ground:await extract(ground,'terrain'),precursor:{sha256:prec.sha256,part:prec.part.filter(p=>p.family==='paint')}};
if(proof.ground.part.length!==1||proof.host.part.length<20)throw Error('Missing real shoulder, mesh paint or regional terrain evidence');
await writeFile(out,JSON.stringify(proof));
console.log(proof.host.sha256, proof.host.part.map(v=>[v.family,v.name,v.indices.length/3]));

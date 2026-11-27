import { readdirSync,readFileSync } from 'node:fs';
import {createHash} from 'node:crypto';
interface InventoryPin {path:string;sha:string}
interface InstanceDefinition {attributes:Record<string,number>}
interface GltfSource {
 accessors:{count:number}[];
 nodes?:{mesh?:number;extensions?:{EXT_mesh_gpu_instancing?:InstanceDefinition};skin?:number;children?:number[];name?:string}[];
 meshes?:{weights?:number[];primitives:{material?:number;indices?:number;mode?:number;targets?:unknown[];attributes:Record<string,number>;extensions?:Record<string,unknown>}[]}[];
 animations?:unknown[];
 materials?:{alphaMode?:'OPAQUE'|'MASK'|'BLEND'}[];
}
interface InventoryRow {
 name:string;gitBlob:string;sha256:string;meshNodes:number;templatePrimitives:number;existingInstances:number;
 existingInstanceCopies:number;animations:number;distinctMeshDefs:number;sharedGroups:number;sharedNodes:number;
 separateMeshDefinitionsWithIdenticalBindings:number[][];families:{mesh:number;names:(string|null)[]}[];
}
interface Uninspected {name:string;reason:'unavailable'|'blob-mismatch'}
const crypto=(bin:Buffer)=>createHash('sha256').update(bin).digest('hex');
const dir=process.argv[2]??'assets';
const only=process.argv[3]?JSON.parse(readFileSync(process.argv[3],'utf8')) as InventoryPin[]:null;
const paths=only?.map(x=>x.path.split('/').at(-1)??'')??readdirSync(dir).filter(n=>n.endsWith('.glb')).sort();
const inventory:InventoryRow[]=[];
const uninspected:Uninspected[]=[];
for(const name of paths){
  let buf:Buffer;
  try{buf=readFileSync(dir+'/'+name);}catch(e){if(!(e instanceof Error)||!('code' in e)||e.code!=='ENOENT'||!only)throw e;uninspected.push({name,reason:'unavailable'});continue;}
  const gitBlob=createHash('sha1').update('blob '+buf.length+'\x00').update(buf).digest('hex');
  const expected=only?.find(x=>(x.path.split('/').at(-1)??'')===name)?.sha;
  if(expected&&expected!==gitBlob){uninspected.push({name,reason:'blob-mismatch'});continue;}
  if(buf.readUInt32LE(0)!==0x46546c67||buf.readUInt32LE(4)!==2||buf.readUInt32LE(8)!==buf.length||buf.readUInt32LE(16)!==0x4e4f534a)throw Error('Invalid GLB: '+name);
  const len=buf.readUInt32LE(12);
  const doc=JSON.parse(buf.subarray(20,20+len).toString('utf8')) as GltfSource;
  const {nodes=[],meshes=[],animations=[],materials=[]}=doc;
  const repeated=new Map<number,(string|null)[]>();
  let meshNodes=0, existingInstances=0, existingInstanceCopies=0, templatePrimitives=0;
  const aliased=new Map<string,Set<number>>();
  for(const n of nodes) {
    if(n.mesh===undefined)continue;
    meshNodes++;
    const ext=n.extensions?.EXT_mesh_gpu_instancing;
    if(ext) {existingInstances++;existingInstanceCopies+=doc.accessors[Object.values(ext.attributes)[0]].count;}
    const mesh=meshes[n.mesh]; templatePrimitives+=mesh.primitives.length;
    if(ext||n.skin!==undefined||n.children?.length||mesh.weights?.length||mesh.primitives.length!==1)continue;
    const [p]=mesh.primitives;
    const m=p.material===undefined?undefined:materials[p.material];
    if(!m||(m.alphaMode??'OPAQUE')!=='OPAQUE'||(p.mode??4)!==4||p.targets?.length)continue;
    const arr=repeated.get(n.mesh)??[];arr.push(n.name??null);repeated.set(n.mesh,arr);
    // Same bindings, not merely the same counts, material, or similar names.
    // Conservative lower bound: separately allocated byte-identical ranges are not inferred.
    const key=JSON.stringify([p.material,p.indices,p.mode??4,Object.entries(p.attributes).sort(),p.extensions??null]);
    const aliases=aliased.get(key)??new Set();
    aliases.add(n.mesh);aliased.set(key,aliases);
  }
  const families=[...repeated].filter(([,names])=>names.length>1).map(([mesh,names])=>({mesh,names}));
  inventory.push({name,gitBlob,sha256:crypto(buf),meshNodes,templatePrimitives,existingInstances,existingInstanceCopies,animations:animations.length,distinctMeshDefs:meshes.length,sharedGroups:families.length,sharedNodes:families.reduce((n,f)=>n+f.names.length,0),separateMeshDefinitionsWithIdenticalBindings:[...aliased.values()].filter(ids=>ids.size>1).map(ids=>[...ids]),families});
}
const totals=Object.fromEntries((['meshNodes','templatePrimitives','existingInstances','existingInstanceCopies','sharedGroups','sharedNodes'] as const).map(k=>[k,inventory.reduce((s,x)=>s+x[k],0)]));
console.log(JSON.stringify({scanned:inventory.length,totals,uninspected,inventory},null,2));

/** Decode packed static GLBs to editable, texture-free GLBs for Blender scene assembly. */
import {readdir,readFile,mkdir,writeFile} from 'node:fs/promises';
import {resolve} from 'node:path';
import {fileURLToPath} from 'node:url';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {GLTFExporter} from 'three/addons/exporters/GLTFExporter.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';

globalThis.FileReader ??= class {
  async readAsArrayBuffer(blob){
    this.result=await blob.arrayBuffer();
    this.onloadend?.();
  }
};
const source=fileURLToPath(new URL('../assets/',import.meta.url));
const dest=resolve(process.argv[2]??'out/world-editable');
await mkdir(dest,{recursive:true});
const files=(await readdir(source)).filter(n=>/^[a-z-]+\.glb$/.test(n)&&!n.startsWith('forest-')).sort();
if(!files.includes('gyeongju.glb'))throw Error('Missing regional model');
for(const file of files){
  const binary=await readFile(resolve(source,file));
  const n=binary.readUInt32LE(12),gltf=JSON.parse(binary.subarray(20,20+n));
  if(gltf.images?.length)throw Error('Static world exporter does not accept textures: '+file);
  const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder)
    .parseAsync(Uint8Array.from(binary).buffer,'');
  const decoded=await new GLTFExporter().parseAsync(scene,{binary:true,onlyVisible:false});
  await writeFile(resolve(dest,file),new Uint8Array(decoded));
  console.log(file,binary.length,'→',decoded.byteLength);
}


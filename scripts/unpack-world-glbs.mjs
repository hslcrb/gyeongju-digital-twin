/** Prepare embedded GLBs for Blender, preserving textures and instance scenes. */
import {readdir,readFile,mkdir,writeFile} from 'node:fs/promises';
import {resolve} from 'node:path';
import {fileURLToPath} from 'node:url';
import {applyEditableFaceExclusion,decodeEditableGlb} from './world-editable-glb.mjs';

const source=fileURLToPath(new URL('../assets/',import.meta.url));
const [output='out/world-editable',...only]=process.argv.slice(2);
const dest=resolve(output),safe=n=>/^[a-z0-9-]+\.glb$/.test(n)&&!n.startsWith('forest-');
const files=(only.length?[...new Set(only)]:await readdir(source)).filter(safe).sort();
if(!only.length&&!files.includes('gyeongju.glb'))throw Error('Missing regional model');
if(only.some(n=>!safe(n)))throw Error('Use embedded city-layer .glb basenames only');
const pair=files.includes('gyochon-choi-exterior.glb')&&files.includes('city-detail.glb');
const faces=pair?JSON.parse(await readFile(new URL('../data/gyochon-choi-proxy-triangles.json',import.meta.url),'utf8')):null;
await mkdir(dest,{recursive:true});
for(const file of files){
  const binary=await readFile(resolve(source,file));
  const decoded=faces&&file==='city-detail.glb'?await applyEditableFaceExclusion(binary,faces):await decodeEditableGlb(binary);
  await writeFile(resolve(dest,file),decoded);
  console.log(file,binary.length,'→',decoded.byteLength);
}

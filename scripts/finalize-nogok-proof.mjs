/** Record exact packed assets and exact source triangle tuples for runtime. */
import{readFile,writeFile}from'node:fs/promises';
import{createHash}from'node:crypto';
import{GLTFLoader}from'three/addons/loaders/GLTFLoader.js';
import{MeshoptDecoder}from'three/addons/libs/meshopt_decoder.module.js';
const [sourceMetrics,regional,bridge,out]=process.argv.slice(2);
if(!out)throw new Error('metrics.json regional.glb packed-bridge.glb output.json');
const sum=x=>createHash('sha256').update(x).digest('hex');
const d=JSON.parse(await readFile(sourceMetrics));const raw=await readFile(regional);
if(sum(raw)!==d.regionalSHA256)throw new Error('Metric owner and regional asset mismatch');
const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(Uint8Array.from(raw).buffer,'');
const mesh=scene.getObjectByName(d.regionalRailName);const ix=mesh.geometry.getIndex();
d.regionalIndexCount=ix.count;d.replacedIndices=d.replacedFaceIds.flatMap(i=>[ix.getX(i*3),ix.getX(i*3+1),ix.getX(i*3+2)]);
d.bridgeSHA256=sum(await readFile(bridge));await writeFile(out,JSON.stringify(d,null,2)+'\n');

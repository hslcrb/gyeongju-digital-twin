import {readFile,writeFile} from 'node:fs/promises';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {GLTFExporter} from 'three/addons/exporters/GLTFExporter.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
// Only the Blob-backed FileReader surface used by GLTFExporter is needed in Node.
class NodeBlobReader {
 result:ArrayBuffer|string|null=null;
 onloadend:(()=>void)|null=null;
 async readAsArrayBuffer(b:Blob){this.result=await b.arrayBuffer();this.onloadend?.();}
 async readAsDataURL(b:Blob){this.result='data:'+b.type+';base64,'+Buffer.from(await b.arrayBuffer()).toString('base64');this.onloadend?.();}
}
Object.defineProperty(globalThis,'FileReader',{value:NodeBlobReader,configurable:true,writable:true});
const [input,output]=process.argv.slice(2);
const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(Uint8Array.from(await readFile(input)).buffer,'');
const result=await new GLTFExporter().parseAsync(scene,{binary:true});
if(!(result instanceof ArrayBuffer))throw Error('Expected binary glTF export');
await writeFile(output,Buffer.from(result));

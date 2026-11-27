import {readFile,writeFile} from 'node:fs/promises';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {GLTFExporter} from 'three/addons/exporters/GLTFExporter.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
globalThis.FileReader=class {
 async readAsArrayBuffer(b){this.result=await b.arrayBuffer();this.onloadend?.();}
 async readAsDataURL(b){this.result='data:'+b.type+';base64,'+Buffer.from(await b.arrayBuffer()).toString('base64');this.onloadend?.();}
};
const [input,output]=process.argv.slice(2);
const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(Uint8Array.from(await readFile(input)).buffer,'');
const result=await new GLTFExporter().parseAsync(scene,{binary:true});
await writeFile(output,Buffer.from(result));

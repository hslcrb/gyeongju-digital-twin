/** Diagnostic only: compare actual published facade support against retained regional DSM. Run with the baseline repo root. */
import {readFile} from 'node:fs/promises';
import {resolve} from 'node:path';
import {Vector3,Raycaster,type Object3D} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const root=resolve(process.argv[2]||'.');
const loader=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
async function load(n:string){const a=await readFile(root+'/assets/'+n+'.glb');const {scene}=await loader.parseAsync(Uint8Array.from(a).buffer,'');scene.updateMatrixWorld(true);return scene}
const [base,site]=await Promise.all([load('gyeongju'),load('geunhwa-middle-exterior')]);
const ground=base.getObjectByName('경주시_전역_·_Copernicus_DSM')??base.children.find(o=>/DSM/i.test(o.name));
if(!ground)throw Error('Missing regional DSM');
const h=(x:number,y:number,obj:Object3D)=>{const r=new Raycaster(new Vector3(x/1000,1,-y/1000),new Vector3(0,-1,0));return (r.intersectObject(obj,true)[0]?.point.y??0)*1000||null};
for(const [x,y] of [[1427,4389],[1384,4393],[1470,4393],[1378,4370],[1440,4423],[1440,4410],[1440,4400],[1440,4388],[1440,4370],[1440,4296]]) console.log('point',x,y,h(x,y,ground),h(x,y,site))
